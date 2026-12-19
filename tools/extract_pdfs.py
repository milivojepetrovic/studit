#!/usr/bin/env python3
"""Extract a course workspace's source PDFs into page-marked text chunks.

Usage:
    python3 tools/extract_pdfs.py .courses/<slug>
    python3 tools/extract_pdfs.py .courses/<slug> --only <source-slug> [...]

Reads <course>/course.json. For each source, resolves "file" relative to
<course>/docs/ and writes 50-page chunks to
<course>/raw/<source-slug>/pages-NNNN-NNNN.txt (1-based, inclusive). Each page
is preceded by an "=== PAGE N ===" marker, where N is the PDF page index the
user sees in a viewer, so KB citations can be opened directly.

Pages with almost no text (diagrams, scans) are listed in
raw/<source-slug>/EMPTY-PAGES.txt. Scanned books need OCR before extraction.

Safe to re-run: a source's old chunks are removed before it is re-extracted.
Requires pypdf (pip install pypdf).
"""
import argparse
import json
import logging
import re
import sys
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - environment check
    print("pypdf is not installed: pip install pypdf", file=sys.stderr)
    raise SystemExit(2)

logging.getLogger("pypdf").setLevel(logging.ERROR)  # malformed-xref noise

CHUNK = 50
EMPTY_THRESHOLD = 20  # characters; fewer means "likely image-only"


def clean(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract(reader: PdfReader, out_dir: Path, slug: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("pages-*.txt"):
        old.unlink()

    n = len(reader.pages)
    empty: list[int] = []
    for start in range(0, n, CHUNK):
        end = min(start + CHUNK, n)
        parts = []
        for i in range(start, end):
            try:
                text = clean(reader.pages[i].extract_text() or "")
                if len(text) < EMPTY_THRESHOLD:
                    empty.append(i + 1)
            except Exception as exc:  # noqa: BLE001 - never abort the document
                text = f"[extraction error: {exc}]"
                empty.append(i + 1)
            parts.append(f"=== PAGE {i + 1} ===\n{text}\n")
        chunk = out_dir / f"pages-{start + 1:04d}-{end:04d}.txt"
        chunk.write_text("\n".join(parts), encoding="utf-8")

    empty_file = out_dir / "EMPTY-PAGES.txt"
    if empty:
        empty_file.write_text(
            f"# {slug}: {len(empty)} of {n} pages have < {EMPTY_THRESHOLD} chars "
            "of text (likely diagrams/scans or extraction errors)\n"
            + "\n".join(str(p) for p in empty)
            + "\n",
            encoding="utf-8",
        )
    elif empty_file.exists():
        empty_file.unlink()

    note = f" ({len(empty)} likely image-only)" if empty else ""
    print(f"{slug}: {n} pages -> {out_dir}{note}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("course", type=Path, help="course workspace, e.g. .courses/<slug>")
    ap.add_argument("--only", nargs="+", metavar="SOURCE_SLUG",
                    help="extract only these source slugs")
    args = ap.parse_args()

    course = args.course.resolve()
    config_path = course / "course.json"
    if not config_path.is_file():
        print(f"MISSING: {config_path}", file=sys.stderr)
        return 1
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
        sources = config["sources"]
    except (json.JSONDecodeError, KeyError) as exc:
        print(f"INVALID course.json: {exc}", file=sys.stderr)
        return 1

    if args.only:
        known = {s.get("slug") for s in sources if isinstance(s, dict)}
        unknown = sorted(set(args.only) - known)
        if unknown:
            print(f"UNKNOWN source slug(s): {', '.join(unknown)}", file=sys.stderr)
            return 1
        sources = [s for s in sources if isinstance(s, dict) and s.get("slug") in args.only]

    # Validate everything before touching raw/, so a bad source never leaves
    # the corpus half re-extracted.
    errors = []
    for i, src in enumerate(sources):
        if not isinstance(src, dict) or not src.get("file") or not src.get("slug"):
            errors.append(f"INVALID source #{i + 1} in course.json: needs \"file\" and \"slug\"")
        elif not (course / "docs" / src["file"]).is_file():
            errors.append(f"MISSING: {course / 'docs' / src['file']}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    readers = []
    for src in sources:
        pdf = course / "docs" / src["file"]
        try:
            reader = PdfReader(pdf)
            if reader.is_encrypted:
                reader.decrypt("")
            len(reader.pages)
        except Exception as exc:  # noqa: BLE001 - report clearly, extract nothing
            print(f"ERROR: {pdf}: {exc}", file=sys.stderr)
            return 1
        readers.append((src, reader))

    for src, reader in readers:
        extract(reader, course / "raw" / src["slug"], src["slug"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
