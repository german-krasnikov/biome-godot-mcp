"""Editor identity capture for session identity enforcement.

Anchor file for Godot: project.godot (vs ProjectSettings/ProjectVersion.txt for Unity).
"""
from dataclasses import dataclass


class _CandidateIdentityError(ConnectionError):
    """A TCP endpoint answered, but could not prove it is the intended Godot Editor."""


@dataclass(frozen=True)
class EditorIdentity:
    """Immutable editor identity captured on first successful handshake."""
    project_id: str
    project_path: str

    @staticmethod
    def anchor_filename() -> str:
        """The file that proves a directory is a Godot project root."""
        return "project.godot"
