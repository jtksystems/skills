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

2. **Target Workspace Structure in Macro:**
   - Locate or create a dedicated top-level folder or document collection named **`Business Canon`** (or match the user's existing business folder if one already exists — inspect first with Macro MCP read/search before creating duplicates).
   - Mirror each present canonical file as its own Macro document with a clear, stable title matching its filename stem:
     - `BUSINESS — Executive Business Canon` (from `BUSINESS.md`)
     - `ICP — Ideal Customer Profile & Voice of Customer` (from `ICP.md`)
     - `STRATEGY — Offer, Unit Economics, Big Idea & Proof` (from `STRATEGY.md`)
     - `FUNNEL — Initial & Target Funnel Architecture` (from `FUNNEL.md`, once `/funnel` has run)
     - `RULES — Hard Operating Guardrails` (from `RULES.md`)

3. **Idempotent Update Rule:**
   - Search Macro for each existing canonical document by title first.
   - If the document exists, **update it in place** so existing links and mentions in Macro tasks stay valid.
   - If it does not exist, create it and record its Macro document ID in `.direction/macro-sync.json` inside the business repo so subsequent runs update directly by ID.

4. **Skill Registration in Macro (Porting Step):**
   - When porting `/direction` and `/funnel` themselves into Macro via Macro MCP, inspect Macro's workspace skills/routines/documents API via `DescribeCodeTools` / `ReadCodeDocs` first, then publish the skill definitions using Macro's native workspace mechanism without modifying `macro-fork` source files.

5. **Verification:**
   - Read back the updated document titles and IDs from Macro MCP and confirm every updated local file matches its Macro mirror (`last_updated` timestamp and document count match).
