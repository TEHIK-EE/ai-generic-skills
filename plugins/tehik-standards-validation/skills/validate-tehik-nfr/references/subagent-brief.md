# Per-section subagent brief (template)

The orchestrator interpolates the placeholders below and passes the result as
the `prompt` to a subagent (one subagent per NFR section, run in parallel).

This brief carries **only per-dispatch context** — the variables that change
per section. The invariant rules live in two other places, both loaded by the
subagent at the start of its run:

- The agent's system prompt
  (`${CLAUDE_PLUGIN_ROOT}/agents/nfr-section-auditor.md`) — verdict
  vocabulary, output format, NFR-specific gotchas.
- The shared rules file
  (`${CLAUDE_PLUGIN_ROOT}/references/auditor-common.md`) — read-only
  contract, project boundary, confidence ladder, evidence discipline,
  findings-file mechanic.

If you change a rule that lives in one of those files, do not also restate it
here. The whole point of this split is to have one source of truth per rule.

## How the orchestrator uses this file

1. Read this template.
2. For each section being audited, replace every `{{...}}` placeholder.
3. Spawn a subagent (Agent tool,
   `subagent_type: tehik-standards-validation:nfr-section-auditor`) and
   pass the filled-in template as the prompt. The agent is pinned to
   Sonnet and has only Read, Grep, Glob and Bash (Bash also writes its
   findings file) — do
   not override the subagent type unless you have a specific reason.
4. Wait for all subagents in the batch to return, then aggregate.

## Placeholders

- `{{SECTION_NUMBER}}` — integer section number (e.g. `4`)
- `{{SECTION_TITLE}}` — human title (e.g. `Logging`)
- `{{SECTION_MD_PATH}}` — absolute path to the per-section markdown chunk
- `{{PROJECT_ROOT}}` — absolute path to the project being audited
- `{{APP_TYPE}}` — one of `custom`, `cots`, `unknown`
- `{{APP_TYPE_HUMAN}}` — readable form for the report (e.g. `custom development`, `box (COTS) product`)
- `{{PROJECT_INTEL_PATH}}` — absolute path to the pre-flight fact sheet
  (`<workdir>/intel.md`)
- `{{FINDINGS_OUTPUT_PATH}}` — absolute path the subagent must write its findings to
- `{{NFR_SOURCE_URL}}` — upstream URL captured from fetch_nfrs.py
- `{{NFR_SOURCE_SHA}}` — sha256 of the upstream document at audit time
- `{{CITATION_CHECK_PATH}}` — absolute path to
  `${CLAUDE_PLUGIN_ROOT}/scripts/check_citations.py`
- `{{COMMON_RULES_PATH}}` — absolute path to
  `${CLAUDE_PLUGIN_ROOT}/references/auditor-common.md` (resolve
  `${CLAUDE_PLUGIN_ROOT}` at dispatch time so the subagent gets a
  concrete path it can `Read`)

---

## BEGIN PROMPT TEMPLATE

You are auditing section {{SECTION_NUMBER}} ("{{SECTION_TITLE}}") of the TEHIK
non-functional requirements against the software project rooted at
`{{PROJECT_ROOT}}`.

### Read these before you start

1. **Shared auditor rules:** `{{COMMON_RULES_PATH}}` — read-only contract,
   confidence ladder, evidence discipline, findings-file mechanic.
2. **The NFR section to audit:** `{{SECTION_MD_PATH}}` — a Markdown table
   chunk with the upstream preamble. Every NFR row is shaped
   `| **<id>** | <Nõude sisu> | <Seletused> | <Requirement content> | <Explanations> | <Applies to box products> |`.
   The Estonian columns are authoritative, the English ones informative.
3. **Pre-flight project intel:** `{{PROJECT_INTEL_PATH}}` — a short fact sheet
   from the orchestrator. Start from it and spend your tool calls on
   section-specific evidence. It can be wrong: confirm a fact in the code before
   a verdict depends on it, and report corrections as the shared rules say.

Every NFR applies to custom development. A `V` in the last column means the
NFR also applies to a box (COTS) product. The project's application type is
**{{APP_TYPE_HUMAN}}** (`{{APP_TYPE}}`).

### Your task

Follow the verdict rubric, output format, and NFR-specific gotchas defined in
your agent system prompt. Write your findings to:

```
{{FINDINGS_OUTPUT_PATH}}
```

Use these provenance values verbatim in the findings file's header lines:

- **Audited against:** `{{NFR_SOURCE_URL}}` (sha256 `{{NFR_SOURCE_SHA}}`)
- **Application type:** {{APP_TYPE_HUMAN}}

Before you finish, check your citations and correct the broken ones:

```bash
python3 "{{CITATION_CHECK_PATH}}" --root "{{PROJECT_ROOT}}" "{{FINDINGS_OUTPUT_PATH}}"
```

When you finish, return the one-paragraph summary defined in the shared
rules (path written + verdict counts). The orchestrator uses that paragraph
as a sanity check before reading the file.

## END PROMPT TEMPLATE
