"""Offline, deterministic research metadata checks. No remote services."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path

def file_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def preflight(path: Path) -> dict:
    """Inspect a trusted, single-sheet Gene/LogFC workbook; does not perform GSEA."""
    from openpyxl import load_workbook
    before = file_digest(path)
    workbook = load_workbook(path, read_only=True, data_only=False, keep_links=False)
    count = missing = duplicated = invalid = numeric_text = 0
    seen = set()
    try:
        if len(workbook.sheetnames) != 1:
            raise ValueError("Expected exactly one worksheet")
        rows = iter(workbook.active.values)
        if next(rows, None) != ("Gene", "LogFC"):
            raise ValueError("Expected exactly Gene, LogFC as headers")
        for cells in rows:
            count += 1
            if count > 20000:
                raise ValueError("More than 20,000 rows; review scope")
            gene, value = cells
            key = "" if gene is None else str(gene).strip()
            if not key or key.startswith("="):
                missing += 1
            elif key in seen:
                duplicated += 1
            else:
                seen.add(key)
            try:
                if type(value) not in (int, float, str) or not math.isfinite(float(value)):
                    raise ValueError
                if isinstance(value, str):
                    numeric_text += 1
            except (ValueError, TypeError, OverflowError):
                invalid += 1
    finally:
        workbook.close()
    if file_digest(path) != before:
        raise ValueError("Workbook changed during inspection")
    status = "HOLD" if not count or missing + duplicated + invalid else ("REVIEW_NUMERIC_TEXT" if numeric_text else "REVIEW")
    return {"sha256": before, "rows": count, "missing_or_formula_id": missing,
            "duplicate_id": duplicated, "invalid_logfc": invalid,
            "numeric_text": numeric_text, "status": status}

def read_rows(path: Path, columns: list[str], limit: int) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != columns:
            raise ValueError("Expected headers: " + ", ".join(columns))
        found = []
        for row in reader:
            if len(found) >= limit:
                raise ValueError("Too many rows")
            if None in row or not all(isinstance(value, str) and value.strip() for value in row.values()):
                raise ValueError(f"Incomplete row {reader.line_num}")
            found.append({key: re.sub(r"\s+", " ", value.strip()) for key, value in row.items()})
    if not found:
        raise ValueError("Empty input")
    return found

def check_references(path: Path) -> dict:
    """Check supplied DOI syntax and duplicates, not existence or evidence."""
    rows = read_rows(path, ["authors", "title", "journal", "year", "volume", "pages", "doi"], 200)
    seen = {}
    duplicates = []
    bad = []
    formatted = []
    for index, row in enumerate(rows, 1):
        key = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", row["doi"], flags=re.I).strip()
        if not re.fullmatch(r"10\.\d{4,9}/\S+", key) or not re.fullmatch(r"\d{4}", row["year"]):
            bad.append(index)
            continue
        folded = key.casefold()
        if folded in seen:
            duplicates.append([seen[folded], index])
        else:
            seen[folded] = index
        title = row["title"] if row["title"][-1] in ".?!" else row["title"] + "."
        formatted.append(f"{index}. {row['authors'].rstrip('.')}. {title} {row['journal'].rstrip('.')}. {row['year']};{row['volume']}:{row['pages']}. doi:{key}")
    return {"formatted": formatted, "duplicate_doi_rows": duplicates, "invalid_format_rows": bad,
            "status": "HOLD" if bad or duplicates else "REVIEW",
            "warning": "Metadata formatting only. DOI existence, source authenticity and scientific support are not verified."}

def check_terms(text_path: Path, glossary_path: Path) -> dict:
    glossary = read_rows(glossary_path, ["variant", "preferred"], 200)
    text = text_path.read_text(encoding="utf-8-sig")
    if not 0 < len(text) <= 20000:
        raise ValueError("Expected 1 to 20,000 characters")
    suggestions = []
    for row in glossary:
        variant, preferred = row["variant"], row["preferred"]
        if variant == preferred:
            raise ValueError("Variant must differ from preferred")
        pattern = re.escape(variant)
        if re.match(r"[A-Za-z0-9_]", variant[0]):
            pattern = r"(?<![A-Za-z0-9_])" + pattern
        if re.match(r"[A-Za-z0-9_]", variant[-1]):
            pattern += r"(?![A-Za-z0-9_])"
        for match in re.finditer(pattern, text):
            suggestions.append({"start": match.start(), "end": match.end(), "variant": variant, "preferred": preferred})
    return {"characters": len(text), "suggestions": sorted(suggestions, key=lambda hit: hit["start"]),
            "warning": "Case-sensitive literal matches; zero-based end-exclusive offsets. No automatic replacement."}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("preflight", "references", "terms"):
        command = sub.add_parser(name)
        command.add_argument("source", type=Path)
        if name == "terms":
            command.add_argument("glossary", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "preflight":
            result = preflight(args.source)
        elif args.command == "references":
            result = check_references(args.source)
        else:
            result = check_terms(args.source, args.glossary)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if result.get("status") == "HOLD" else 0
    except (ValueError, OSError, csv.Error, ImportError) as error:
        print(f"HOLD: {error}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
