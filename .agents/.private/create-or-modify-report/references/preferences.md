# Design Rationale

This is provenance for the skill's defaults, not instructions to search all personal history for every report.
Current task instructions and project conventions override historical preferences.
Personal or project identifiers and raw conversation dumps are intentionally absent.

## Current explicit preferences

The user's 2026-09-13 instructions refine the earlier defaults:

| Decision | Application |
| --- | --- |
| Name the skill `create-or-modify-report` | Creation and updates are both explicit in discovery and invocation |
| Communicate unverified items and how to check them separately | Chat only; no pending-check list or verification instructions in report volumes or attachments |
| Incorporate new findings into existing content | Update conclusions, tables, diagrams and sources; no additional-investigation section or update history without instruction |
| Investigate through viewing operations | SSH is allowed within scope; subsequent operations remain viewing-only unless otherwise authorized |
| Confirm database queries before execution | Show actual SQL, purpose and target, including read-only queries, and wait for explicit confirmation |
| Minimize prose | Prefer tables, matrices, timelines, trees and diagrams with short labels and necessary conditions |
| Omit smartphone display E2E checks for HTML reports by default | Run mobile/narrow-viewport checks only when explicitly requested; otherwise do not list them as unverified or pending |
| Apply reporting principles beyond PR/MR | `reporting-mind` also covers HTML and Markdown investigation deliverables |

These instructions supersede earlier defaults below that placed remaining checks or correction logs in delivered reports.
The common operational rule lives in `quality-mind/references/investigation-boundaries.md` so investigations without file output follow it too.

## Reviewed material

At creation on 2026-09-06, the investigation searched the locally available prompt histories: 7,792 Claude records (2025-09-30 to 2026-09-04 UTC) and 8,353 Codex records (2025-09-08 to 2026-09-06 UTC, including this request).
A focused report/document query matched 10 Claude and 22 Codex records, including irrelevant software-feature requests that were excluded from preference extraction.
The investigation searched 93 Claude memory Markdown files and read the relevant workflow/reporting feedback, plus the applicable repository instructions and existing mind skills.
It also inspected relevant Claude and Codex report-editing transcripts to corroborate the summary/diagram correction and the request to update affected reports consistently.
The local Codex memory directory had no Markdown entries and its memory output table had zero rows.
These are a bounded local search and selected readings, not a review of every conversation or inaccessible remote memory.

## Traceability

Line numbers refer to the local JSONL history files at creation and may drift if those stores are rewritten.
Dates below follow the source records' UTC dates.
The two prompt stores are `~/.claude/history.jsonl` and `~/.codex/history.jsonl`; named memory files were found under the corresponding Claude project memory directories.

| Evidence | Adopted rule | Scope |
| --- | --- | --- |
| Current `AGENTS.md`; `user-core-workflow-preferences.md` | Conclusion first, verifiable evidence, explicit limits and investigation-only scope | All reports |
| Claude history, 2026-01-19, lines 4100–4101 | Compare replacement feasibility and unresolved behavior; write the report without modifying the implementation | Technical investigations |
| Claude history, 2026-06-28, line 7182 | Verify facts and transitions against memory and version history; use useful diagrams/timelines | Historical analysis when requested |
| Codex history, 2026-03-19, line 3624 | Explain why a technology is needed, how it works and what implementation requires | Explanatory technical material |
| Codex history, 2026-08-06, line 7812 | Map As-Is data flow and differences in a matrix | Data/architecture investigations |
| Codex history, 2026-09-01, lines 8287–8290 | Check existing design, question assumptions, write concise HTML and md, and distinguish mocks from implementation | Paired reports and technical claims |
| Codex history, 2026-09-03, line 8296 | Read supplied artifacts, inspect existing implementation/DB, compare As-Is/To-Be and layer-specific gaps | Substantial implementation proposals |
| Claude history, 2026-09-03, lines 7760 and 7763–7764; `report-deliverable-style.md` | Recheck sources and surrounding context; separate a brief current summary, detailed evidence and ER diagrams | Large technical reports, not every document |
| Codex history, 2026-09-05, line 8327 | An index links separate repository reports; respect stack and local-only constraints | Multi-repository investigations with those constraints |
| `feedback-no-raw-tool-output.md` | Synthesize findings instead of pasting tool output | Reader-facing prose |

The standalone HTML layout, nearby claim/source IDs, default `tmp/reports/<topic>/` directory and paired-format fallback are implementation choices supporting those requests, not claimed verbatim user mandates.
The skill does not generalize a specific project's database, legal domain, table taxonomy or infrastructure choice into universal requirements.
Detailed references keep the routinely loaded entrypoint short.
