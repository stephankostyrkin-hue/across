# Connect Across

[Русский](../START-HERE.ru.md) · [English](../START-HERE.en.md)

## Agent setup procedure

1. Identify the actual client, selected project and file access. Use package/ in the repository as the source. Verify the complete file set and SHA-256 against MANIFEST.json. Reject absolute or escaping member names, duplicates, symlinks, special files and unsafe target paths. Preserve host safeguards and investigate scanner findings without bypassing a denial.
2. Use the supported project-local skill mechanism. Typical destinations are .agents/skills/skvoz-action/ for Codex and .claude/skills/skvoz-action/ for Claude Code. Verify actual client rules and the effective project entry. An explicit setup request permits the missing local skill folder and required parents inside the selected project. Copy only the complete [skvoz-action](skvoz-action/SKILL.md) folder and its resources. Other clients use a documented supported path or explicit reading from source.
3. Reuse an identical installation after comparing bytes. Preserve a different edition and propose an update with a backup outside discovery. Resolve conflicts before replacement. Recheck real paths, scope and concurrent changes before writes. Keep global settings, external services and personal memory outside this setup. Save only the requested project-scoped language preference in the effective entry or existing project settings while preserving all other rules.
4. Compare installed file set and hashes to the source. Read the actual installed SKILL.md and relevant files for a first task. If the current client caches skill discovery, explain that a fresh project chat may be needed. Direct reading in this session and native discovery in a fresh session are distinct checks.
5. Apply the [first-contact guidance](skvoz-action/references/start-here.md). Read an existing saved project language first. Otherwise choose from the first user message, honour an explicit language request, and briefly confirm the new choice in that language. Continue with the user's task. If writing is blocked, help from readable source files and accurately state the installation status and persistence limit. Use normal host permission dialogs where required.

## Update and disable

Compare changes and preserve earlier bytes outside discovery before an authorised update. To disable, move the skill out of the selected project discovery folder with permission and start a fresh chat. Personal records and external connections follow their own scopes. See [terms](LICENSE-STATUS.md).
