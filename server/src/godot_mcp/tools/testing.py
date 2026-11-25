"""GUT testing integration — run GUT tests through the Godot plugin."""

_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def run_tests(filter: str = None, path: str = None) -> str:
    """Run GUT tests. Returns run_id for use with get_test_run."""
    args = {}
    if filter is not None:
        args["filter"] = filter
    if path is not None:
        args["path"] = path
    result = await _bridge.send("run_tests", args)
    return result.get("data", "")


async def get_test_run(run_id: str) -> str:
    """Get results for a previously started test run."""
    result = await _bridge.send("get_test_run", {"run_id": run_id})
    return result.get("data", "")


async def run_tests_wait(
    filter: str = None, path: str = None, timeout: float = 120
) -> str:
    """Run GUT tests and wait for results. Returns pass/fail summary."""
    args: dict = {"timeout": timeout}
    if filter is not None:
        args["filter"] = filter
    if path is not None:
        args["path"] = path
    result = await _bridge.send("run_tests_wait", args)
    return result.get("data", "")
