# Macro MCP Canonical Context Sync

## Purpose
Mirror the 5 canonical business documents (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `FUNNEL.md`, `RULES.md`) into the user's **Macro** workspace via the **Macro MCP server** so Macro's agent is always cognizant of the live business without needing to search git repositories.

## Hard Boundary
- **Always** write canonical business files to Macro via **Macro MCP** (creating or updating Macro documents inside the workspace).
- **Never** commit canonical business files into a `macro-fork` source-code repository.

## Sync Procedure

1. **Detect Macro MCP availability:**
   - Check whether Macro MCP tools (such as `ExecuteCode` / `DescribeCodeTools` / `ReadCodeDocs` in code-mode Macro MCP, or document read/write tools) are present in the active session.
   - If Macro MCP tools are **not** loaded in this session, skip live writes and print an explicit **Pending Macro Sync** notice listing the exact local file paths to publish once a Macro-MCP-enabled session is active.

2. **Target Workspace Structure in Macro (Drive Folder vs. Tasks Project):**
   - **CRITICAL SDK Distinction:** In Macro's SDK, `macro.projects` (`/app/project/<id>`) are **Drive Folders** for documents, spreadsheets, and canvases — NOT Tasks Projects. Real **Tasks Projects** are `macro.initiatives` (`/app/initiative/<id>`).
   - **Canonical Docs Folder:** Locate or create a dedicated top-level Drive folder (`macro.projects`) named **`Business Canon`** (inspect first via Macro MCP before creating duplicates).
   - **Sprint / Execution Tasks Project:** Create sprint/execution projects with `macro.initiatives.create(...)` and assign tasks via `macro.tasks.create({ ..., initiative })` or the task `Project` system property (`entity_type: "INITIATIVE"`). Never file sprint tasks into a Drive folder instead of a Tasks Project.
   - Mirror each present canonical file as its own Macro document inside `Business Canon` with a clear, stable title matching its filename stem:
     - `BUSINESS — Executive Business Canon` (from `BUSINESS.md`)
     - `ICP — Ideal Customer Profile & Voice of Customer` (from `ICP.md`)
     - `STRATEGY — Offer, Unit Economics, Big Idea & Proof` (from `STRATEGY.md`)
     - `FUNNEL — Initial & Target Funnel Architecture` (from `FUNNEL.md`, once `/funnel` has run)
     - `FUNNEL ASSETS — Copy, Email Flows & QA Playbook` (from `FUNNEL_ASSETS.md`, if split)
     - `SALES SCRIPT — Strategy Session Script` (from `SALES_SCRIPT.md`, if split)
     - `SALES SCRIPT — Memorization Copy` (from `SALES_SCRIPT_MEMORIZATION.md`, if split)
     - `RULES — Hard Operating Guardrails` (from `RULES.md`)

3. **Idempotent Read-Before-Write Update Rule (Mandatory):**
   - Search Macro for each existing canonical document by ID (from `.direction/macro-sync.json`) or title first.
   - **ALWAYS read the live Macro document before writing** and diff it against local Git so any manual edits the user made directly in the Macro UI are preserved and merged. Never perform a blind full-file overwrite.
   - If the document exists, **update it in place** so existing links and mentions in Macro tasks stay valid.
   - If it does not exist, create it and record its Macro document ID (and any Tasks Project / Initiative IDs) in `.direction/macro-sync.json` inside the business repo so subsequent runs update directly by ID.

4. **Skill Registration in Macro (Porting Step):**
   - When porting `/direction` and `/funnel` themselves into Macro via Macro MCP, inspect Macro's workspace skills/routines/documents API via `DescribeCodeTools` / `ReadCodeDocs` first, then publish the skill definitions using Macro's native workspace mechanism without modifying `macro-fork` source files.

5. **Verification:**
   - Read back the updated document titles and IDs from Macro MCP and confirm every updated local file matches its Macro mirror (`last_updated` timestamp and document count match).
