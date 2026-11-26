"""Pure-Python screenshot comparison tool — base64 PNG diff."""
import base64
import hashlib


def register(bridge) -> None:
    pass  # no bridge needed — pure Python


async def compare_screenshots(before: str, after: str) -> str:
    """Diff two base64 PNG screenshots and return similarity info."""
    try:
        b_bytes = base64.b64decode(before)
        a_bytes = base64.b64decode(after)
    except Exception as ex:
        return f"err: invalid base64 — {ex}"

    b_len, a_len = len(b_bytes), len(a_bytes)
    b_hash = hashlib.md5(b_bytes).hexdigest()
    a_hash = hashlib.md5(a_bytes).hexdigest()

    if b_hash == a_hash:
        return f"identical (size: {b_len} bytes, 100%)"

    size_match = b_len == a_len
    if size_match:
        diffs = sum(x != y for x, y in zip(b_bytes, a_bytes))
        pct = round(100.0 * (b_len - diffs) / b_len, 1)
        return f"differ: {diffs}/{b_len} bytes changed ({pct}% similar)"

    return (
        f"size differ: before={b_len} bytes, after={a_len} bytes"
        f"\nhash: {b_hash[:8]}... vs {a_hash[:8]}..."
    )
