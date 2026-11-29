"""Godot Asset Library tools: search and install assets."""
import json
import pathlib
import urllib.error
import urllib.parse
import urllib.request

_API_BASE = "https://godotengine.org/asset-library/api"


def register(_bridge) -> None:
    """No-op: asset_lib is pure Python, no bridge needed."""


async def asset_lib_search(query: str, category: str = "") -> str:
    """Search the Godot Asset Library. Returns a text list of matching assets."""
    params: dict = {"filter": query, "max_results": "10"}
    if category:
        params["category"] = category
    url = f"{_API_BASE}/asset?{urllib.parse.urlencode(params)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "biome-godot-mcp/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        results = data.get("result", [])
        if not results:
            return f"0 results for '{query}'"
        lines = [f"{r.get('title', '?')} (id:{r.get('asset_id','?')}) [{r.get('category','?')}] ★{r.get('rating','?')}"
                 for r in results]
        return f"{len(results)} result(s):\n" + "\n".join(lines)
    except urllib.error.URLError as e:
        return f"err: HTTP request failed: {e}"
    except Exception as e:
        return f"err: {e}"


async def asset_lib_install(asset_id: str, path: str = "res://addons/") -> str:
    """Download and install an asset from the Asset Library into the project."""
    url = f"{_API_BASE}/asset/{urllib.parse.quote(str(asset_id), safe='')}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "biome-godot-mcp/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            meta = json.loads(resp.read())
        download_url = meta.get("download_url", "")
        title = meta.get("title", asset_id)
        if not download_url:
            return f"err: no download URL for asset {asset_id}"
        return await _download_and_extract(download_url, path)
    except urllib.error.URLError as e:
        return f"err: failed to fetch asset metadata: {e}"
    except Exception as e:
        return f"err: {e}"


async def _download_and_extract(download_url: str, dest_path: str) -> str:
    """Download zip from URL and extract to dest_path."""
    import io
    import os
    import zipfile

    # Validate dest_path: reject absolute paths and .. traversal
    fs_path = dest_path.replace("res://", "")
    path_parts = pathlib.PurePosixPath(fs_path).parts
    if pathlib.Path(fs_path).is_absolute() or ".." in path_parts:
        return "error: invalid destination path"

    try:
        req = urllib.request.Request(download_url, headers={"User-Agent": "biome-godot-mcp/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()

        os.makedirs(fs_path, exist_ok=True)
        dest_resolved = pathlib.Path(fs_path).resolve()

        # Validate zip entries (ZipSlip protection)
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            for member in zf.namelist():
                target = (dest_resolved / member).resolve()
                if not str(target).startswith(str(dest_resolved)):
                    return f"error: zip path traversal blocked: {member}"
            zf.extractall(fs_path)
            names = zf.namelist()

        return f"installed {len(names)} files to {dest_path}"
    except Exception as e:
        return f"err: extraction failed: {e}"
