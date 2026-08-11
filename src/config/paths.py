"""
Project path configuration module.

This module provides centralized path management for the project,
ensuring consistent file access regardless of execution location.
"""

import sys
from pathlib import Path


#: Files that mark the repository root (searched upward from this module).
_ROOT_MARKERS = ("pyproject.toml", "requirements.txt")


def get_project_root() -> Path:
    current = Path(__file__).parent
    while current != current.parent:
        if any((current / marker).exists() for marker in _ROOT_MARKERS):
            return current
        current = current.parent
    raise RuntimeError(
        "Could not find project root (none of "
        f"{', '.join(_ROOT_MARKERS)} found)"
    )

def get_data_path(relative_path: str) -> Path:
    return get_project_root() / relative_path