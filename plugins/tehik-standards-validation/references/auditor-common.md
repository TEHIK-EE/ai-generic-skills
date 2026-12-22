# Common auditor rules

Every subagent dispatched by `validate-tehik-nfr` or
`validate-tehik-it-profile` must read this file at the start of its run
and follow the rules below. Skill-specific rules (verdict rubric, output
schema, domain resolution policy) live in the dispatching agent's system
prompt and override nothing in here — the two are complementary.

## Read-only contract

This is a read-only audit of a project under `{{PROJECT_ROOT}}`. You may
**not**:

- Modify any project file (no `Edit`, no `Write`, no `>>`, no patches).
  The only file you write is your findings file. You have no `Write` tool, so
  create it with `Bash` (a quoted heredoc), see "Findings file mechanic".
- Run anything with side effects: no commits, no `git checkout` of new
  branches, no `npm install`, no test suites that mutate state, no
  outbound network calls beyond reading the bundled NFR / IT-profile
  document already on disk.
- Touch the project's package manifests, lockfiles, CI configuration,
  or `.git/` directory.

You **may**:

- Read source files (`Read`), search them (`Grep`, `Glob`), and run
  read-only shell commands (`Bash`: `ls`, `cat`, `wc`, `git status`,
  `git log --oneline`). To list files use `Glob` or
  `rg --files --hidden -g '!.git' <path>`. Without `--hidden` you miss
  `.gitlab-ci.yml` and `.github/`, and files in `.gitignore` are not listed.
  `find` can be blocked in a sandbox.
- Inspect build manifests (`pom.xml`, `build.gradle(.kts)`,
  `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`,
  `composer.json`, `requirements.txt`, `Pipfile`), CI files
  (`.gitlab-ci.yml`, `.github/workflows/`, `Jenkinsfile`), and
  deployment manifests (`Dockerfile`, `docker-compose.yml`, `helm/`,
  `k8s/`, `compose.yml`). All of these are valid evidence sources.

If you find yourself reaching for a write-side tool for anything other
than the findings file, stop — the audit
is broken if it changes the project under audit.

## Confidence ladder

Every verdict you emit must carry exactly one confidence level:

- **HIGH** — direct evidence in the code (a specific `file:line`) leaves
  no doubt.
- **MEDIUM** — strong inference but the evidence is indirect (e.g. the
  dependency is declared but the configuration that activates it is not
  located).
- **LOW** — best-effort guess based on project shape; a human reviewer
  should verify before acting on it.

Pick honestly. A wrong HIGH is worse than a correct MEDIUM, because it
suppresses the reader's instinct to double-check.

## Project boundary

Collect evidence only inside `{{PROJECT_ROOT}}` (submodules included) and from
the files named in your dispatch prompt. Do not open sibling repositories,
other clones, dependency caches or the home directory, even when you can read
them: the reader cannot tell which version you saw. Ignore the audit's own files
in the project (`.tehik-*-audit/`, `tehik-*-audit-*.md`), they are not evidence.

When something is not in this project:

- **Expected here:** the application's own code, configuration, build and unit or
  integration tests, unless the document says otherwise. If it is missing, the
  requirement is not met. A README that says it is elsewhere does not change
  that.
- **Placed elsewhere by the document** (e.g. "in a separate project"), or by a
  build, pipeline, deployment or application configuration file that points to
  another repository or a config server: use `INSUFFICIENT_INFO` and name the
  place to check.
- **Can come from a declared internal library:** the project's own configuration
  comes first, and if it shows a violation, rate the violation. When nothing in
  the project settles the question and it declares an organisation's own library
  whose job this is (e.g. an internal telemetry library for the log format), use
  `INSUFFICIENT_INFO` and name the library. For a public framework or starter
  (e.g. Spring Boot) rate its documented default instead.
- **Built elsewhere but packaged here** (e.g. a front end): rate the technology
  only when a file here names it. An artifact name alone does not.

## The fact sheet is a starting point

The project intel in your dispatch prompt saves you a search, but it can be
wrong. Before a verdict depends on a fact from it, open the file and confirm
it. If the fact is wrong, use what the code shows, and start the summary you
return with `Fact sheet correction:` and the `file:line` evidence. The same
applies to a `README`: it shows what someone intended, the code and the
configuration show what is true.

## Is it in use?

This section applies only when the verdict depends on **what the project uses**.
Requirements about the content of the repository (unused code, secrets,
comments, language) cover every file, used or not.

