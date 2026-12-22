#!/usr/bin/env python3
"""Check that every `path:line` citation in audit findings exists.

Usage: check_citations.py --root <project-root> <findings.md | directory> [...]

A citation is a backticked `path:12`, `path:12-15` or `path:12,20`, with the path
from the project root. Text that looks like a citation in another form (`:12`,
`path#L12`, two paths in one pair of backticks, no backticks) is reported too,
because it would otherwise stay unchecked.

Prints one line per problem and a summary. Exits 1 when there is a problem and 2
when the input does not exist.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import re
import sys

LINES = r"\d+(?:[-–]\d+)?(?:, ?\d+(?:[-–]\d+)?)*"
CITATION = re.compile(rf"([^:]+):({LINES})")
# Same idea, but in a form that CITATION does not accept.
OTHER_FORM = re.compile(r"([^:#]*)(?::L?|#L?)\d+\b.*")
OUTSIDE = re.compile(r"`([^`:#]+)`(?::| lines? )\d+")
BARE = re.compile(r"(?<![\w./:-])([\w./-]+):\d+")
HEADING = re.compile(r"#{2,4} (?:NFR )?(\d+(?:\.\d+)+)\b")
SKIPPED_DIRS = {".git", "node_modules", ".gradle"}
# Often generated: suggest a file from here only when no other has the same name.
OUTPUT_DIRS = {"build", "target", "dist", "out"}
NOT_A_FILE = "(ignore this if it is an image, a host or another value)"


class Project:
    """The audited project tree, used to resolve cited paths."""

    def __init__(self, root: pathlib.Path):
        self.root = root
        self.by_name: dict[str, str] = {}
        output: dict[str, str] = {}
        for folder, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIPPED_DIRS and not re.match(r"\.tehik-.*-audit$", d)]
            parts = pathlib.Path(folder).relative_to(root).parts
            index = output if OUTPUT_DIRS.intersection(parts) else self.by_name
            for name in files:
                index.setdefault(name, os.path.join(*parts, name))
        self.by_name = {**output, **self.by_name}

    def knows(self, path: str) -> bool:
        """Tell whether the path, or a file with its name, exists in the project."""
        return os.path.isfile(self.root / path) or os.path.basename(path) in self.by_name

    def problem(self, path: str, lines: str) -> str | None:
        """Return why the citation is broken, or None when it is fine."""
        try:
            return self._problem(path, lines)
        except OSError as error:
            return f"cannot read the file ({error.strerror})"

    def _problem(self, path: str, lines: str) -> str | None:
        target = self.root / path
        if os.path.isabs(path) or self.root not in target.resolve().parents:
            return "outside the project root, write the path from the root"
        if not target.is_file():
            similar = self.by_name.get(os.path.basename(path))
            if similar:
                return f"no such file, write the full path (e.g. {similar})"
            return f"no such file {NOT_A_FILE}"
        with target.open(encoding="utf-8", errors="replace") as handle:
            length = sum(1 for _ in handle)
        numbers = [int(number) for number in re.findall(r"\d+", lines)]
        if min(numbers) < 1 or max(numbers) > length:
            return f"no such line, the file ends at line {length}"
        return None


def check_line(project: Project, text: str) -> tuple[int, list[str]]:
    """Return the number of citations in one line of text and their problems."""
    count, problems = 0, []
    for span in re.findall(r"`([^`]+)`", text):
        citation = CITATION.fullmatch(span)
        if citation:
            path, lines = citation.groups()
            # `postgres:16` or `localhost:8080` is an image or a host, not a file.
            if "/" not in path and "." not in path and not project.knows(path):
                continue
            count += 1
            reason = project.problem(path, lines)
            if reason:
                problems.append(f"{span} - {reason}")
            continue
        other = OTHER_FORM.fullmatch(span)
        if not other or "://" in span or "${" in span:
            continue
        path = other[1]
        if not path or project.knows(path) or re.fullmatch(r"\S*[./]\S*", path):
            count += 1
            problems.append(f"{span} - unknown form, write one `path:line` per pair of backticks {NOT_A_FILE}")
    for match in OUTSIDE.finditer(text):
        if project.knows(match[1]):
            count += 1
            problems.append(f"{match[0]} - write the line number inside the backticks")
    for match in BARE.finditer(re.sub(r"`[^`]*`|\w+://\S+", " ", text)):
        if project.knows(match[1]) or re.search(r"/[\w-]*\.\w+$", match[1]):
            count += 1
            problems.append(f"{match[0]} - write the citation in backticks {NOT_A_FILE}")
    return count, problems


def main() -> int:
    """Check all given findings files and report the problems."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", required=True, type=pathlib.Path)
    parser.add_argument("findings", nargs="+", type=pathlib.Path)
    args = parser.parse_args()

    files = []
    for item in args.findings:
        files += sorted(item.glob("*.md")) if item.is_dir() else [item]
    if not args.root.is_dir() or not files or not all(file.is_file() for file in files):
        print("ERROR: the project root or a findings file does not exist", file=sys.stderr)
        return 2

    project = Project(args.root.resolve())
    total = broken = 0
    for file in files:
        block = "-"
        for number, text in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            heading = HEADING.match(text)
            if heading:
                block = heading[1]
            count, problems = check_line(project, text)
            total += count
            broken += len(problems)
            for problem in problems:
                print(f"{file.name}:{number} [{block}] {problem}")
    print(f"{total} citations checked, {broken} with a problem")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
