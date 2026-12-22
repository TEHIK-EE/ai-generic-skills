#!/usr/bin/env python3
"""
Split the TEHIK IT Profile Markdown document into per-layer files.

The upstream document (IT-profiil.md, version 4.x and later) is bilingual
(Estonian with English in parentheses or in a parallel column). Its core is
one large 5-column compatibility matrix grouped into technology layers
(Client, Presentation, Application, Persistence, Infrastructure, Other
Aspects). Trying to evaluate every layer
in one context window blows up; this script chunks the matrix so each layer
can be handed to its own subagent.

For every layer it writes:
  out/layer-NN-<slug>.md   - readable Markdown chunk fed to the subagent.
                              Includes the upstream preamble + table header
                              + the layer's component rows verbatim.
  out/layer-NN-<slug>.json - structured records (component name, preferred /
                              acceptable / forbidden choices, footnote
                              definitions, comments) for programmatic use.

It also writes:
  out/manifest.json        - index of every layer with component counts plus
                              an out_of_scope block (General governance, the
                              technical-requirement selection principles, the
                              Servers hardware standard and the AI Profile),
                              and document provenance carried in.

The script does not decide what is in or out of scope - the orchestrator
acknowledges out_of_scope content in the final report; this script only
extracts it.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys


HEADER_CELL_PATTERN = re.compile(r"\bComponent\b", re.IGNORECASE)
# Section headings are bilingual: "## <Estonian> / <English>".
GENERAL_HEADING = re.compile(r"^##\s+(?:.+?/\s*)?General\b", re.IGNORECASE)
TECH_REQ_HEADING = re.compile(r"^##\s+.*\bTechnical requirements\b", re.IGNORECASE)
APPLIES_HEADING = re.compile(r"^##\s+.*\bApplies to building\b", re.IGNORECASE)
SERVERS_HEADING = re.compile(r"^##\s+(?:.+?/\s*)?Servers\b", re.IGNORECASE)
AI_PROFILE_HEADING = re.compile(r"^##\s+.*\bAI Profile\b", re.IGNORECASE)
VERSION_LINE = re.compile(r"\bVersion\s*:\s*([0-9][0-9.]*)", re.IGNORECASE)
TOP_ITEM_ID = re.compile(r"^(\d+)\.$")
CHILD_ITEM_ID = re.compile(r"^(\d+)\.(\d+)$")
FOOTNOTE_REF = re.compile(r"\[(\d+)\]")
FOOTNOTE_DEF_START = re.compile(r"^\s*\[(\d+)\]\s*(.*)$")


class UnsupportedFormatError(ValueError):
    """The document does not have the IT Profile 4.x bilingual structure."""


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s[:60] or "layer"


def split_pipes(line: str) -> list[str] | None:
    """Split a Markdown table row into trimmed cells. None if not a table row."""
    if not line.startswith("|"):
        return None
    parts = line.split("|")
    if len(parts) < 3:
        return None
    return [p.strip() for p in parts[1:-1]]


def is_separator_row(cells: list[str]) -> bool:
    return all(c == "" or set(c) <= {"-", ":"} for c in cells) and any("-" in c for c in cells)


def is_empty_row(cells: list[str]) -> bool:
    return all(c == "" for c in cells)


def strip_bold(text: str) -> str:
    s = text.strip()
    while s.startswith("**") and s.endswith("**") and len(s) >= 4:
        s = s[2:-2].strip()
    return s


def is_layer_separator(cells: list[str]) -> bool:
    """A layer row has bold-only content in col 0 and empty everywhere else."""
    if not cells:
        return False
    first_raw = cells[0].strip()
    rest_empty = all(c == "" for c in cells[1:])
    if not rest_empty:
        return False
    return first_raw.startswith("**") and first_raw.endswith("**") and len(first_raw) >= 4


def english_part(text: str) -> str:
    """Return the English name from "Estonian (English)", honouring nested parentheses.

    "Esitluskihi raamistik (Presentation framework (View))" -> "Presentation framework (View)".
    Text without a trailing parenthetical is returned unchanged.
    """
    s = text.strip()
    if not s.endswith(")"):
        return s
    depth = 0
    for i in range(len(s) - 1, -1, -1):
        if s[i] == ")":
            depth += 1
        elif s[i] == "(":
            depth -= 1
            if depth == 0:
                inner = s[i + 1:-1].strip()
                return inner if s[:i].strip() else s
    return s


def unescape_brackets(text: str) -> str:
    """Markdown source uses \\[1\\] to keep footnote markers literal. Unescape."""
    return text.replace("\\[", "[").replace("\\]", "]")


def parse_choice_cell(cell: str) -> dict:
    """
    Parse a Preferred / Acceptable / Do-not-select cell.

    Returns:
      {
        "raw": "<verbatim cell content with <br> intact>",
        "items": [{"text": "Spring", "footnotes": [1]}, ...]
      }
    """
    raw = cell.strip()
    if not raw:
        return {"raw": "", "items": []}
    cleaned = unescape_brackets(raw)
    parts = re.split(r"<br\s*/?>", cleaned, flags=re.IGNORECASE)
    items: list[dict] = []
    for part in parts:
        s = part.strip()
        if not s:
            continue
        s = re.sub(r"^[-*]\s+", "", s)
        if not s:
            continue
        footnotes = [int(m.group(1)) for m in FOOTNOTE_REF.finditer(s)]
        text = FOOTNOTE_REF.sub("", s).strip()
        if not text:
            continue
        items.append({"text": text, "footnotes": footnotes})
    return {"raw": raw, "items": items}


def parse_comments_cell(cell: str) -> dict:
    """
    Parse the Comments cell into footnote definitions and any general note.

    Returns:
      {
        "raw": "<verbatim>",
        "footnotes": {1: "Must be coordinated with TEHIK architect", 2: "..."},
        "general": "free text not tied to a numbered footnote, or empty"
      }
    """
    raw = cell.strip()
    if not raw:
        return {"raw": "", "footnotes": {}, "general": ""}
    cleaned = unescape_brackets(raw)
    parts = [p.strip() for p in re.split(r"<br\s*/?>", cleaned, flags=re.IGNORECASE)]
    footnotes: dict[int, list[str]] = {}
    general_buf: list[str] = []
    cur: int | None = None
    for part in parts:
        if not part:
            continue
        m = FOOTNOTE_DEF_START.match(part)
        if m:
            cur = int(m.group(1))
            footnotes.setdefault(cur, [])
            tail = m.group(2).strip()
            if tail:
                footnotes[cur].append(tail)
        else:
            if cur is not None:
                footnotes[cur].append(part)
            else:
                general_buf.append(part)
    return {
        "raw": raw,
        "footnotes": {k: " ".join(v).strip() for k, v in footnotes.items()},
        "general": " ".join(general_buf).strip(),
    }


def find_table_header(lines: list[str]) -> int:
    for i, line in enumerate(lines):
        cells = split_pipes(line)
        if cells is None:
            continue
        if any(HEADER_CELL_PATTERN.search(c) for c in cells):
            return i
    raise UnsupportedFormatError(
        "Could not locate the matrix table header (looked for a cell containing 'Component'). "
        "The document is not in the IT Profile 4.x bilingual format."
    )


def index_for(headers: list[str], substring: str) -> int | None:
    target = substring.lower()
    for idx, cell in enumerate(headers):
        if target in strip_bold(cell).lower():
            return idx
    return None


def collect_table_rows(lines: list[str], heading_idx: int) -> list[list[str]]:
    """Return the data rows of the first table after a heading (header and separator skipped)."""
    rows: list[list[str]] = []
    in_table = False
    for line in lines[heading_idx + 1:]:
        if line.startswith("#"):
            break
        cells = split_pipes(line)
        if cells is None:
            if in_table:
                break
            continue
        if not in_table:
            in_table = True  # header row
            continue
        if is_separator_row(cells) or is_empty_row(cells):
            continue
        rows.append(cells)
    return rows


def collect_numbered_table(lines: list[str], heading_idx: int) -> list[dict]:
    """
    Parse a "| Nr / No. | Eesti | English |" table into numbered items.

    Rows numbered "N." are top-level items, rows numbered "N.M" are children
    of the preceding top-level item.
    """
    items: list[dict] = []
    for cells in collect_table_rows(lines, heading_idx):
        number = strip_bold(cells[0])
        text_et = strip_bold(cells[1]) if len(cells) > 1 else ""
        text_en = strip_bold(cells[2]) if len(cells) > 2 else ""
        if TOP_ITEM_ID.match(number):
            items.append({"id": number, "text": text_en, "text_et": text_et, "children": []})
        elif CHILD_ITEM_ID.match(number) and items:
            items[-1]["children"].append({"id": number, "text": text_en, "text_et": text_et})
    return items


def collect_category_table(lines: list[str], heading_idx: int) -> list[dict]:
    """Parse a "| Kategooria / Category | Eesti | English |" table."""
    items: list[dict] = []
    for cells in collect_table_rows(lines, heading_idx):
        category_et, _, category_en = strip_bold(cells[0]).partition(" / ")
        items.append({
            "category": (category_en or category_et).strip(),
            "category_et": category_et.strip(),
            "text": cells[2] if len(cells) > 2 else "",
            "text_et": cells[1] if len(cells) > 1 else "",
        })
    return items


def flatten_first_item(items: list[dict]) -> list[dict]:
    """The document nests a list under one heading item ("Hardware standard"). Return the children."""
    if items and items[0]["children"]:
        return [{**c, "children": []} for c in items[0]["children"]]
    return items


def parse(md_text: str) -> dict:
    lines = md_text.splitlines()
    title = ""
    version = ""
    title_idx = next((i for i, line in enumerate(lines) if line.startswith("# ")), None)
    if title_idx is None:
        raise UnsupportedFormatError("Could not find the document title (a '# ' heading)")
    title = lines[title_idx][2:].strip()
    first_section_idx = next(
        (i for i in range(title_idx + 1, len(lines)) if lines[i].startswith("## ")), len(lines)
    )
    title_block = lines[title_idx:first_section_idx]
    for line in title_block:
        m = VERSION_LINE.search(line)
        if m:
            version = m.group(1)
            break

    general: list[dict] = []
    selection_principles: list[dict] = []
    servers: list[dict] = []
    ai_profile: list[dict] = []
    applies_idx: int | None = None

    for i, line in enumerate(lines):
        if GENERAL_HEADING.match(line):
            general = collect_numbered_table(lines, i)
        elif TECH_REQ_HEADING.match(line):
            selection_principles = flatten_first_item(collect_numbered_table(lines, i))
        elif SERVERS_HEADING.match(line):
            servers = flatten_first_item(collect_numbered_table(lines, i))
        elif AI_PROFILE_HEADING.match(line):
            ai_profile = collect_category_table(lines, i)
        elif APPLIES_HEADING.match(line):
            applies_idx = i

    header_idx = find_table_header(lines)
    # Preamble for each layer chunk: the title block plus the matrix heading and
    # the status legend between that heading and the matrix itself.
    preamble_lines = title_block + (lines[applies_idx:header_idx] if applies_idx is not None else [])
    header_cells = split_pipes(lines[header_idx]) or []
    sep_idx = header_idx + 1
    if sep_idx >= len(lines) or not is_separator_row(split_pipes(lines[sep_idx]) or []):
        # Some pandoc tables have header on a non-standard row; tolerate.
        sep_idx = header_idx
    header_lines = [lines[header_idx]]
    if sep_idx != header_idx:
        header_lines.append(lines[sep_idx])

    col_pref = index_for(header_cells, "preferred")
    col_acc = index_for(header_cells, "acceptable")
    col_forb = index_for(header_cells, "do not select")
    col_comm = index_for(header_cells, "comments")
    if any(c is None for c in (col_pref, col_acc, col_forb, col_comm)):
        raise UnsupportedFormatError(
            f"Matrix header missing one of the expected columns: "
            f"preferred={col_pref} acceptable={col_acc} do_not_select={col_forb} comments={col_comm}"
        )

    layers: list[dict] = []
    current: dict | None = None
    layer_seq = 0
    for i in range(sep_idx + 1, len(lines)):
        line = lines[i]
        if line.strip() == "":
            continue
        if line.lstrip().startswith("#"):
            break  # left the table
        cells = split_pipes(line)
        if cells is None:
            break
        if is_separator_row(cells) or is_empty_row(cells):
            continue
        if is_layer_separator(cells):
            layer_seq += 1
            current = {
                "number": layer_seq,
                "title": english_part(strip_bold(cells[0])),
                "title_bilingual": strip_bold(cells[0]),
                "header_line": line,
                "component_lines": [],
                "components": [],
            }
            layers.append(current)
            continue
        # Component row
        if current is None:
            # Encountered a row before any layer separator. Create an
            # implicit "Unnamed Layer" so we don't drop content silently.
            layer_seq += 1
            current = {
                "number": layer_seq,
                "title": "Unnamed Layer",
                "title_bilingual": "Unnamed Layer",
                "header_line": "",
                "component_lines": [],
                "components": [],
            }
            layers.append(current)

        name = strip_bold(cells[0])
        if not name:
            continue
        component = {
            "id": f"{current['number']}.{len(current['components']) + 1}",
            "name": english_part(name),
            "name_bilingual": name,
            "preferred": parse_choice_cell(cells[col_pref] if col_pref is not None and col_pref < len(cells) else ""),
            "acceptable": parse_choice_cell(cells[col_acc] if col_acc is not None and col_acc < len(cells) else ""),
            "forbidden": parse_choice_cell(cells[col_forb] if col_forb is not None and col_forb < len(cells) else ""),
            "comments": parse_comments_cell(cells[col_comm] if col_comm is not None and col_comm < len(cells) else ""),
            "raw_row": line,
        }
        current["component_lines"].append(line)
        current["components"].append(component)

    return {
        "title": title,
        "version": version,
        "preamble_lines": preamble_lines,
        "header_lines": header_lines,
        "layers": layers,
        "out_of_scope": {
            "general": general,
            "selection_principles": selection_principles,
            "servers": servers,
            "ai_profile": ai_profile,
        },
    }


def render_layer_md(layer: dict, preamble: list[str], header_lines: list[str], source_meta: dict) -> str:
    out: list[str] = []
    out.append(f"# TEHIK IT Profile layer {layer['number']}: {layer['title']}\n")
    out.append("> Generated by split_layers.py for a subagent. Contains only this layer's rows.\n")
    out.append(f"> Source: {source_meta.get('url', 'unknown')}\n")
    if source_meta.get("sha256"):
        out.append(f"> Source sha256: {source_meta['sha256']}\n")
    if source_meta.get("fetched_at"):
        out.append(f"> Fetched: {source_meta['fetched_at']}\n")
    if source_meta.get("source"):
        out.append(f"> Provenance: {source_meta['source']}\n")
    out.append("")
    out.append("## Document preamble (verbatim from upstream)\n")
    out.extend(preamble)
    out.append("")
    out.append(f"## Layer {layer['number']}: {layer['title']}\n")
    out.extend(header_lines)
    if layer.get("header_line"):
        out.append(layer["header_line"])
    out.extend(layer["component_lines"])
    out.append("")
    return "\n".join(out)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("doc_path", type=pathlib.Path, help="Path to the IT profile markdown (output of fetch_it_profile.py)")
    p.add_argument("--out", type=pathlib.Path, required=True, help="Output directory")
    p.add_argument("--source-meta", type=pathlib.Path, help="Optional path to fetch_it_profile.py JSON output for provenance")
    args = p.parse_args()

    md_text = args.doc_path.read_text(encoding="utf-8")
    try:
        parsed = parse(md_text)
    except UnsupportedFormatError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    if not parsed["layers"]:
        print("ERROR: parsed 0 layers - upstream document may have changed structure", file=sys.stderr)
        return 2

    source_meta: dict = {}
    if args.source_meta and args.source_meta.exists():
        try:
            source_meta = json.loads(args.source_meta.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"WARN: could not parse source-meta JSON: {e}", file=sys.stderr)

    args.out.mkdir(parents=True, exist_ok=True)

    manifest = {
        "source": source_meta,
        "title": parsed["title"],
        "version": parsed["version"],
        "layer_count": len(parsed["layers"]),
        "total_components": sum(len(layer["components"]) for layer in parsed["layers"]),
        "layers": [],
        "out_of_scope": parsed["out_of_scope"],
    }

    for layer in parsed["layers"]:
        slug = slugify(layer["title"])
        base = f"layer-{layer['number']:02d}-{slug}"
        md_path = args.out / f"{base}.md"
        json_path = args.out / f"{base}.json"

        md_path.write_text(render_layer_md(layer, parsed["preamble_lines"], parsed["header_lines"], source_meta), encoding="utf-8")
        json_path.write_text(
            json.dumps(
                {
                    "layer_number": layer["number"],
                    "layer_title": layer["title"],
                    "components": layer["components"],
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        manifest["layers"].append({
            "number": layer["number"],
            "title": layer["title"],
            "slug": slug,
            "md_path": str(md_path.resolve()),
            "json_path": str(json_path.resolve()),
            "component_count": len(layer["components"]),
            "component_ids": [c["id"] for c in layer["components"]],
        })

    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    json.dump(manifest, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