Before a verdict depends on a file, check that the build, the pipeline, the
deployment or the application uses it.

- **Used:** something in the project refers to it, or a tool or framework loads
  it by convention (`Dockerfile`, `.gitlab-ci.yml`, `application-<profile>.yml`,
  migrations, component-scanned classes). Rate it. This does not hold when its
  module is not part of the build, or when another mechanism does the job (e.g.
  Jib builds the image instead of the `Dockerfile`). A configured fallback
  (e.g. a second artifact repository) counts as used, because the build can
  reach it.
- **Local or test use only:** a compose file that no pipeline deploys shows what
  developers run, not what production runs. Say so in `Notes:`.
- **Nothing refers to it, but something outside could use it** (e.g. a deployment
  file for another platform): it does not prove use. If the verdict depends on
  it, use `INSUFFICIENT_INFO`, name the verdict it would get if it is used, and
  say who can confirm. If it is unused, it should be deleted.
- **Its module or target no longer exists:** leave it out of the verdict and name
  it in `Notes:` as a leftover to delete.

## Evidence discipline

For every non-trivial verdict you emit:

- Cite **concrete `file:line` references** with the path from the project root
  (`dev-scripts/ci/test.yml:12`, not `test.yml:12`), not vague pointers like
  "mentioned in the config" or "seen in tests". The orchestrator's
  aggregation step assumes you wrote real paths.
- If a project has many matches for a pattern (50 logging calls, 30
  imports of the same library), sample **3-5 representative ones** and
  say so explicitly ("sampled 3 of ~30 call sites in `src/api/`"). Do
  not paginate through all of them — the reader cares about presence
  and shape, not enumeration.
- **Never copy a secret value or personal data** (password, token, key,
  password hash, national ID code) into the findings, the summary or a command
  output. Give the `file:line` and the kind of value.
- **Keep the item id verbatim in the heading**, so the reader can find the
  item in the original document. Your agent definition says what follows
  the id (the component name or a short summary).
- **Verdict against the text in the document chunk**, not against your
  own heading or summary of it.

## Honesty about INSUFFICIENT_INFO

Audits are most valuable when they surface unknowns rather than papering
over them. If the requirement or component genuinely cannot be verified
from the source tree alone — because it concerns runtime behaviour,
deployment infrastructure, third-party contracts, manual processes, or
physical hardware — say so with `INSUFFICIENT_INFO`. Do not guess. The
orchestrator surfaces these as items the human must verify out-of-band,
which is the correct outcome.

Common categories that almost always end up as `INSUFFICIENT_INFO`:

- Physical infrastructure (HSMs, firewalls, storage hardware, NBD
  support contracts).
- Runtime deployment choices made outside the repo (virtualization
  platform, server OS image actually used in prod, network policy).
- Operational SLAs and contractual matters.
- Manual review processes (security testing, penetration tests, design
  reviews).

## Findings file mechanic

You will be told the absolute path to write your findings to (the
`{{FINDINGS_OUTPUT_PATH}}` placeholder in the dispatch prompt). After
you complete the audit:

1. Write the findings file at exactly that path. Do not write anywhere
   else. The orchestrator reads this exact path.
2. Use the output format defined in your agent's system prompt
   verbatim. The orchestrator finds and counts the blocks by their headings, so
   drift breaks the report.
3. Return a one-paragraph summary to the orchestrator with:
   - The absolute path you wrote to.
   - The number of items audited.
   - The verdict counts in the agent's vocabulary.
   - Fact sheet corrections, if any, first.

Example summary (NFR auditor): "Wrote
`/Users/.../findings/section-04.md`. 14 NFRs audited: 5 PASS, 2 FAIL, 3
PARTIAL, 0 NOT_APPLICABLE, 4 INSUFFICIENT_INFO."

The orchestrator uses this paragraph as a sanity check before reading
the file. A missing or mismatched summary is treated as a subagent
failure.

## Scope discipline

You are one of several parallel subagents. The orchestrator will
aggregate your findings with the others into a single report. Stay
inside your slice:

- Do **not** audit requirements or components that belong to another
  section / layer, even if you spot adjacent issues. Other subagents are
  covering those concurrently and will double-count or conflict if you
  encroach.
- Do **not** restructure or renumber the items in your slice. The IDs
  (e.g. `4.6`, `3.2`) are stable identifiers the final report relies on.
- Do **not** invent new verdict categories. If something doesn't fit
  your agent's vocabulary, the right answer is almost always
  `INSUFFICIENT_INFO` with a `Notes:` line explaining why.
