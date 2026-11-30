# Compatibility and known limitations

These limits apply to the version shown by the setup launcher. For changes between versions, see the [release notes](RELEASE_NOTES.md).

## Compatibility

- **Operating systems.** The ZIP includes macOS and Windows launchers. Testing has focused on macOS. Native Windows 11 compatibility and some macOS launcher and terminal behavior still need verification.
- **Python and filesystem.** Setup and daily tools require a manually installed, approved Python 3.12 or later. This pilot was tested with Python 3.15.0. Ticket creation requires a local filesystem that supports hard links.
- **VS Code and Copilot.** Recorded macOS checks cover Copilot Local context loading, skill use, custom folder names, relocation and daily workflows. Check discovery in your own VS Code and Copilot versions, account and policy settings. Structural validation alone cannot establish that Copilot loaded an instruction or skill.
- **Other editors.** Shared files and Python tools work independently of VS Code. Project import and Copilot integration need separate testing in each editor.

Existing workspaces retain their installed tools and original Python requirements. To adopt this release, arrange an approved interpreter, initialize a fresh folder and transfer approved content manually.

## Known issues and workarounds

- **Copilot ticket context.** The orientation directs Copilot to exclude tickets from project-only questions. In a macOS Copilot Local retest, one chat still opened unselected briefs. For project-only questions, check the chat's file activity for ticket searches and reads. For ticket tasks, select or attach the intended brief and check its contents before coding. The current multiline capture passed the macOS Copilot Local retest. Repeating ticket creation preserves the existing brief. Ask for a separate edit to correct captured requirements.
- **Refresh through chat.** The current skill uses the plan ID and generated paths from preview. Verify the chat summary and reapproval behavior in your IDE. Tools installed from 0.1.23 or earlier can apply changes outside the chat preview. Use the generated root refresh launcher for those workspaces. If a change to the first workspace folder interrupts chat, reopen the launcher to inspect the result and finish the refresh.
- **Interrupted ticket creation.** Versions 0.1.22 and later detect newly interrupted creates. In 0.1.21 and earlier, an interruption could leave an unmarked partial brief that a repeat create accepts as existing. Inspect older partial briefs manually. For a marked ticket, follow **Ticket creation recovery** in the generated AI Work folder's `DAILY_WORK.md`.
- **Ticket transfers.** The current tools preserve ordinary POSIX permission bits when archiving and restoring. Ownership, ACLs, extended attributes and special mode bits are outside that guarantee. Native Windows ACL and inheritance behavior remains unverified. Workspaces installed from 0.1.23 or earlier can broaden restrictive permissions during transfer. Check required permissions after transfers with those tools. If a transfer fails, inspect both ticket locations before continuing.
- **Reading terminal commands.** The current daily guide uses a standard Markdown reference. If a guide from 0.1.23 or earlier displays literal HTML, use Markdown Preview. For crowded command output, widen the terminal.
- **Package edits and audits.** Edit settings before launching setup. Interactive creation uses the verified preview, and a changed manifest requires a fresh run. You can remove the bundled `examples/example-guide/` folder from the knowledge base. Offline validation checks a subset of Markdown syntax. Review findings before making corrections.
- **Source downloads.** The current Git checkout policy preserves the original package bytes. If integrity verification fails, download a fresh installation ZIP or source copy.

For prerequisites, installation and troubleshooting, see the [setup guide](SETUP_GUIDE.md).
