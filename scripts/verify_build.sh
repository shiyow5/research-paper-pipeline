#!/usr/bin/env bash
# Build a LaTeX paper in a clean directory and report what a reviewer would see.
#
# Usage:
#   scripts/verify_build.sh [--keep-pdf DIR] paper.tex [extra files or dirs ...]
#
# Nothing is written outside a temporary directory unless --keep-pdf names a
# directory to receive <name>-cleanbuild.pdf.
#
# Copies only the files you name into an empty temporary directory and builds
# there. A paper that builds in your working directory but not here depends on
# something you forgot to ship -- a class file, a figure, a .bib.
#
# Reports: errors, undefined references, undefined citations, overfull boxes,
# page count and page size.

set -u

die() { echo "error: $*" >&2; exit 2; }

KEEP=""
if [ "${1:-}" = "--keep-pdf" ]; then
    [ $# -ge 2 ] || die "--keep-pdf needs a directory"
    KEEP=$2; shift 2
    [ -d "$KEEP" ] || die "not a directory: $KEEP"
fi
[ $# -ge 1 ] || die "usage: $0 [--keep-pdf DIR] paper.tex [extra ...]"
MAIN=$1; shift
[ -f "$MAIN" ] || die "no such file: $MAIN"

if ! command -v latexmk >/dev/null; then
    echo "latexmk not found: the clean build was NOT verified." >&2
    echo "Without TeX, inspect the PDF you already have instead:" >&2
    echo "  python3 $(dirname "$0")/check_format.py $MAIN --pdf <the pdf> [--max-pages N --paper letter]" >&2
    echo "which reports page count, paper size, unresolved ?? and unembedded fonts." >&2
    exit 3
fi

SRC_DIR=$(cd "$(dirname "$MAIN")" && pwd)
BASE=$(basename "$MAIN")
STEM=${BASE%.tex}

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

cp "$SRC_DIR/$BASE" "$WORK/" || die "could not copy $BASE"
for extra in "$@"; do
    if [ -e "$extra" ]; then
        cp -r "$extra" "$WORK/"
    elif [ -e "$SRC_DIR/$extra" ]; then
        cp -r "$SRC_DIR/$extra" "$WORK/"
    else
        echo "warning: not found, skipping: $extra" >&2
    fi
done

echo "== clean directory =="
(cd "$WORK" && find . -maxdepth 2 -not -name '.' | sed 's|^\./|  |')

echo
echo "== build =="
( cd "$WORK" && latexmk -pdf -interaction=nonstopmode -halt-on-error "$BASE" ) \
    >"$WORK/build.log" 2>&1
STATUS=$?
echo "  latexmk exit: $STATUS"

LOG="$WORK/$STEM.log"

# grep -c prints 0 and exits 1 when there is no match, so never add "|| echo 0":
# that would print 0 twice. Guard the missing-file case instead.
count() {
    if [ -f "$2" ]; then
        grep -c -- "$1" "$2" 2>/dev/null | head -1
    else
        echo 0
    fi
}

ERRORS=$(count '^! ' "$WORK/build.log")
UNDEF_REF=$(count 'Reference.*undefined' "$LOG")
UNDEF_CIT=$(count 'Citation.*undefined' "$LOG")
OVERFULL=$(count 'Overfull .hbox' "$LOG")

echo
echo "== log =="
printf '  %-26s %s\n' "errors"               "$ERRORS"
printf '  %-26s %s\n' "undefined references" "$UNDEF_REF"
printf '  %-26s %s\n' "undefined citations"  "$UNDEF_CIT"
printf '  %-26s %s\n' "overfull hboxes"      "$OVERFULL"

if [ "$ERRORS" != "0" ]; then
    echo
    echo "== first errors =="
    grep -m5 -A2 '^! ' "$WORK/build.log" | sed 's/^/  /'
fi

PDF="$WORK/$STEM.pdf"
if [ -f "$PDF" ]; then
    echo
    echo "== pdf =="
    if command -v pdfinfo >/dev/null; then
        pdfinfo "$PDF" | grep -E '^(Pages|Page size)' | sed 's/^/  /'
    elif command -v python3 >/dev/null; then
        python3 - "$PDF" <<'PY' 2>/dev/null || echo "  (install pdfinfo or pypdf for page info)"
import sys
try:
    from pypdf import PdfReader
except ImportError:
    sys.exit(1)
r = PdfReader(sys.argv[1])
box = r.pages[0].mediabox
w, h = float(box.width), float(box.height)
name = {(612, 792): "US Letter", (595, 842): "A4"}
label = next((v for k, v in name.items() if abs(w-k[0]) < 3 and abs(h-k[1]) < 3), "custom")
print("  Pages:     %d" % len(r.pages))
print("  Page size: %.0f x %.0f pts (%s)" % (w, h, label))
PY
    fi
    if [ -n "$KEEP" ]; then
        cp "$PDF" "$KEEP/${STEM}-cleanbuild.pdf" && echo "  copy saved to $KEEP/${STEM}-cleanbuild.pdf"
    fi
else
    echo
    echo "  no PDF produced"
fi

echo
if [ -s "$PDF" ] && [ "$STATUS" = "0" ] && [ "$ERRORS" = "0" ] \
   && [ "$UNDEF_REF" = "0" ] && [ "$UNDEF_CIT" = "0" ]; then
    echo "clean build (page limits are not checked here: use check_format.py --max-pages)"
    exit 0
fi
echo "build is NOT clean"
exit 1
