"""Headless Godot runner for CI environments."""
import subprocess


def run_headless(project_path: str, script: str = None, timeout: int = 300) -> str:
    """Run Godot Editor headless with MCP plugin active."""
    cmd = ["godot", "--headless", "--editor", "--path", project_path]
    if script:
        cmd.extend(["--script", script])
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    output = result.stdout + result.stderr
    if result.returncode != 0:
        return f"error (exit {result.returncode}): {output}"
    return output
