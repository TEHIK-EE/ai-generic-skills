# Final report template

The orchestrator concatenates this template with subagent findings to produce
the user-facing audit report. Replace `{{...}}` placeholders during assembly.
This introduction, up to the first horizontal rule, and the notes to the
orchestrator under "Section findings" do not go into the report.

- `{{PROJECT_NAME}}` — from the package manifest (`name` in `package.json`,
  `artifactId` in `pom.xml`, `rootProject.name` in `settings.gradle(.kts)`),
  otherwise the name of the project directory.
- `{{APP_TYPE_SOURCE}}` — "confirmed by the user" or "given in the request".
- The roll-up lists also follow the reviewer notes, see
  `${CLAUDE_PLUGIN_ROOT}/references/verdict-review.md`.
- `{{REVIEWER_CORRECTIONS}}` — one row per changed verdict:
  `| ID | Auditor verdict | Reviewer verdict | Why |`. If there are none, write
  "The review changed no verdict."

---

# TEHIK NFR audit — {{PROJECT_NAME}}

**Date:** {{AUDIT_DATE}}
**Project root:** `{{PROJECT_ROOT}}`
**Application type:** {{APP_TYPE_HUMAN}} (`{{APP_TYPE}}`)
**NFR document:** MFN {{NFR_VERSION}}, [{{NFR_SOURCE_URL}}]({{NFR_SOURCE_URL}})
**NFR document fingerprint:** sha256 `{{NFR_SOURCE_SHA}}`
**NFR provenance:** {{NFR_PROVENANCE}} (`live` = freshly downloaded, `cached` =
local cache, `bundled` = snapshot shipped with the skill)
{{#NFR_FALLBACK_REASON}}**Fallback note:** {{NFR_FALLBACK_REASON}}{{/NFR_FALLBACK_REASON}}

## Executive summary

{{TOTAL_NFRS}} requirements in sections 2-12. Section 1 is the document
introduction and holds no requirements (see below).

| Verdict | Count | % of audited |
|---------|------:|-------------:|
| PASS | {{COUNT_PASS}} | {{PCT_PASS}} |
| FAIL | {{COUNT_FAIL}} | {{PCT_FAIL}} |
| PARTIAL | {{COUNT_PARTIAL}} | {{PCT_PARTIAL}} |
| NOT_APPLICABLE | {{COUNT_NA}} | {{PCT_NA}} |
| INSUFFICIENT_INFO | {{COUNT_UNKNOWN}} | {{PCT_UNKNOWN}} |

{{TOP_FAILURES_BLURB}}

### Reviewer corrections

The counts above are the verdicts of the section auditors. The orchestrator then
opened the cited lines of every FAIL verdict and of a sample of the others. The
verdicts it does not agree with are listed here and explained in a reviewer note
in the requirement block.

{{REVIEWER_CORRECTIONS}}

## Section 1: Document introduction (not audited)

Section 1 of the MFN describes the document itself (purpose, scope, terms,
related documents, responsibility for compliance, language). It contains no
requirements, so this skill does not audit it. The items frame how the audit
results are used. The Estonian text of the MFN is authoritative, the English
translation is informative.

{{SECTION_1_ITEMS_LIST}}

## Section findings

`{{SECTION_FINDINGS_BLOCKS}}` is the single biggest part of the report — it
must contain **one block per audited NFR**, copied directly from each
subagent's `findings/section-NN.md`, without the `**Audited against:**` and
`**Application type:**` lines (the report header has them) and with the reviewer
notes that you added. No fragment-file references, no
"detailed evidence: see file X" links. The reader opens this report and
sees everything.

For each audited section (2 through 12), emit:

```
## Section <N>: <title>

**Verdict counts:** PASS=… FAIL=… PARTIAL=… NOT_APPLICABLE=… INSUFFICIENT_INFO=…

<optional: a 1-3 sentence narrative summary highlighting the section's
top failures or surprises — useful for skim readers, but never a
substitute for the per-NFR list below>

### NFR <id> — <one-line summary of the requirement>
- **Status:** PASS | FAIL | PARTIAL | NOT_APPLICABLE | INSUFFICIENT_INFO
- **Confidence:** HIGH | MEDIUM | LOW
- **Evidence:**
  - `path/to/file.ext:LINE` — short note on what was found
  - (more bullets as needed; omit the bullet list entirely if NOT_APPLICABLE)
- **Recommendation:** <only when status is FAIL, PARTIAL or INSUFFICIENT_INFO>
- **Notes:** <optional, only if a caveat is worth surfacing>

> **Reviewer note (<id>):** <only when the review added one>

### NFR <id> — …

(repeat for every NFR row in section <N>, in order, with no gaps;
`<id>` is the requirement number, e.g. `4.6` or `5.3.1`)
```

Replace `{{SECTION_FINDINGS_BLOCKS}}` with all eleven section blocks
concatenated in order (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12). Do not
skip NFRs, do not paraphrase them away, do not link out to fragment
files. The completeness check in Step 8 of the SKILL counts NFR
headings; missing ones will cause the run to be flagged incomplete.

## Critical issues (rolled up)

The items below are the FAIL verdicts pulled out of every section, ordered
by section number. Each entry references the matching `### NFR <id>`
block above (which lives in the same document).

{{CRITICAL_ISSUES_LIST}}

## Items needing human verification (INSUFFICIENT_INFO)

These NFRs cannot be confirmed from source code alone. Treat them as a
checklist for the test phase, deployment review, or contract verification.

{{UNKNOWN_ITEMS_LIST}}

## Recommendations

{{RECOMMENDATIONS_LIST}}

## Methodology

- The skill split the upstream NFR document by section and ran one subagent
  per audited section in parallel. Each subagent saw only its section plus a
  short pre-flight fact sheet about this project, so context size remained
  manageable regardless of project size.
- The application type was determined as `{{APP_TYPE}}` ({{APP_TYPE_SOURCE}}).
  Every NFR applies to custom development. For a box (COTS) product, NFRs
  without a `V` in the "Applies to box products" column were marked
  `NOT_APPLICABLE` automatically.
- Verdicts are: `PASS`, `FAIL`, `PARTIAL`, `NOT_APPLICABLE`,
  `INSUFFICIENT_INFO`. The latter is reserved for requirements that cannot be
  verified from the source tree (production behaviour, manual processes,
  contractual agreements, third-party operations).
- Confidence levels are `HIGH` (direct evidence), `MEDIUM` (strong inference),
  `LOW` (best-effort guess; reviewer should verify).

## Provenance

| Field | Value |
|-------|-------|
| Skill | `tehik-standards-validation` / `validate-tehik-nfr` |
| Skill version | {{SKILL_VERSION}} |
| Audit started at | {{AUDIT_STARTED}} |
| Audit completed at | {{AUDIT_COMPLETED}} |
| Subagents dispatched | {{SUBAGENT_COUNT}} (sections 2-12) |
| Total NFRs evaluated | {{COUNT_AUDITED}} |
| NFR document version | {{NFR_VERSION}} |
| NFR document URL | {{NFR_SOURCE_URL}} |
| NFR document sha256 | `{{NFR_SOURCE_SHA}}` |
| NFR document provenance | {{NFR_PROVENANCE}} |
