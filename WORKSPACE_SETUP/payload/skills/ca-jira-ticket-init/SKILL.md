---
name: ca-jira-ticket-init
description: Create a local Jira ticket folder and brief, capturing supplied task details and selected optional resources.
disable-model-invocation: true
---

# Initialize a ticket

Use the [self-contained ticket tool](scripts/ticket.py) with an approved Python 3.12+ interpreter.
Resolve the script relative to this skill, not to the shell's current directory. Quote its absolute path.
On macOS, use `python3 -I -S -B` if it points to the approved interpreter. Check `python3 --version`
if needed and use that installed interpreter directly. On Windows PowerShell, use
`& 'C:\Path\To\python.exe' -I -S -B` with the path to the installed interpreter.

Use the original slash-command text. Read the first token as the ticket ID. Immediately after it,
consume one exact ` - ` separator if present, or one separating space, tab or line break. Copy the
remaining text verbatim. For `/ca-jira-ticket-init A-111 - - First line`, the description begins
with `- First line`. Preserve punctuation, indentation, blank lines, Unicode and the rest of the
description. Keep supplied requirements and leave unrecorded criteria, repositories and baselines unfilled.
For an ID-only invocation, omit both description options.

For an argument-array tool, pass the entire description as one `--description=TEXT` argument.
For a macOS terminal command with multiline, quoted or shell-looking text, use `--description-stdin`
and a **quoted** here-document in one tool call. Choose a delimiter absent from every full line of the
description. Paste its original lines directly into the body, with punctuation and whitespace intact:

```sh
python3 -I -S -B '/absolute path/scripts/ticket.py' create A-111 --description-stdin <<'TICKET_DETAILS'
- Keep "Žinios", O'Reilly and {{name}}.
  Keep $(printf '%s' example) as literal text.

Keep this paragraph too.
TICKET_DETAILS
```

The tool reads UTF-8 through EOF and removes one final LF added for transport. Preserve a meaningful
trailing newline by including an extra line break before the delimiter. For a simple macOS shell
argument, single-quote the value and escape apostrophes as `'\''`. In PowerShell, a single-quoted
literal uses doubled apostrophes. Check that the native argument mode preserves embedded quotes.
Before running, compare the proposed input with the original text after the separator. If the
available command interface would alter it, stop and explain the limitation.

Add `--with plan,review,notes,files` only for resources requested
or clearly selected by the user. With no selection create only the required brief; do not ask about optional files.
Summarize the action, use normal terminal approvals, and report the actual command result.
For a newly captured description, read back the initial-details section and compare it with the
supplied text. If it differs, report the mismatch and preserve the brief for the user.
When `description_status` is `preserved-existing-brief`, explain that the existing brief was retained
and the newly supplied details were not added. Do not overwrite or append to it during initialization;
the user can request a separate requirements update later.

Resources belong to this skill: [brief](templates/brief.md), [plan](templates/plan.md),
[review](templates/review.md), [notes](templates/notes.md). The tool owns creation and repeat behavior.
Do not fetch Jira, invent requirements/baselines, edit repositories or settings, or emulate writes after a refusal.
For an archived ticket, suggest `/ca-jira-ticket-restore ID`; do not restore automatically.

If creation is incomplete, stop and report the completed and pending/unconfirmed resources.
Do not retry writes, remove the creation record, or move the ticket automatically. Follow
[manual creation recovery](../../../DAILY_WORK.md#ticket-creation-recovery); preserve existing
files and any staging bytes until the user has reconciled them.
