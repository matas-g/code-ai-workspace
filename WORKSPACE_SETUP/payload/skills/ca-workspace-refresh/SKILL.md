---
name: ca-workspace-refresh
description: Preview and apply Code-AI repository registrations and saved VS Code folder-list updates on request.
disable-model-invocation: true
---

# Refresh the VS Code repository list

Use the installed [workspace tool](../../../tools/workspace_manager.py), resolving its absolute path
from this skill rather than the terminal working directory. Run it with an approved Python 3.12+
executable and `-I -S -B`, quoting the script path. Do not edit configuration or workspace JSON yourself.

For initial VS Code setup, recommend manually running the development root's refresh_vscode_workspace
launcher before opening the saved workspace. For later chat-driven refreshes, follow this procedure:

1. Run `workspace_manager.py refresh` for a read-only preview. Name the `development_root` and
   `workspace_path` from the result. Use `registration_addition_paths`, `missing_entry_paths` and
   `registration_removal_paths` for the exact paths under that development root. Use `workspace_changes`
   for the saved folder list. Read paths from the preview, including in renamed or moved workspaces.
   Report warnings. Manual roots outside the inventory are removed from the view; settings and repository
   contents are preserved. If there are no writes to approve, report the no-op and stop.
2. Retain missing registrations by default. Include `--remove-missing` in preview and apply only when
   the user explicitly requests cleanup of all listed entries. Name each exact configuration entry
   to be removed from `registration_removal_paths`. Cleanup leaves folders and files in place.
   Obtain approval for the displayed complete plan and keep its `plan_id` and options.
3. Immediately before applying, repeat the same read-only preview. If its `plan_id` differs, show the
   fresh plan and obtain new approval. Before the final tool action, tell the user that changes to the
   open workspace, especially its first folder, may restart extensions and interrupt Copilot. Quote
   the full `recovery_launcher` path from the approved preview and tell the user to open it to inspect
   and finish any remaining changes. Run `workspace_manager.py refresh --apply --expected-plan PLAN_ID`
   with the approved plan ID and options as the final tool action.
   If chat continues, report the actual command result; do not require a follow-up tool call.

Use these noninteractive commands rather than answering terminal prompts or driving the launcher.
If the preview lacks `plan_id` or apply refuses it, report that a new preview or the manual launcher
is needed. On error or partial completion, report the phases the tool says were saved. Do not use
unbound `--apply`, retry writes automatically, emulate a repair, reopen VS Code,
clone/move repositories or change global settings. The [daily guide](../../../DAILY_WORK.md#update-the-vs-code-repository-list)
documents the manual fallback. Actual skill discovery and interruption behavior require IDE testing.
