# Verdict review

The orchestrator of `validate-tehik-nfr` and `validate-tehik-it-profile`
follows these steps after all auditors have returned and before it rolls up
the findings. Auditors work in parallel and do not see each other's results, so
a wrong line reference or a wrong shared fact reaches the report unless it is
caught here.

## What to review

1. **Every violation or coordination verdict:** `FAIL` in an NFR audit,
   `FORBIDDEN`, `UNAPPROVED` and `NEEDS_COORDINATION` in an IT Profile audit.
2. **A sample of the rest,** from different sections or layers. Take five of each
   group, or all if there are fewer:
   - `PARTIAL`
   - `PASS`, `PREFERRED` or `ACCEPTABLE`
   - `INSUFFICIENT_INFO`: could the project answer it after all?
   - `NOT_APPLICABLE` or `NOT_USED`: is it really absent?
3. **Contradictions:** the same fact or technology rated differently in two
   blocks.
4. **Corrected facts:** when an auditor reports that the fact sheet is wrong,
   check the fact, then search every findings file for it.
   A correction can be wrong too, e.g. when the auditor saw only an old copy of a
   shared CI template.
5. **Every citation, mechanically:** run
   `python3 <plugin-root>/scripts/check_citations.py --root <project-root> <workdir>/findings`.
   Open the block of every citation with a problem, whatever its verdict. Skip
   the lines that are images, hosts or other values.
6. **Evidence from shared CI templates:** when the pipeline includes templates by
   branch or tag and you can read that repository, compare the copy in the
   project with the included ref. Say in a reviewer note what differs. If you
   cannot read it, say that the copy may be out of date.

## How to review one block

Open the cited lines in the project. Do not judge from the text of the block.

- For a verdict about something missing there are no lines to open: repeat the
  search yourself, hidden files included.
- The file and line exist and say what the block claims.
- The build, the pipeline, the deployment or the application uses the file. A
  README or another guide alone does not show use.
- The evidence is inside the project root. The only exception is the included CI
  ref in item 6 above: cite it as `<repo>@<ref>:<path>:<line>` in the reviewer
  note, and give a reviewer verdict when it changes the result.
- The verdict follows from the evidence and the auditor rules.

Then search **all** findings files, not only the reviewed blocks, for secret
values and personal data, and replace each value with `<redacted>`. This is the
only thing you change in an auditor's block.

## How to record a correction

Leave the auditor's block as it is, also the status line, and add a note at its
end:

```
> **Reviewer note (<id>):** <what is wrong, with `file:line` evidence>. Reviewer verdict: <VERDICT, or "unchanged">. Reviewer recommendation: <text, "unchanged" or "none">.
```

- The verdict counts come from the status lines, so they stay the auditors'
  counts. List every changed verdict in the "Reviewer corrections" section of
  the report, so that no change is silent.
- A verdict that the review changed stays in the roll-up list of its original
  status, marked "see reviewer note". When the reviewer verdict belongs to
  another roll-up list, add the item there too, with the same mark.
- When a note changes the recommendation, use the one from the note.
- If one auditor has many wrong blocks, dispatch that section or layer again
  instead of correcting it by hand.
