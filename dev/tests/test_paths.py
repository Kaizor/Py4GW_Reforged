"""Every path into the repository that the code builds must exist, also when it is built with os.path.join.
Pictures that only widgets use must be with the widgets.

    python -m unittest discover -s dev/tests
"""

from __future__ import annotations

import ast
import json
import re
import unittest
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ("apps/py4gw", "apps/bridge")
# Old places too, so that a path left behind is reported.
TOP_FOLDERS = ("apps", "Plugins", "Gameplay", "Py4GWCoreLib", "Assets", "Sources")
KNOWN = re.compile(rf"(?:{'|'.join(TOP_FOLDERS)})(?:/[^/]+)+/?")
WIDGETS = "apps/py4gw/widgets/"
# Made when something is saved, so not in the repository.
USER_DATA = "apps/py4gw/user_data"
TEXTURES = "apps/py4gw/engine/basics/assets/textures/"
# Complete sets of game pictures, and the Py4GW logo. Widgets may use these from the engine.
FOR_EVERYONE = tuple(TEXTURES + name for name in ("Consumables/", "Item Models/", "Profession_Icons/", "Skill_Icons/", "Reforged_Icon.png"))


def literal_paths(tree: ast.AST) -> Iterator[tuple[int, str]]:
    """Text that looks like a path, and the literal end of every ``os.path.join(...)`` and ``root / "a" / "b"``."""
    pieces = {id(part) for node in ast.walk(tree) if isinstance(node, ast.JoinedStr) for part in node.values}
    for node in ast.walk(tree):
        if id(node) in pieces:
            continue
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and "\n" not in node.value:
            yield node.lineno, node.value
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "join":
            yield node.lineno, "/".join(_leading_text(node.args))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            yield node.lineno, "/".join(_leading_text(_operands(node)))


def _operands(node: ast.expr) -> list[ast.expr]:
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return [*_operands(node.left), node.right]
    return [node]


def _leading_text(parts: list[ast.expr]) -> list[str]:
    """The text after the root folder, up to the first part that is only known at run time."""
    found: list[str] = []
    for part in parts:
        if isinstance(part, ast.Constant) and isinstance(part.value, str):
            found.append(part.value)
        elif found:
            break
    return found


class PathTests(unittest.TestCase):
    def test_paths_exist(self) -> None:
        self.maxDiff = None
        missing: list[str] = []
        for source in SOURCES:
            for file in (ROOT / source).rglob("*.py"):
                for line, text in literal_paths(ast.parse(file.read_text(encoding="utf-8-sig"))):
                    path = text.replace("\\", "/")
                    if KNOWN.fullmatch(path) and not path.startswith(USER_DATA) and not (ROOT / path).exists():
                        missing.append(f"{file.relative_to(ROOT).as_posix()}:{line}: {path}")
        self.assertEqual(sorted(set(missing)), [])

    def test_pictures_of_widgets_are_with_the_widgets(self) -> None:
        self.maxDiff = None
        users: dict[str, set[str]] = {}
        for source in SOURCES:
            for file in (ROOT / source).rglob("*.py"):
                for _, text in literal_paths(ast.parse(file.read_text(encoding="utf-8-sig"))):
                    path = text.replace("\\", "/").lstrip("/")
                    if path.startswith(TEXTURES) and (ROOT / path).is_file():
                        users.setdefault(path, set()).add(file.relative_to(ROOT).as_posix())
        for file in (ROOT / WIDGETS).rglob("widget.json"):
            icon = json.loads(file.read_text(encoding="utf-8-sig")).get("icon", "")
            if icon.startswith(TEXTURES):
                users.setdefault(icon, set()).add(file.relative_to(ROOT).as_posix())
        misplaced = {
            path: sorted(files)
            for path, files in users.items()
            if not path.startswith(FOR_EVERYONE) and all(file.startswith(WIDGETS) for file in files)
        }
        self.assertEqual(misplaced, {}, "Move these to the widget's folder, or to the nearest _shared folder")


if __name__ == "__main__":
    unittest.main()
