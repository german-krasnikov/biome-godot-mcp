"""Background job tracking: register and query async operations."""
import uuid


def register(_bridge) -> None:
    """No-op: jobs is pure Python, no bridge needed."""

# In-memory job registry: job_id → {type, status}
_jobs: dict[str, dict] = {}


def register_job(job_type: str, status: str = "pending") -> str:
    """Register a new background job. Returns job_id."""
    job_id = str(uuid.uuid4())[:8]
    _jobs[job_id] = {"type": job_type, "status": status}
    return job_id


def update_job(job_id: str, status: str) -> None:
    """Update the status of an existing job."""
    if job_id in _jobs:
        _jobs[job_id]["status"] = status


async def job_status(job_id: str = "") -> str:
    """Check status of a background job. Empty job_id returns all jobs."""
    if job_id:
        job = _jobs.get(job_id)
        if not job:
            return f"err: job '{job_id}' not found"
        return f"{job_id}: {job['type']} [{job['status']}]"
    if not _jobs:
        return "0 jobs"
    lines = [f"{jid}: {j['type']} [{j['status']}]" for jid, j in _jobs.items()]
    return "\n".join(lines)
