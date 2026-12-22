#!/usr/bin/env python3
"""
Split the TEHIK NFR Markdown document into per-section files.

The upstream document (mittefunktsionaalsed-nouded.md, MFN 2.4 and later) is
bilingual (Estonian text is authoritative, English is informative) and has two
tables:

  - "## 1. Sissejuhatus / introduction": items 1.1-1.6 describing the document
    itself (purpose, scope, related documents, language). Not requirements.
  - "## 2. Mittefunktsionaalsed nõuded / non-functional requirements": one
    table of ~150 requirements grouped into sections 2-12. Columns:
    Nr | Nõude sisu | Seletused | Requirement content | Explanations |
    Kehtib karbitootele / Applies to box products.

Every requirement applies to custom development. The last column marks with
`V` the requirements that also apply to box (COTS) products.

Section 5 (testing) nests its requirements one level deeper: rows 5.3-5.23
are group headings (bold title + purpose) and the requirements are 5.3.1,
5.3.2, ... Group rows are kept in the chunk for context and listed under
"groups" in the JSON, but they are not counted as requirements.

For every section it writes:
  out/section-NN-<slug>.md     - readable Markdown chunk fed to the subagent.
                                  Includes the upstream preamble + table header
                                  + the section's rows verbatim.
  out/section-NN-<slug>.json   - structured records (id, requirement text in
                                  both languages, explanations, applicability)
                                  for programmatic filtering by the orchestrator.

It also writes:
  out/manifest.json            - index of every section with NFR counts and
                                  applicability stats, plus document metadata
                                  (version, URL, sha256, fetched_at) carried in.

The script does *not* decide which sections are in or out of scope. Section 1
is emitted like any other with `"kind": "introduction"`. Skipping it is the
orchestrator's job.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

VERSION_RE = re.compile(r"vers(?:ioon|ion)\s*(?:/\s*version)?\s*:\s*([0-9][0-9.]*)", re.IGNORECASE)
INTRO_HEADING_RE = re.compile(r"^##\s+1\.\s+(.+?)\s*$")
SECTION_HEADER_RE = re.compile(r"^(\d+)\.\s+(.+?)$")
NFR_ID_RE = re.compile(r"^\d+(?:\.\d+)+$")
INTRO_ITEM_RE = re.compile(r"^(\d+\.\d+)\s+(.+)$")


class UnsupportedFormatError(ValueError):
    """The document does not have the MFN 2.4+ bilingual table structure."""


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s[:60] or "section"


def split_pipes(line: str) -> list[str] | None:
    """Split a Markdown table row into cells. Returns None if not a table row."""
    if not line.startswith("|"):
        return None
    parts = line.split("|")
    if len(parts) < 3:
        return None
    return [p.strip() for p in parts[1:-1]]


def is_separator_row(cells: list[str]) -> bool:
    return all(c == "" or set(c) <= {"-", ":"} for c in cells) and any("-" in c for c in cells)


def strip_bold(text: str) -> str:
    return text.strip().removeprefix("**").removesuffix("**").strip()


def split_bilingual(text: str) -> tuple[str, str]:
    """Split "Estonian / English" into (et, en). Text without " / " is shared."""
    if " / " in text:
        et, en = text.rsplit(" / ", 1)
        en = en.strip()
        return et.strip(), en[:1].upper() + en[1:]
    return text, text


def is_group_heading(cell: str) -> bool:
    """A requirement-id row whose content cell is entirely bold is a group heading."""
    c = cell.strip()
    return len(c) > 4 and c.startswith("**") and c.endswith("**") and "**" not in c[2:-2]


def applies(cell: str) -> bool:
    return cell.strip().upper() == "V"


def find_header(lines: list[str], start: int, required: tuple[str, ...]) -> int | None:
    for i in range(start, len(lines)):
        cells = split_pipes(lines[i])
        if cells is None:
            continue
        joined = " ".join(strip_bold(c).lower() for c in cells)
        if all(r in joined for r in required):
            return i
    return None


def col_index(header_cells: list[str], label: str) -> int | None:
    for idx, cell in enumerate(header_cells):
        if label in strip_bold(cell).lower():
            return idx
    return None


def check_separator(lines: list[str], header_idx: int) -> None:
    sep_cells = split_pipes(lines[header_idx + 1]) if header_idx + 1 < len(lines) else None
    if sep_cells is None or not is_separator_row(sep_cells):
        raise UnsupportedFormatError(f"Expected separator row after table header at line {header_idx + 1}")


def parse_introduction(lines: list[str]) -> dict | None:
    """Parse the "1. Sissejuhatus / introduction" table into a section-1 record."""
    heading_idx = next((i for i, line in enumerate(lines) if INTRO_HEADING_RE.match(line)), None)
    if heading_idx is None:
        return None
    title_et, title_en = split_bilingual(INTRO_HEADING_RE.match(lines[heading_idx]).group(1))
    header_idx = find_header(lines, heading_idx, ("nr",))
    if header_idx is None:
        return None
    check_separator(lines, header_idx)
    section = {
        "number": 1,
        "kind": "introduction",
        "title": title_en,
        "title_et": title_et,
        "header_line": lines[heading_idx],
        "table_header": [lines[header_idx], lines[header_idx + 1]],
        "nfr_lines": [],
        "nfrs": [],
        "groups": [],
    }
    for line in lines[header_idx + 2:]:
        cells = split_pipes(line)
        if cells is None:
            break
        m = INTRO_ITEM_RE.match(strip_bold(cells[0]))
        if not m:
            continue
        item_title_et, item_title_en = split_bilingual(m.group(2))
        section["nfr_lines"].append(line)
        section["nfrs"].append({
            "id": m.group(1),
            "title": item_title_en,
            "title_et": item_title_et,
            "raw_row": line,
            "requirement": cells[2] if len(cells) > 2 else "",
            "requirement_et": cells[1] if len(cells) > 1 else "",
            "explanation": "",
            "explanation_et": "",
            "applies_to": {"custom": False, "cots": False},
        })
    return section


def parse(md_text: str) -> tuple[str, list[str], list[str], list[dict]]:
    """Return (version, preamble_lines, header_lines, sections).

    version: document version string, e.g. "2.4.1" ("" if not found)
    preamble_lines: verbatim lines before the requirements table (version,
                    introduction table, section heading)
    header_lines: the column-header + separator rows of the requirements table
    sections: list of {number, kind, title, title_et, header_line, nfr_lines, nfrs}
    """
    lines = md_text.splitlines()

    version = ""
    for line in lines[:10]:
        m = VERSION_RE.search(line)
        if m:
            version = m.group(1)
            break

    table_start = find_header(lines, 0, ("nr", "requirement content", "explanations"))
    if table_start is None:
        raise UnsupportedFormatError(
            "Could not locate the requirements table header (looked for 'Requirement content' "
            "and 'Explanations'). The document is not in the MFN 2.4+ bilingual format."
        )
    check_separator(lines, table_start)
    header_cells = split_pipes(lines[table_start]) or []

    col_req_et = col_index(header_cells, "nõude sisu")
    col_expl_et = col_index(header_cells, "seletused")
    col_req_en = col_index(header_cells, "requirement content")
    col_expl_en = col_index(header_cells, "explanations")
    col_cots = col_index(header_cells, "box product")
    missing = [
        name for name, idx in (
            ("Nõude sisu", col_req_et), ("Seletused", col_expl_et),
            ("Requirement content", col_req_en), ("Explanations", col_expl_en),
            ("Applies to box products", col_cots),
        ) if idx is None
    ]
    if missing:
        raise UnsupportedFormatError(f"Requirements table header is missing columns: {', '.join(missing)}")

    sections: list[dict] = []
    intro = parse_introduction(lines[:table_start])
    if intro:
        sections.append(intro)

    def get(cells: list[str], idx: int) -> str:
        return cells[idx] if idx < len(cells) else ""

    current: dict | None = None
    for line in lines[table_start + 2:]:
        cells = split_pipes(line)
        if cells is None or is_separator_row(cells):
            continue

        first = strip_bold(cells[0])
        rest_empty = all(c == "" for c in cells[1:])
        section_match = SECTION_HEADER_RE.match(first) if rest_empty else None
        if section_match:
            title_et, title_en = split_bilingual(strip_bold(section_match.group(2)))
            current = {
                "number": int(section_match.group(1)),
                "kind": "requirements",
                "title": title_en,
                "title_et": title_et,
                "header_line": line,
                "nfr_lines": [],
                "nfrs": [],
                "groups": [],
            }
            sections.append(current)
            continue

        if not NFR_ID_RE.match(first) or current is None:
            continue

        current["nfr_lines"].append(line)
        if is_group_heading(get(cells, col_req_et)):
            current["groups"].append({
                "id": first,
                "title": strip_bold(get(cells, col_req_en)),
                "title_et": strip_bold(get(cells, col_req_et)),
                "purpose": get(cells, col_expl_en),
                "purpose_et": get(cells, col_expl_et),
            })
            continue
        current["nfrs"].append({
            "id": first,
            "raw_row": line,
            "requirement": get(cells, col_req_en),
            "explanation": get(cells, col_expl_en),
            "requirement_et": get(cells, col_req_et),
            "explanation_et": get(cells, col_expl_et),
            "applies_to": {"custom": True, "cots": applies(get(cells, col_cots))},
        })

    preamble = lines[:table_start]
    return version, preamble, [lines[table_start], lines[table_start + 1]], sections


def render_section_md(
    section: dict,
    preamble: list[str],
    header_lines: list[str],
    source_meta: dict,
) -> str:
    out: list[str] = []
    out.append(f"# TEHIK NFR section {section['number']}: {section['title']}\n")
    out.append("> Generated by split_sections.py for a subagent. Contains only this section's rows.\n")
    out.append("> The Estonian text is authoritative. The English translation is informative (MFN 1.6).\n")
    out.append(f"> Source: {source_meta.get('url', 'unknown')}\n")
    if source_meta.get("sha256"):
        out.append(f"> Source sha256: {source_meta['sha256']}\n")
    if source_meta.get("fetched_at"):
        out.append(f"> Fetched: {source_meta['fetched_at']}\n")
    if source_meta.get("source"):
        out.append(f"> Provenance: {source_meta['source']}\n")
    out.append("")
    if section["kind"] == "introduction":
        out.append(f"## Section {section['number']}: {section['title']}\n")
        out.extend(section["table_header"])
        out.extend(section["nfr_lines"])
        out.append("")
        return "\n".join(out)
    out.append("## Document preamble (verbatim from upstream)\n")
    out.extend(preamble)
    out.append("")
    out.append(f"## Section {section['number']}: {section['title']}\n")
    out.extend(header_lines)
    out.append(section["header_line"])
    out.extend(section["nfr_lines"])
    out.append("")
    return "\n".join(out)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("nfr_path", type=pathlib.Path, help="Path to the NFR markdown (output of fetch_nfrs.py)")
    p.add_argument("--out", type=pathlib.Path, required=True, help="Output directory")
    p.add_argument("--source-meta", type=pathlib.Path, help="Optional path to fetch_nfrs.py JSON output for provenance")
    args = p.parse_args()

    md_text = args.nfr_path.read_text(encoding="utf-8")
    try:
        version, preamble, header_lines, sections = parse(md_text)
    except UnsupportedFormatError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    if not any(s["kind"] == "requirements" for s in sections):
        print("ERROR: parsed 0 requirement sections - upstream document may have changed structure", file=sys.stderr)
        return 2

    source_meta: dict = {}
    if args.source_meta and args.source_meta.exists():
        try:
            source_meta = json.loads(args.source_meta.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"WARN: could not parse source-meta JSON: {e}", file=sys.stderr)

    args.out.mkdir(parents=True, exist_ok=True)

    requirement_sections = [s for s in sections if s["kind"] == "requirements"]
    manifest = {
        "source": source_meta,
        "version": version,
        "section_count": len(sections),
        "requirement_section_count": len(requirement_sections),
        "total_nfrs": sum(len(s["nfrs"]) for s in requirement_sections),
        "sections": [],
    }

    for s in sections:
        slug = slugify(s["title"])
        base = f"section-{s['number']:02d}-{slug}"
        md_path = args.out / f"{base}.md"
        json_path = args.out / f"{base}.json"

        md_path.write_text(render_section_md(s, preamble, header_lines, source_meta), encoding="utf-8")
        json_path.write_text(
            json.dumps(
                {
                    "section_number": s["number"],
                    "section_kind": s["kind"],
                    "section_title": s["title"],
                    "section_title_et": s["title_et"],
                    "groups": s["groups"],
                    "nfrs": s["nfrs"],
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        applic = {"custom": 0, "cots": 0}
        for n in s["nfrs"]:
            for k, v in n["applies_to"].items():
                applic[k] += int(v)

        manifest["sections"].append({
            "number": s["number"],
            "kind": s["kind"],
            "title": s["title"],
            "title_et": s["title_et"],
            "slug": slug,
            "md_path": str(md_path.resolve()),
            "json_path": str(json_path.resolve()),
            "nfr_count": len(s["nfrs"]),
            "nfr_ids": [n["id"] for n in s["nfrs"]],
            "group_count": len(s["groups"]),
            "applicable_counts": applic,
        })

    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    json.dump(manifest, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
