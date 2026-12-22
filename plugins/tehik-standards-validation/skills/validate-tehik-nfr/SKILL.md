---
name: validate-tehik-nfr
description: "Validate a software project against TEHIK's non-functional requirements (NFRs). Use this skill whenever the user asks to audit, check, verify or validate a project against TEHIK NFRs, TEHIK standards, mittefunktsionaalsed nõuded, or the TEHIK quality requirements document — even when phrased casually like 'are we TEHIK-compliant?', 'check if this passes TEHIK', 'NFR audit', 'run a TEHIK standards check', or 'how badly are we violating the TEHIK rules?'. Also trigger when the user references the TEHIK-EE/mitte-funktsionaalsed-nouded GitHub repository, asks about specific NFR section topics in a TEHIK context (logging, monitoring, source code, deployment package), or wants a Markdown report describing per-requirement compliance status. The skill fans out across parallel subagents (one per NFR section) so context stays manageable, and writes a per-requirement Markdown report at the project root."
---

# Validate TEHIK NFRs

Audit a software project against the TEHIK non-functional requirements
document and produce a Markdown report with per-requirement verdicts.

The upstream standards document lives at:
**https://raw.githubusercontent.com/TEHIK-EE/mitte-funktsionaalsed-nouded/refs/heads/main/mittefunktsionaalsed-nouded.md**

It is the published copy of the MFN (version 2.4.1 at the time of writing).
The document is bilingual: the Estonian text is authoritative and the English
translation is informative (MFN 1.6). It has an introduction (section 1) and
one large Markdown table of ~185 requirements grouped into sections 2-12.
Trying to evaluate the whole thing in one context window is a context-rot
disaster, so this skill fans the work out: one subagent per section, run in
parallel, each handed only its own slice of the document plus a pre-flight
fact sheet about the project.

## When this applies

- The user wants an end-to-end NFR audit of the current project (or a
  specific path they pass in).
