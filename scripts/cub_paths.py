"""Resolve the recorded CUB formatting variant on any checkout."""

from pathlib import PureWindowsPath


def article_path(root, value):
    original = PureWindowsPath(value)
    if original.is_absolute() and original.parts[-4:-1] == ("data", "robustness-cub", "papers"):
        return root.joinpath(*original.parts[-4:])
    return root / value
