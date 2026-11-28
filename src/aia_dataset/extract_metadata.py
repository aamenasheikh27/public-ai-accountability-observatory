"""Extract source text and literal metadata candidates for human review only."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .io import read_csv, sha256_file, write_csv, write_json

CANDIDATE_FIELDS = (
    "source_id",
    "filename",
    "raw_sha256",
    "field_name",
    "candidate_value",
    "source_location",
    "extraction_method",
    "verification_status",
)
LABELS = {
    "department_name": ("department", "organization", "organisation"),
    "assessment_title": ("assessment title", "title"),
    "system_name": ("system name", "name of system", "project name"),
    "impact_level": ("impact level", "impact level score", "impact score"),
    "assessment_score": ("assessment score", "total score"),
    "publication_date": ("publication date", "date published", "date of publication"),
    "update_date": ("updated", "update date", "last updated"),
    "version_label": ("version", "assessment version"),
}
LABEL_PATTERN = re.compile(
    r"^\s*(?P<label>[A-Za-z][A-Za-z0-9 /()_-]{1,60})\s*[:\u2013-]\s*(?P<value>\S.*)\s*$"
)


def _read_document(path: Path) -> tuple[list[tuple[str, str]], str]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader

        pages = PdfReader(str(path)).pages
        return [(f"page:{index}", page.extract_text() or "") for index, page in enumerate(pages, 1)], "pypdf"
    if suffix == ".docx":
        from docx import Document

        paragraphs = Document(str(path)).paragraphs
        return [(f"paragraph:{index}", paragraph.text) for index, paragraph in enumerate(paragraphs, 1)], "python-docx"
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        flattened: list[tuple[str, str]] = []

        def walk(value: object, location: str) -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    walk(child, f"{location}.{key}" if location else str(key))
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    walk(child, f"{location}[{index}]")
            elif isinstance(value, (str, int, float)):
                label = location.rsplit(".", 1)[-1].rsplit("[", 1)[0].replace("_", " ")
                flattened.append((location, f"{label}: {value}"))

        walk(data, "$")
        return flattened, "python-json"
    return [], "manual-review-required"


def _candidate_label(label: str) -> str | None:
    normalized = re.sub(r"\s+", " ", label.casefold()).strip(" :")
    for field, labels in LABELS.items():
        if normalized in labels:
            return field
    return None


def extract_candidates(manifest_path: Path, raw_dir: Path, staging_dir: Path) -> list[dict[str, str]]:
    manifest = read_csv(manifest_path)
    output_dir = staging_dir / "extraction"
    output_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str]] = []
    extraction_manifest: list[dict[str, str]] = []
    for source in manifest:
        path = raw_dir / source["filename"]
        if path.resolve().parent != raw_dir.resolve():
            raise ValueError(f"Manifest filename escapes the raw source directory: {source['filename']!r}")
        if not path.is_file():
            raise FileNotFoundError(f"Raw source referenced by manifest is missing: {path}")
        pages, method = _read_document(path)
        extracted = "\n\n".join(f"[{locator}]\n{text}" for locator, text in pages)
        if extracted:
            text_path = output_dir / f"{source['source_id']}.txt"
            text_path.write_text(extracted, encoding="utf-8", newline="\n")
            extraction_manifest.append({
                "source_id": source["source_id"],
                "filename": source["filename"],
                "raw_sha256": sha256_file(path),
                "extracted_text_path": str(text_path.relative_to(staging_dir)).replace("\\", "/"),
                "extracted_text_sha256": sha256_file(text_path),
                "method": method,
            })
        else:
            extraction_manifest.append({
                "source_id": source["source_id"],
                "filename": source["filename"],
                "raw_sha256": sha256_file(path),
                "extracted_text_path": "",
                "extracted_text_sha256": "",
                "method": method,
            })
        for locator, text in pages:
            for line in text.splitlines():
                match = LABEL_PATTERN.match(line.strip())
                if not match:
                    continue
                field = _candidate_label(match.group("label"))
                if field:
                    rows.append({
                        "source_id": source["source_id"],
                        "filename": source["filename"],
                        "raw_sha256": sha256_file(path),
                        "field_name": field,
                        "candidate_value": match.group("value").strip(),
                        "source_location": locator,
                        "extraction_method": method,
                        "verification_status": "pending",
                    })
    rows.sort(key=lambda row: (row["source_id"], row["field_name"], row["source_location"], row["candidate_value"]))
    write_csv(staging_dir / "metadata_candidates.csv", CANDIDATE_FIELDS, rows)
    write_json(staging_dir / "extraction_manifest.json", {
        "extraction_version": "0.1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "sources": sorted(extraction_manifest, key=lambda row: row["source_id"]),
        "warning": "Derived text and literal candidates are unverified staging artifacts; review against originals.",
    })
    return rows