- The user asks for a partial audit of one or more sections (e.g. "just
  audit the logging NFRs", "section 7 only").
- The user has produced earlier audits and wants a re-run after fixes.

## When NOT to use

- The user is asking *what* the TEHIK NFRs are, not whether their project
  meets them — answer from the document directly without invoking this
  skill's full pipeline.
- The user wants to enforce these rules at commit/CI time. That is a
  different problem (a linter / CI step), not an LLM audit. Tell them so.
- The project is empty or nearly empty (no source files). Say so and refuse
  to produce a report; the report would be all `INSUFFICIENT_INFO` rows and
  would mislead.

## Section 1 is the introduction, not requirements

Section 1 ("Sissejuhatus / Introduction", items 1.1-1.6) describes the
document itself: purpose, scope, terms, related documents, who is responsible
for MFN compliance and which language prevails. It contains no requirements
that a repository could meet or violate.

The skill therefore **must not** audit section 1. Instead:

- Skip section 1 in the dispatch step (no subagent is spawned for it).
- Surface the section 1 items in the final report under an explicit
  "Document introduction (not audited)" block, so the reader sees the
  rules that frame the audit (e.g. 1.4: deviations are agreed with the
  TEHIK architect, 1.6: the Estonian text prevails).

Requirements that point to external standards now live inside the audited
sections (for example 3.18 e-Government CFR, 3.19 IT Profile, 3.20 national
interoperability framework, WCAG in section 4, OWASP ASVS in section 9). The
section subagent rates them like any other row. When verification needs
dedicated tooling, third-party testing or manual review, the verdict is
`INSUFFICIENT_INFO` with a note on how to verify out-of-band. For 3.19 the
note points to the sibling skill `validate-tehik-it-profile`.

## Pipeline overview

```
[1] Pre-flight project intel  →  short fact sheet
[2] Fetch NFR document         →  cached file + provenance JSON
[3] Split into 12 sections     →  per-section .md + .json + manifest.json
[4] Determine application type →  custom / cots / unknown
[5] Dispatch subagents         →  one per audited section (sections 2-12),
                                  in parallel, each gets only its slice
[6] Aggregate findings         →  read each section's findings file
[7] Write final Markdown report→  tehik-nfr-audit-YYYY-MM-DD.md in project root
```

Each step is detailed below.

## Step 1: Pre-flight project intel

Before fetching anything, do a short read-only scan of the project root and
produce a fact sheet. The goal is to give every subagent a shared baseline
so 11 of them don't independently rediscover the same things. Spend at most
a few tool calls — this is a fact sheet, not an audit.

Capture, where present:

- **Languages** detected (file extensions, primary one first).
- **Build tool / package manifest** (`pom.xml`, `build.gradle(.kts)`,
  `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, etc.).
- **Frameworks** evident from manifests (Spring Boot, NestJS, Django,
  Angular, React, Vue, etc.).
- **Database access** (JPA/Hibernate, Flyway/Liquibase migrations directory,
  Prisma schema, Alembic, raw SQL).
- **Logging library** if obvious (logback config, log4j, winston, structlog).
- **CI presence** (`.gitlab-ci.yml`, `.github/workflows/`, `Jenkinsfile`).
- **Container / deployment** (`Dockerfile`, `docker-compose.yml`, helm
  charts, k8s manifests).
- **Test directories** and the test runner used.
- **Repository hint about app type** (presence of UI source, public-facing
  web routes, API-only signals).

Format the fact sheet as ~10-30 lines of bullet points. Save it as
`intel.md` in the audit's working directory. Every subagent reads that file.

Every subagent starts from this sheet, so one wrong line misleads all of them:

- Take each fact from the code or the configuration and add its `file:line`.
  Open the file, a listing from git history or a README is not enough.
- When only the README says it, write "README says" in front of it.
- When the pipeline includes CI templates from another repository, write the
  included ref, and the commit of the copy in the project when it is known
  (`git submodule status`).
- State facts, not verdicts, and leave out what you did not check.
- Do not write secret values or personal data.

## Step 2: Fetch the NFR document

Run the bundled fetch script. It uses the cached copy when that is
less than 24 hours old and not older in version than the bundled snapshot.
Otherwise it downloads the live document, and falls back to the older cached
copy and then to the bundled snapshot. It also computes a sha256 and emits
provenance metadata.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/validate-tehik-nfr/scripts/fetch_nfrs.py"
```

Capture the JSON output — its `path`, `url`, `source`, `sha256`,
`fetched_at` and `fallback_reason` fields flow into the final report.
Write the provenance as `source` plus `fetched_at` when it is not null, e.g.
`cached, downloaded 2026-12-22T18:14:10Z`.
`upstream_moved` decides whether to ask the user, see below.

If `fallback_reason` is not null, tell the user right away, before step 3,
which copy is used (`source`, `fetched_at`) and why. If `upstream_moved` is
true, the download address in the plugin is outdated and a newer version of the
document may exist: ask the user whether to continue with this copy, and
recommend updating the plugin.

Pass `--refresh` if the user explicitly asks for a fresh download. Pass
`--offline` if they say they're disconnected.

## Step 3: Split the document

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/validate-tehik-nfr/scripts/split_sections.py" \
  "<path-from-step-2>" \
  --out "<workdir>/sections" \
  --source-meta "<path-to-stored-step-2-json>"
```

This produces `section-NN-<slug>.md` and `section-NN-<slug>.json` for each
section, plus `manifest.json`. Inspect `manifest.json` to confirm 12 sections
were parsed (section 1 with `"kind": "introduction"` and sections 2-12 with
`"kind": "requirements"`) and note `version` and `total_nfrs`. If a different
number comes back, the upstream document changed structure: surface a warning
to the user and proceed with whatever sections were found. If the script
exits with `ERROR: ... not in the MFN 2.4+ bilingual format`, the fetched
file is an older or restructured document: stop and tell the user.

Section 5 (testing) nests its requirements one level deeper. Rows 5.3-5.23
are group headings (listed under `groups` in the section JSON) and the
requirements are 5.3.1, 5.3.2, and so on. Group headings are context for the
subagent, not requirements, and get no verdict.

## Step 4: Determine application type

Every MFN requirement applies to custom development. The last column of the
requirements table ("Kehtib karbitootele / Applies to box products") marks
with `V` the requirements that also apply to a box (COTS) product. Filtering
by the right type lets subagents skip rows that do not apply.

1. Inspect the project intel from step 1 and propose one of:
   - `custom` — software developed for the client (backend service,
     business application, API, front-end, public web site). Every
     requirement applies.
   - `cots` — a commercial off-the-shelf product being implemented or
     integrated. Only rows with `V` in the box-product column apply.
   - `unknown` — cannot tell from source. Audit every requirement, as for
     `custom`.
2. Confirm with the user before dispatching subagents (use
   AskUserQuestion). Lead with your best guess as the recommended option;
   they can override or pick `unknown` to be exhaustive.

If the user starts with `--app-type=<value>` or pre-states their choice,
skip the confirmation prompt.

## Step 5: Dispatch subagents

For sections 2 through 12 (NOT section 1):

1. Read `references/subagent-brief.md`.
2. Replace every `{{...}}` placeholder using the per-section data from
   `manifest.json`. `{{PROJECT_INTEL_PATH}}` is the absolute path of
   `<workdir>/intel.md`. Resolve `{{COMMON_RULES_PATH}}`
   to the absolute path of
   `${CLAUDE_PLUGIN_ROOT}/references/auditor-common.md` so the subagent
   receives a concrete path it can `Read`, and `{{CITATION_CHECK_PATH}}` to
   `${CLAUDE_PLUGIN_ROOT}/scripts/check_citations.py`.
3. Spawn one Agent in the same message per section, all in parallel.
   Use `subagent_type: tehik-standards-validation:nfr-section-auditor` —
   the agent is pinned to Sonnet and has only Read, Grep, Glob and Bash
   (Bash also writes its findings file), so do not override the subagent type unless the
   user explicitly asks for a different model or wider tool access.
   Each subagent must write its findings to
   `<workdir>/findings/section-NN.md` so a partial run can be resumed
   later.
4. Wait for all subagents to return.

Why parallel: each subagent runs in its own context window, so the
orchestrator never sees more than one section's worth of NFRs at a time
plus short summaries. This is the entire reason for the fan-out — do not
fall back to sequential or single-shot execution unless the user explicitly
asks for it.

If a subagent fails (Agent tool returns an error or no findings file), do
NOT silently continue. Report which section failed in the report under
"Section findings" with the error and a verdict of `INSUFFICIENT_INFO` for
all of that section's NFRs, so the gap is visible.

## Step 6: Aggregate findings

1. Read every `findings/section-NN.md` produced by the subagents.
2. **Review the verdicts** as
   `${CLAUDE_PLUGIN_ROOT}/references/verdict-review.md` says: open the cited
   lines for every FAIL verdict and for a sample of the rest, and add reviewer
   notes. Do this before any roll-up. The roll-ups in steps 5-7 include the
   reviewer verdicts and recommendations, as that file describes.
3. Tally verdict counts (PASS / FAIL / PARTIAL / NOT_APPLICABLE /
   INSUFFICIENT_INFO) across all audited sections, from the status lines.
4. Build the "Document introduction (not audited)" block from the section 1
   JSON: list each item (1.1-1.6) with its title and English text. State
   that the Estonian text is authoritative.
5. Roll up critical issues: every FAIL verdict, in section order.
6. Roll up unknowns: every INSUFFICIENT_INFO verdict, in section order.
7. Build a recommendations list: pull recommendations from FAIL/PARTIAL
   findings, deduplicate near-identical ones, group by section.

## Step 7: Write the report — must be SELF-CONTAINED

This is the part that goes wrong if you take shortcuts. Read it carefully.

Use `references/report-template.md` as the skeleton. Fill placeholders;
write the resulting Markdown to `<project-root>/tehik-nfr-audit-YYYY-MM-DD.md`.
`{{NFR_VERSION}}` comes from `manifest.json` → `version`, and the provenance
fields come from the step 2 JSON.

If a report file with that exact name already exists, append a `-N` suffix
rather than overwriting (the user may want to compare runs).

### The report MUST inline every audited NFR

The final report is the only artifact a reader will open. Treat it as the
single source of truth for the audit. That means:

- For every audited NFR (sections 2-12), the report must contain its full
  structured block — the H3/H4 heading, the requirement summary, the
  status line, the confidence line, the evidence bullets with concrete
  `file:line` references, the recommendation when the status needs one, and the
  reviewer note if there is one. Copy the
  block from the subagent's `findings/section-NN.md` verbatim; do not
  paraphrase it into a one-paragraph section summary.
- Section-level narrative summaries (the "this section had X PASSes, the
  highlights are Y and Z" paragraphs) are nice on top of the per-NFR list,
  not in place of it. If you only emit the narrative summary you have
  produced a half report.
- The report must NOT contain any reference like "Detailed evidence:
  `.tehik-nfr-audit/.../findings/section-NN.md`" or "see fragment file X".
  The reader must be able to read the audit end-to-end without opening
  another file. If you find yourself wanting to write such a reference,
  inline the contents instead.

Concrete shape per audited NFR (matches what the subagent wrote):

```
### NFR 8.6 — Log entries are in JSON format
- **Status:** PARTIAL
- **Confidence:** HIGH
- **Evidence:**
  - `src/main/resources/logback-spring.xml:14` configures plain pattern layout
  - `pom.xml:78` includes `logstash-logback-encoder` but it is not wired up
- **Recommendation:** Switch the appender to `LogstashEncoder` to emit JSON
```

Section 1 stays its own dedicated "Document introduction (not audited)"
block with each item inlined (no fragment file references).

### Step 8: Verify the report is complete, then clean up

Before declaring success or deleting any working artifacts:

1. **Count NFR blocks in the report.** Count headings shaped like
   `### NFR <id>` (or `#### NFR <id>` — whichever you used consistently),
   where `<id>` is the requirement number, e.g. `8.6` or `5.3.1`. The total
   must equal `total_nfrs` from `manifest.json` (sections 2-12, group
   headings and section 1 items excluded) minus any sections skipped at
   the user's request. If the count is short, the report is incomplete.
2. **If the count matches** and the file size is reasonable (rule of
   thumb: ≥ 30 KB for a full audit; the SKAIS reference report is ~120
   KB), the run succeeded. Print the absolute path to the new report to
   the user, plus a one-line summary like "MFN 2.4.1, 184 NFRs audited
   in sections 2-12: PASS=96 FAIL=14 PARTIAL=25 NOT_APPLICABLE=21
   INSUFFICIENT_INFO=28".
3. **Then delete the working directory** (`<project-root>/.tehik-nfr-audit/`
   in its entirety, not just the `<run-id>/` subdir if no other run-ids
   exist) so the project tree stays clean. The fingerprint and provenance
   are already preserved inside the final report, so nothing of value is
   lost.
4. **If the count is short, or the report looks truncated, do not delete
   the working directory.** Tell the user exactly which NFR blocks are
   missing and where the workdir is, so they can re-run or hand-patch.
   The workdir is also kept on any subagent failure or abort.

The default is "delete on success." Keeping the workdir is the explicit
exception, only when something went wrong.

## Working directory

Intermediate artifacts (sections, fact sheet, findings) live in a per-run
working directory at `<project-root>/.tehik-nfr-audit/<run-id>/` while the
audit runs:

```
<project-root>/.tehik-nfr-audit/<run-id>/
  intel.md
  source-meta.json
  sections/
    section-01-...md
    section-01-...json
    ...
    manifest.json
  findings/
    section-02.md
    ...
```

`<run-id>` is the audit timestamp (`YYYYMMDDTHHMMSSZ`). The directory is
**deleted on successful completion** (see Step 8) so the project tree is
not polluted with intermediate fragment files. It is preserved only when
the run fails verification, when a subagent aborts, or when the user
explicitly passes `--keep-workdir` for debugging.

If the user runs the skill repeatedly and the workdir is around from a
prior failed run, ask before deleting it — they may want to inspect the
old findings before the new run overwrites them.

## Partial runs

If the user asks for "just section 4" or "sections 4 and 7", do steps 1-4
as normal but only dispatch the requested sections in step 5. The aggregate
report still acknowledges the unaudited sections — list each as "skipped at
user request" rather than dropping them silently.

## Re-runs and resumability

If the working directory for a run already contains some `findings/section-NN.md`
files, treat those sections as done and skip dispatching subagents for them.
Tell the user which sections you're skipping. Pass `--refresh` semantics
through: if the user wants a clean re-run, ask whether to delete the existing
working directory first rather than mixing old and new findings.

## Failure modes to watch for

- **Upstream document changed structure** — `split_sections.py` exits with
  an unsupported-format error, returns fewer than 12 sections, or
  `manifest.json` looks malformed. Stop, tell the
  user, and ask whether to proceed with whatever was parsed.
- **Subagent timeout / error** — record the section as
  `INSUFFICIENT_INFO` with the error reason, do not retry silently.
- **No NFRs apply to the project** (e.g. user picked `cots` and the section's
  rows lack a `V` in the box-product column) — the report will be mostly
  `NOT_APPLICABLE`. That's a valid outcome; just make it obvious in the
  executive summary.
- **The user runs the skill in a non-project directory** — refuse and ask
  for a project root. Auditing a directory of unrelated files is noise.

## Bundled assets

- `scripts/fetch_nfrs.py` — fetch + cache + fingerprint the upstream doc.
- `scripts/split_sections.py` — split the doc into per-section chunks +
  parse applicability metadata (MFN 2.4+ bilingual format only).
- `references/nfr-source.md` — bundled snapshot of the NFR document used
  as offline fallback. Re-bundling on plugin updates is fine; the
  fingerprint in the report will reveal if a stale snapshot was used.
- `references/subagent-brief.md` — per-section subagent prompt template.
- `references/report-template.md` — final report skeleton.
- `${CLAUDE_PLUGIN_ROOT}/references/auditor-common.md` — rules for all auditors,
  shared with the sibling skill.
- `${CLAUDE_PLUGIN_ROOT}/references/verdict-review.md` — how the orchestrator
  reviews the verdicts, shared with the sibling skill.
- `${CLAUDE_PLUGIN_ROOT}/scripts/check_citations.py` — checks that every cited
  file and line exists, used by the auditors and by the orchestrator.

## Future skills in this plugin

The plugin (`tehik-standards-validation`) is intentionally named at a
broader level than this skill. Sibling skills validating other TEHIK
standards documents (e.g. development guidelines, security baselines) will
follow the same fan-out pattern — fetch, split, dispatch subagents,
aggregate, report. When adding a new sibling skill, mirror this directory
shape (`scripts/`, `references/`) and reuse the report-template structure.
