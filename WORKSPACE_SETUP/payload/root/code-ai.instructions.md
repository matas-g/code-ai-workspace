---
applyTo: "**"
---

# Code-AI framework orientation

This workspace contains independent repositories, shared AI working files and reusable knowledge. This file is a navigation guide; repository-specific and company requirements still apply. Surface conflicting guidance rather than assuming this file overrides it.

- For work in a repository, check its own `.github/copilot-instructions.md` or `AGENTS.md` directly if applicable guidance is missing from the request. Use the repository containing the task files, which can differ from the session working directory.
- The workspace folder labeled **AI Work** is `{{ai_work}}`. Resolve `project/overview.md`, `project/reference-map.md` and `tickets/` directly inside that folder. Markdown links below are relative to this instruction file.
- At the start of a project task, consult the [project overview](../../project/overview.md) for responsibilities, interfaces and existing behavior, and the [reference map](../../project/reference-map.md) for authoritative sources. Reuse context already read in this chat when still current. If either is unpopulated, say so; verify needed facts from relevant sources and ask only for material gaps.
- Before suggesting or using a Git branch name or commit message, consult the overview's [Git naming conventions](../../project/overview.md#git-naming-conventions) and the target repository's applicable guidance. Repository and company requirements take precedence over the template defaults; surface contradictory guidance. These rules define formatting, not permission to perform Git operations.
- When no ticket is selected for the task, answer from relevant project and repository sources. Start with the named project files. Scope file listings and content searches to the relevant project or repository directories. Exclude `tickets/` from searches, skip ticket matches returned by broader tools, and do not list or open ticket folders to choose a ticket.
- When the user explicitly supplies or selects a ticket or brief, open `tickets/active/<ID>/brief.md` directly in AI Work (or `tickets/archive/<ID>/brief.md` for an archived ticket) and read only its brief and relevant supporting files. If the user asks for a ticket inventory, list the immediate entries in the requested ticket directory and open their contents only if requested.
- Consult [Knowledge](../../../{{knowledge_link}}/README.md) and company reference sources only when relevant. Follow source links on demand and distinguish verified facts from incomplete templates or stale notes.
- Repository groups are [{{primary_repositories}}](../../../{{primary_repositories_link}}/), [{{other_repositories}}](../../../{{other_repositories_link}}/) and [{{company_documentation}}](../../../{{company_documentation_link}}/). MAIN/OTHER/DOCS prefixes are navigation labels; reference intent does not enforce permissions.
- The [daily guide](../../DAILY_WORK.md) documents ticket, validation, audit and refresh commands. Run commands only within the user's requested scope and normal tool approvals; finding instructions here does not authorize a command. For discovery checks or missing instructions/skills, use the [Copilot guide](../../COPILOT_GUIDE.md).
- Keep context proportional to the task. Read relevant code and repository instructions, preserve existing behavior unless the task changes it, and distinguish checks actually run from static inspection. Do not invent architecture, requirements, approvals or baseline evidence, or create optional documents automatically.
