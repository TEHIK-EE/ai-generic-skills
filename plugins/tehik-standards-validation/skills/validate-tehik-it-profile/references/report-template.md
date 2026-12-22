# Final report template

This template has two clearly-marked zones, separated by two HTML comment
lines, "begin rendered report" and "end rendered report". Each appears
exactly once in this file:

1. **Rendered report skeleton** — the Markdown between the two lines.
   This is the *only* part that should appear in the final audit file.
   Replace every `{{PLACEHOLDER}}` and copy the rest verbatim. Leave out the
   two comment lines themselves.
2. **Orchestrator instructions** — everything after the "end" line. These notes describe how to expand each
   `{{PLACEHOLDER}}`. They are guidance for the orchestrator only and
   **must not** appear in the rendered report.

If you ever find yourself unsure whether a passage belongs in the report
or not: passages inside the rendered zone always render; passages outside
it never do.

---

<!-- begin rendered report -->

# TEHIK IT Profile audit — {{PROJECT_NAME}}

**Date:** {{AUDIT_DATE}}
**Project root:** `{{PROJECT_ROOT}}`
**IT Profile document:** [{{IT_PROFILE_SOURCE_URL}}]({{IT_PROFILE_SOURCE_URL}})
**IT Profile version:** {{IT_PROFILE_VERSION}}
**IT Profile fingerprint:** sha256 `{{IT_PROFILE_SOURCE_SHA}}`
**IT Profile provenance:** {{IT_PROFILE_PROVENANCE}} (`live` = freshly downloaded,
`cached` = local cache, `bundled` = snapshot shipped with the skill)
{{#IT_PROFILE_FALLBACK_REASON}}**Fallback note:** {{IT_PROFILE_FALLBACK_REASON}}{{/IT_PROFILE_FALLBACK_REASON}}

## Executive summary

The TEHIK IT Profile is a tech-stack compatibility matrix: every component
category (web server, relational DBMS, programming language, etc.) lists
*Preferred*, *Acceptable*, and *Do not select* technologies. This audit walks
the matrix layer by layer and classifies the project's actual choices into
the seven verdicts below.

{{TOTAL_COMPONENTS}} component categories across {{LAYER_COUNT}} layers were
audited. The IT Profile's *Servers* hardware standard, the
*Technical-requirement selection principles*, the *General* governance
points and the *AI Profile* are intentionally **out of scope** for a static
repository audit (see below).

| Verdict | Count | % of audited | Meaning |
|---------|------:|-------------:|---------|
| PREFERRED | {{COUNT_PREFERRED}} | {{PCT_PREFERRED}} | Project uses a Preferred-column choice |
| ACCEPTABLE | {{COUNT_ACCEPTABLE}} | {{PCT_ACCEPTABLE}} | Project uses an Acceptable-column choice, or a Do-not-select choice in a way its footnote allows |
| NEEDS_COORDINATION | {{COUNT_NEEDS_COORDINATION}} | {{PCT_NEEDS_COORDINATION}} | The matrix footnote requires coordination with the TEHIK architect |
| FORBIDDEN | {{COUNT_FORBIDDEN}} | {{PCT_FORBIDDEN}} | Project uses a Do-not-select choice that no footnote allows — violation |
| UNAPPROVED | {{COUNT_UNAPPROVED}} | {{PCT_UNAPPROVED}} | Project uses something not listed in any choice column or covered by a matrix comment — needs prior agreement |
| NOT_USED | {{COUNT_NOT_USED}} | {{PCT_NOT_USED}} | No component of this category in the project |
| INSUFFICIENT_INFO | {{COUNT_INSUFFICIENT_INFO}} | {{PCT_INSUFFICIENT_INFO}} | Cannot tell from source (deploy-time / contractual / hardware) |

{{TOP_FAILURES_BLURB}}

### Reviewer corrections

The counts above are the verdicts of the layer auditors. The orchestrator then
opened the cited lines of every FORBIDDEN, UNAPPROVED and NEEDS_COORDINATION
verdict and of a sample of the others. The verdicts it does not agree with are
listed here and explained in a reviewer note in the component block.

{{REVIEWER_CORRECTIONS}}

## Out of scope: Servers — Hardware standard

This skill **does not audit hardware standards**. Those requirements are
about physical servers — chassis redundancy, hot-swappable disks, remote
management interfaces, maintenance contracts — and cannot be verified from
source code. Treat the items below as a checklist for the procurement /
operations team.

{{SERVERS_OUT_OF_SCOPE_LIST}}

## Out of scope: IT Profile selection principles

The IT Profile opens with five general selection principles. They apply to
the project as a whole, not to any one component, and cannot be objectively
PASS/FAIL-graded from a static audit. Listed here so the reader knows they
exist and were not silently ignored.

{{SELECTION_PRINCIPLES_LIST}}

## Out of scope: General governance

The IT Profile's "General" section lists policy-level governance points
(goals, deviations for box products, annual review by the architectural
council, licence type and governance model as selection criteria). These
are not project-level checks; they describe how the IT Profile is applied
and maintained.

{{GENERAL_GOVERNANCE_LIST}}

## Out of scope: AI Profile

The IT Profile's "AI Profile" section sets organisation-level rules for AI
tools and model services (allowed assistants, coding agents, API platforms
and providers, restrictions, data protection, logging, compliance). They
govern how AI is used and procured, so a static repository audit does not
score them.

{{AI_PROFILE_LIST}}

## Layer findings

The blocks below cover every audited component category, one H3 heading per
component, in matrix order. Each block carries the project's detected
technology, the matrix's *Preferred* / *Acceptable* / *Do not select*
choices, file:line evidence from the project, and — when the verdict is
FORBIDDEN, UNAPPROVED or NEEDS_COORDINATION — a recommendation. All evidence is inlined; this report
contains no "see fragment file" links.

{{LAYER_FINDINGS_BLOCKS}}

## Critical issues (rolled up)

The items below are the FORBIDDEN and UNAPPROVED verdicts pulled out of
every layer, ordered by component id. Each entry references the matching
`### <N>.<n>` block above (which lives in the same document). Address these
first. FORBIDDEN is a direct IT Profile violation. UNAPPROVED means that the
matrix does not list the technology, so it needs prior agreement with the TEHIK
architectural council.

{{CRITICAL_ISSUES_LIST}}

## Coordination required

The components below are using choices that the IT Profile flags as
requiring coordination with the TEHIK architectural council. The
team must have explicit architect approval on file. A choice from the *Do not
select* column is not allowed without it.

{{NEEDS_COORDINATION_LIST}}

## Technologies outside the matrix rows

The project uses the technologies below, but no component row of the IT
Profile covers them, so they have no verdict and are not in the counts. Per
the IT Profile selection principles, components and products not mentioned
require prior agreement with the TEHIK architectural council.

{{OUTSIDE_MATRIX_LIST}}

## Items needing human verification (INSUFFICIENT_INFO)

These component categories cannot be confirmed from source code alone.
Treat them as a checklist for the deployment review, infrastructure audit,
or contract verification.

{{UNKNOWN_ITEMS_LIST}}

## Recommendations

{{RECOMMENDATIONS_LIST}}

## Methodology

- The skill split the upstream IT Profile matrix by technology layer and ran
  one subagent per layer in parallel. Each subagent saw only its layer's
  rows plus a short pre-flight fact sheet about this project, so context
  size remained manageable regardless of project size.
- Verdicts are: `PREFERRED`, `ACCEPTABLE`, `NEEDS_COORDINATION`, `FORBIDDEN`,
  `UNAPPROVED`, `NOT_USED`, `INSUFFICIENT_INFO`. The taxonomy preserves the
  matrix's distinctions between "the matrix prefers this", "the matrix
  accepts this with coordination", and "the matrix forbids this".
- An `UNAPPROVED` verdict means the project uses a technology not listed in
  any choice column, and no matrix comment gives it a verdict. Per the IT
  Profile selection principles, "All components and products not mentioned
  require prior agreement with the TEHIK architectural council."
- Confidence levels are `HIGH` (direct evidence), `MEDIUM` (strong
  inference), `LOW` (best-effort guess; reviewer should verify).
- Sections of the IT Profile that cannot be statically audited (Servers
  hardware standard, top-level selection principles, governance points,
  AI Profile) are listed under "Out of scope" rather than scored.
- An unlisted tool that only adds to a listed technology and does not replace
  it (e.g. Checkstyle next to SonarQube) does not set the verdict of its row.
  Programming languages are judged by the application code, unless a script
  language is in the *Do not select* column. Both are named in the notes.

## Provenance

| Field | Value |
|-------|-------|
| Skill | `tehik-standards-validation` / `validate-tehik-it-profile` |
| Skill version | {{SKILL_VERSION}} |
| Audit started at | {{AUDIT_STARTED}} |
| Audit completed at | {{AUDIT_COMPLETED}} |
| Subagents dispatched | {{SUBAGENT_COUNT}} (one per layer) |
| Total components evaluated | {{COUNT_AUDITED}} |
| IT Profile document URL | {{IT_PROFILE_SOURCE_URL}} |
| IT Profile document version | {{IT_PROFILE_VERSION}} |
| IT Profile document sha256 | `{{IT_PROFILE_SOURCE_SHA}}` |
| IT Profile document provenance | {{IT_PROFILE_PROVENANCE}} |

<!-- end rendered report -->

---

# Orchestrator instructions (do not include in the rendered report)

The notes below describe how to expand each `{{PLACEHOLDER}}` in the
rendered skeleton above. Read the placeholder you are filling, then copy
the resolved value into its slot. Discard everything in this section
before writing the final report file.

## {{LAYER_FINDINGS_BLOCKS}}

Concatenate, in layer order (1, 2, 3, …), one block per audited layer
copied verbatim from `findings/layer-NN.md`, with two differences: leave out the
`**Audited against:**` line (the report header has it) and keep the reviewer
notes that you added. Each layer block has the shape below:

```
## Layer <N>: <Layer title>

**Verdict counts:** PREFERRED=… ACCEPTABLE=… NEEDS_COORDINATION=… FORBIDDEN=… UNAPPROVED=… NOT_USED=… INSUFFICIENT_INFO=…

<optional 1-3 sentence narrative summary highlighting the layer's top
violations or surprises — useful for skim readers, but never a
substitute for the per-component list below>

### <N>.1 — <Component name from the matrix>
- **Status:** PREFERRED | ACCEPTABLE | NEEDS_COORDINATION | FORBIDDEN | UNAPPROVED | NOT_USED | INSUFFICIENT_INFO
- **Project uses:** <detected technology, or "none">
- **Matrix says:**
  - Preferred: <comma-separated leaves>
  - Acceptable: <comma-separated leaves with footnote hints>
  - Do not select: <comma-separated leaves>
- **Confidence:** HIGH | MEDIUM | LOW
- **Evidence:**
  - `path/to/file.ext:LINE` — short note on what was found
  - (omit the bullet list entirely if NOT_USED)
- **Recommendation:** <only when status is FORBIDDEN, UNAPPROVED, or NEEDS_COORDINATION>
- **Notes:** <optional, only if a caveat is worth surfacing>

> **Reviewer note (<N>.1):** <only when the review added one>

### <N>.2 — …
(repeat for every component row in layer <N>, in matrix order, with no
gaps)
```

Do not skip components, do not paraphrase them away, do not link out to
fragment files. The completeness check in Step 7 of SKILL.md counts
component headings — missing ones flag the run as incomplete.

## Reviewer verdicts in the roll-up lists

The four lists below also follow the reviewer notes: see "How to record a
correction" in `${CLAUDE_PLUGIN_ROOT}/references/verdict-review.md`.

## {{CRITICAL_ISSUES_LIST}}

Roll up every FORBIDDEN and UNAPPROVED verdict, ordered by component id.
Each entry should reference its `### <N>.<n>` block above by id and title.
Pick the format that reads best for the count:

- ≤ 5 issues → bullet list, one bullet per issue with a 1-2 sentence
  summary.
- ≥ 6 issues → a `| ID | Title | Verdict | One-line summary |` table,
  pipe-separated.

If there are zero critical issues, write the literal sentence "No
FORBIDDEN or UNAPPROVED verdicts were found."

## {{NEEDS_COORDINATION_LIST}}

Roll up every NEEDS_COORDINATION verdict in the same shape as
`{{CRITICAL_ISSUES_LIST}}`, but include the matrix footnote text so the
reader sees *why* coordination is required (e.g. "footnote [1] — must be
coordinated with TEHIK architect") and the matrix column the choice is in (or "row comment" when it is in none). If there are zero, write "No
coordination items."

## {{OUTSIDE_MATRIX_LIST}}

One bullet per technology collected in step 5, item 8 of SKILL.md: name, `file:line` evidence, what it is used for, and the row it is closest to.
If there are none, write "None found."

## {{UNKNOWN_ITEMS_LIST}}

Roll up every INSUFFICIENT_INFO verdict in the same shape. The
"What to check" column should describe the verification surface
(operations team, contract review, fleet inventory, platform repo, etc.)
— not just restate that the item is unknown. If there are zero, write
"No INSUFFICIENT_INFO items."

## {{RECOMMENDATIONS_LIST}}

Group by layer, in component-id order. Pull one recommendation per
FORBIDDEN, UNAPPROVED and NEEDS_COORDINATION component (the recommendation
already lives in the per-component block or its reviewer note; this section is a layer-grouped index of them). After
the layers, add one entry per technology in `{{OUTSIDE_MATRIX_LIST}}`.

**Do not assert specific verdict counts in narrative prose** (e.g. "the
eight INSUFFICIENT_INFO items", "the three coordination items"). The
Executive summary table already carries exact counts; restating them in
narrative is brittle and tends to drift between revisions. Write "the
platform INSUFFICIENT_INFO items", "the items under Layer 5", or
"the coordination items above" instead. If a count is genuinely needed
for emphasis, double-check it against the verdict table immediately
before writing.

## {{TOP_FAILURES_BLURB}}

A 2-4 sentence executive narrative under the verdict table that
highlights the architectural shape of the findings (e.g. "The audit
surfaced violations clustering around a single legacy Oracle spine"
rather than "There are 6 FORBIDDEN verdicts"). Same no-counts rule
applies — talk about themes, not numbers.

## {{REVIEWER_CORRECTIONS}}

One row per changed verdict: `| ID | Auditor verdict | Reviewer verdict | Why |`.
If there are none, write "The review changed no verdict."

## {{SKILL_VERSION}}

Read `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json` and copy the
`version` field verbatim (typically `1.0.0` or similar). If the file is
unreadable for any reason, write the literal value `unknown` — never
omit the row, since downstream consumers compare reports across runs and
expect the row to exist.

## Out-of-scope list placeholders

- **{{SERVERS_OUT_OF_SCOPE_LIST}}** — render every item in
  `manifest.json` → `out_of_scope.servers` as a `- ` bullet, in order.
- **{{SELECTION_PRINCIPLES_LIST}}** — same shape, from
  `out_of_scope.selection_principles`.
- **{{GENERAL_GOVERNANCE_LIST}}** — same shape, from
  `out_of_scope.general`. Render `children` as nested bullets.
- **{{AI_PROFILE_LIST}}** — one `- **<category>:** <text>` bullet per row
  in `out_of_scope.ai_profile`. When the pre-flight intel found an AI model
  integration, add a final bullet naming it (e.g. "Project integration
  found: `openai` SDK in `package.json:23`. Check it against the API
  platform, provider and restriction rows.").

## Verdict count placeholders

- **{{TOTAL_COMPONENTS}}** — `manifest.json` → `total_components`.
- **{{LAYER_COUNT}}** — number of audited layers (typically the same as
  `manifest.json` → `layer_count`, but may be smaller for partial runs).
- **{{COUNT_PREFERRED}} / COUNT_ACCEPTABLE / COUNT_NEEDS_COORDINATION /
  COUNT_FORBIDDEN / COUNT_UNAPPROVED / COUNT_NOT_USED /
  COUNT_INSUFFICIENT_INFO** — sums across all audited layers.
- **{{PCT_*}}** — corresponding percentage, formatted to one decimal
  place (e.g. `37.3%`). All seven PCT values must add up to 100 ± 0.1.
- **{{COUNT_AUDITED}}** — sum of `component_count` across the dispatched
  layers (i.e. the seven verdict counts above add up to this).

## Header / metadata placeholders

- **{{PROJECT_NAME}}** — taken from the project's package manifest
  (`name` in `package.json`, `artifactId` in `pom.xml`, `name` in
  `Cargo.toml`, `rootProject.name` in `settings.gradle(.kts)`, etc.); if no manifest exists, fall back to the basename
  of `{{PROJECT_ROOT}}`.
- **{{PROJECT_ROOT}}** — absolute path of the audited project, taken
  from the orchestrator's working state.
- **{{AUDIT_DATE}}** — ISO date (`YYYY-MM-DD`) when the orchestrator
  started the run.
- **{{AUDIT_STARTED}} / {{AUDIT_COMPLETED}}** — ISO 8601 UTC timestamps
  (`YYYY-MM-DDTHH:MM:SSZ`).
- **{{SUBAGENT_COUNT}}** — number of layer subagents the orchestrator
  actually dispatched (1 ≤ value ≤ {{LAYER_COUNT}}).
- **{{IT_PROFILE_VERSION}}** — `version` in `manifest.json`.
- **{{IT_PROFILE_SOURCE_URL}} /
  {{IT_PROFILE_SOURCE_SHA}} / {{IT_PROFILE_PROVENANCE}} /
  {{IT_PROFILE_FALLBACK_REASON}}** — from the `fetch_it_profile.py` JSON
  output. The provenance is `source` plus `fetched_at` when it is not null.
  Copy the other values verbatim. The fallback-reason line is
  conditional: emit the `**Fallback note:** ...` line only if
  `fallback_reason` is non-null in the fetch JSON.
