# Release notes

For supported environments and workarounds that apply to this package, see [compatibility and known limitations](COMPATIBILITY.md).

## 0.1.28 — 1 December 2026

The macOS pilot now records successful default setup and refresh launched from Finder, plus default and renamed setup from a GitHub source download. The existing Terminal profile controls whether the window stays visible after the launcher exits. If you already use 0.1.27, you can continue using your current workspace.

## 0.1.27 — 30 November 2026

- New workspaces recommend the **Copilot** session target and install a shared instruction that applies across the workspace. The macOS pilot exercised all six skills in default and relocated workspaces.
- New workspaces exclude `tickets/archive/` from the VS Code Search view. Keep in-progress tickets active, archive them when finished, and name the intended ticket or attach its brief when several are active. Copilot can still pick up unselected active ticket text through search.
- Setup, refresh and diagnostics wrap prose to fit narrow terminals while keeping paths copyable.

Existing workspaces retain their installed files. To use the updated orientation and tools, run setup in a fresh folder and transfer your content. To apply only the archive search filter, add `tickets/archive/**` under **Workspace Settings → Search: Exclude**.

## 0.1.26 — 30 November 2026

- New workspaces tell Copilot to keep ticket folders out of general project questions and use an explicitly selected brief for ticket tasks. The Copilot guide shows how to check ticket access. An intermittent unselected-ticket read still occurred in the macOS Local retest.

Existing workspaces keep their installed files. To adopt only the guidance, adapt the ticket-scope wording in your AI Work folder's `.github/copilot-instructions.md` and `COPILOT_GUIDE.md`, preserving your existing links and custom instructions.

## 0.1.25 — 30 November 2026

- Download `code-ai-workspace-0.1.25.zip` for either the macOS or Windows launcher. The README inside the ZIP explains that testing has focused on macOS and native Windows 11 compatibility is still unverified.

## 0.1.24 — 30 November 2026

- Setup and daily tools require a manually installed, approved Python 3.12 or later. This pilot was tested with Python 3.15.0.
- Interactive setup installs the files and settings verified for its preview. Git checkout settings preserve the reviewed file bytes for source installs.
- Copilot refresh applies the approved repository changes. If the plan changes, approve a fresh preview. The skill gives the actual launcher path for recovery if refreshing interrupts chat.
- Copilot ticket creation preserves multiline details and punctuation. An edited brief is preserved on repeat, and ticket archive and restore preserve ordinary POSIX permission bits.
- The optional Python commands render as standard Markdown in the generated daily guide. Validation handles removal of the synthetic knowledge guide, skips code examples when checking links, reports malformed URLs individually, and reads CRLF skill metadata.

To adopt this release from an existing workspace, arrange an approved interpreter, initialize a fresh directory and transfer approved content manually. See the [setup guide](SETUP_GUIDE.md#troubleshooting-and-verification-limits).

## 0.1.23 — 19 November 2026

- New workspaces include editable branch-name and commit-message examples in the project overview. Use the overview to record conventions for each repository.
- The installation package includes the MIT license. Setup also places a copy beside the installed daily tools.
- The [compatibility guide](COMPATIBILITY.md) collects platform limits, known issues and workarounds.

Existing workspaces keep their installed files. To adopt just the naming guidance, copy the relevant examples into your project overview. For the complete package, follow the [setup guide](SETUP_GUIDE.md#troubleshooting-and-verification-limits).

## 0.1.22 — 1 November 2026

Ticket creation now verifies prepared files and publishes them without overwriting existing files. If creation is interrupted, a marker identifies the incomplete ticket. Follow **Ticket creation recovery** in the generated AI Work folder's `DAILY_WORK.md` before retrying creation, archiving or restoring it.

The new publication step requires local hard-link support. Existing workspaces keep their installed tools, and older unmarked partial briefs still need manual inspection. To adopt a newer package, follow the [setup guide](SETUP_GUIDE.md#troubleshooting-and-verification-limits).

## 0.1.21 — 1 November 2026

Maintenance release. Setup, daily tools, the Python 3.9+ requirement and the generated folder layout retain their 0.1.20 behavior.
