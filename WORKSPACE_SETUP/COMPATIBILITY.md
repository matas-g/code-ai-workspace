# Compatibility and known limitations

These limits apply to the version shown by the setup launcher. For changes between versions, see the [release notes](RELEASE_NOTES.md).

## Compatibility

- **Operating systems.** The ZIP includes macOS and Windows launchers. Default setup and refresh were exercised from Finder on macOS. Terminal's profile controls whether the window stays visible after the launcher exits. Native Windows 11 compatibility and additional macOS launcher and recovery cases still need verification.
- **Python and filesystem.** Setup and daily tools require a manually installed, approved Python 3.12 or later. This pilot was tested with Python 3.15.0. Ticket creation requires a local filesystem that supports hard links.
- **VS Code and Copilot.** Use the **Copilot** session target for new workspaces. The macOS pilot exercised VS Code 1.148.0 with Copilot Chat 0.76.0, Interactive mode and Manual permissions. Earlier observations used Local. Check discovery in your own VS Code and Copilot versions, account and policy settings. Structural validation alone cannot establish that Copilot loaded an instruction or skill.
- **Other editors.** Shared files and Python tools work independently of VS Code. Project import and Copilot integration need separate testing in each editor.

Existing workspaces retain their installed tools, orientation path and original Python requirements. To adopt this release, arrange an approved interpreter, initialize a fresh folder and transfer approved content manually.

## Known issues and workarounds

- **Copilot ticket context.** One of three fresh project-only chats in the relocated macOS workspace returned lines from two unselected active briefs through a content search. The first request included the shared orientation. The earlier Local retest opened two unselected briefs directly. Keep only in-progress tickets in `tickets/active/` and move finished ones to `tickets/archive/`. When several tickets are active, name the intended ticket ID or attach its brief at the start of each new chat. Check search results as well as file opens when ticket scope matters. The archive exclusion applies to the VS Code Search view. Copilot can use other search tools.
- **Refresh through chat.** The current skill uses the plan ID and generated paths from preview. Verify the chat summary and reapproval behavior in your IDE. Tools installed from 0.1.23 or earlier can apply changes outside the chat preview. Use the generated root refresh launcher for those workspaces. If a change to the first workspace folder interrupts chat, reopen the launcher to inspect the result and finish the refresh.
- **Interrupted ticket creation.** Versions 0.1.22 and later detect newly interrupted creates. In 0.1.21 and earlier, an interruption could leave an unmarked partial brief that a repeat create accepts as existing. Inspect older partial briefs manually. For a marked ticket, follow **Ticket creation recovery** in the generated AI Work folder's `DAILY_WORK.md`.
- **Ticket transfers.** The current tools preserve ordinary POSIX permission bits when archiving and restoring. Ownership, ACLs, extended attributes and special mode bits are outside that guarantee. Native Windows ACL and inheritance behavior remains unverified. Workspaces installed from 0.1.23 or earlier can broaden restrictive permissions during transfer. Check required permissions after transfers with those tools. If a transfer fails, inspect both ticket locations before continuing.
- **Reading terminal commands.** The current daily guide uses a standard Markdown reference. If a guide from 0.1.23 or earlier displays literal HTML, use Markdown Preview. For crowded command output, widen the terminal.
- **Package edits and audits.** Edit settings before launching setup. Interactive creation uses the verified preview, and a changed manifest requires a fresh run. You can remove the bundled `examples/example-guide/` folder from the knowledge base. Offline validation checks a subset of Markdown syntax. Review findings before making corrections.
- **Source downloads.** The current Git checkout policy preserves the original package bytes. If integrity verification fails, download a fresh installation ZIP or source copy.

For prerequisites, installation and troubleshooting, see the [setup guide](SETUP_GUIDE.md).
