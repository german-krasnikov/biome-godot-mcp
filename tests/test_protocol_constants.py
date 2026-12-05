"""Contract checks for the native SURFACE protocol parser and C# emitter."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dsl"))
from biome_parser import parse_protocol
from generate_protocol import generate_protocol_cs, generate_protocol_py


def protocol(tmp_path, text):
    src = tmp_path / "protocol.biome"
    src.write_text(text, encoding="utf-8")
    return src


@pytest.mark.parametrize("line", [
    "CONTS NAME 1",
    "CONST NAME",
    "CONST NAME unquoted",
    'CONST NAME "terminated" stray',
    r'CONST NAME "bad\q"',
    "CONST NAME 2147483648",
    "CONST NAME 1e999",
    "CONST invalid 1",
    "CONST NAME 1\nCONST NAME 2",
    "CONST KEY_1 1\nCONST KEY1 2",
    "CONST PROTOCOL_CONSTANTS 1",
])
def test_bad_native_source_fails_with_location(tmp_path, line):
    path = protocol(tmp_path, f"SURFACE protocol\n{line}\nEND\n")
    with pytest.raises(ValueError, match=r"protocol\.biome:[23]:"):
        parse_protocol(path)


@pytest.mark.parametrize("text", [
    "CONST NAME 1\nEND",
    "SURFACE wrong\nEND",
    "SURFACE protocol\nCONST NAME 1",
    "SURFACE protocol\nEND\nCONST NAME 1",
])
def test_requires_single_closed_protocol_surface(tmp_path, text):
    with pytest.raises(ValueError, match=r"protocol\.biome:\d+:"):
        parse_protocol(protocol(tmp_path, text))


def escaped_constants(tmp_path):
    text = 'say "hi" \\ 🚀\n\t\u2028'
    source = f"SURFACE protocol\nCONST TEST {json.dumps(text, ensure_ascii=False)}\nEND\n"
    return text, parse_protocol(protocol(tmp_path, source))


def test_protocol_python_renderer_uses_decoded_value(tmp_path):
    expected, constants = escaped_constants(tmp_path)
    output = {}
    exec(generate_protocol_py(constants), output)
    assert output["TEST"] == expected


@pytest.mark.skipif(not shutil.which("dotnet"), reason="requires .NET SDK")
def test_protocol_csharp_compiles_to_the_same_value(tmp_path):
    expected, constants = escaped_constants(tmp_path)
    latest = subprocess.check_output(["dotnet", "--version"], text=True).strip()
    framework = f"net{latest.split('.')[0]}.0"
    (tmp_path / "Smoke.csproj").write_text(
        f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>{framework}'
        '</TargetFramework><OutputType>Exe</OutputType></PropertyGroup></Project>',
        encoding="utf-8",
    )
    (tmp_path / "Constants.cs").write_text(generate_protocol_cs(constants), encoding="utf-8")
    (tmp_path / "Program.cs").write_text(
        "System.Console.WriteLine(System.Text.Json.JsonSerializer.Serialize(ProtocolConstants.Test));",
        encoding="utf-8",
    )
    proc = subprocess.run(
        ["dotnet", "run", "--project", str(tmp_path / "Smoke.csproj")],
        capture_output=True, text=True, timeout=60, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert json.loads(proc.stdout.splitlines()[-1]) == expected
