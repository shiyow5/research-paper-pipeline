"""Load a LaTeX source for the checkers: follow \\input, strip comments, keep locations.

Shared by the check_*.py scripts. Standard library only.
"""

import os
import re
import sys

INPUT = re.compile(r"\\(?:input|include|subfile)\s*\{([^{}]+)\}")
COMMENT = re.compile(r"(?<!\\)%.*")
MAX_DEPTH = 12


class Source:
    """Flattened text plus, for every line, the file and line it came from."""

    def __init__(self, main):
        self.main = main
        self.root = os.path.dirname(os.path.abspath(main))
        self.lines = []          # text of each flattened line, comments removed
        self.origin = []         # (relative file name, line number) per flattened line
        self.files = []          # files read, in order
        self.missing = []        # \input targets that could not be found
        self._read(os.path.abspath(main), 0, set())
        self.text = "\n".join(self.lines)
        self._starts = [0]
        for line in self.lines:
            self._starts.append(self._starts[-1] + len(line) + 1)

    def _resolve(self, name):
        name = name.strip()
        for cand in (name, name + ".tex"):
            path = os.path.join(self.root, cand)
            if os.path.isfile(path):
                return path
        return None

    def _read(self, path, depth, seen):
        rel = os.path.relpath(path, self.root).replace(os.sep, "/")
        with open(path, encoding="utf-8", errors="replace") as fh:
            raw = fh.read().split("\n")
        self.files.append(rel)
        seen = seen | {path}
        for number, line in enumerate(raw, 1):
            line = COMMENT.sub("", line.rstrip("\r"))
            pos = 0
            for m in INPUT.finditer(line):
                target = self._resolve(m.group(1))
                if target is None:
                    self.missing.append("%s:%d %s" % (rel, number, m.group(1)))
                    continue
                if target in seen or depth >= MAX_DEPTH:
                    self.missing.append("%s:%d cycle or nesting limit: %s" % (rel, number, target))
                    continue
                self.lines.append(line[pos:m.start()])
                self.origin.append((rel, number))
                self._read(target, depth + 1, seen)
                pos = m.end()
            self.lines.append(line[pos:])
            self.origin.append((rel, number))

    def where(self, pos):
        """'file:line' (or 'Lline' for a single-file paper) of a text offset."""
        lo, hi = 0, len(self._starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self._starts[mid] <= pos:
                lo = mid
            else:
                hi = mid - 1
        lo = min(lo, len(self.origin) - 1)
        rel, number = self.origin[lo]
        return "L%d" % number if len(self.files) == 1 else "%s:%d" % (rel, number)

    def summary(self):
        note = "%d file%s" % (len(self.files), "" if len(self.files) == 1 else "s")
        if self.missing:
            note += ", %d \\input target(s) not found: %s" % (
                len(self.missing), "; ".join(self.missing[:3]))
        return note


def utf8_output():
    """Print UTF-8 whatever the console's code page is; unencodable characters are replaced."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def load(path):
    """Return a Source, or raise OSError with a readable message."""
    return Source(path)


def braced(text, pos):
    """(content, end) of the {...} group opening at text[pos]; (None, pos) if none."""
    if pos >= len(text) or text[pos] != "{":
        return None, pos
    depth = 0
    i = pos
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[pos + 1:i], i + 1
        i += 1
    return None, pos


def blank(text, pattern, flags=0):
    """Replace every match with spaces of the same shape, so offsets stay valid."""
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=flags)
