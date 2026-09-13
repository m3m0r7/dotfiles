# Report Structure

Read this before outlining a report. Select sections that answer the request; do not fill a universal template mechanically.

## Reader and opening

Lead with one to three sentences stating the conclusion, impact and remaining decision.
Then give the target, scope and verification date compactly.
Write the summary so a decision maker can understand it without the conversation.
Use concrete nouns, short labels and concise cells. Keep conditions needed to interpret the evidence when shortening.
Assume the reader wants to read very little prose: lead with a compact visual overview, then use only the explanation needed to interpret it.
Explain unfamiliar technology through why it is needed, how it works and what implementation requires, preferably with a diagram and short annotations.

## Visual selection

| Information | Preferred form |
| --- | --- |
| Comparison, status, responsibility | Table or matrix |
| Events and transitions | Timeline or sequence diagram |
| Ownership and hierarchy | Tree |
| Process and dependencies | Flowchart or Mermaid graph |
| Entities and relationships | ER diagram |

Use the form that directly answers the question; a short factual answer can remain a sentence or a small table.
Keep the main finding visible without opening detail pages. Label dates, direction, units and the meaning of arrows.
Do not repeat the whole diagram in prose or compress so far that conditions and relationships become ambiguous.
Link deeper evidence beside the relevant row or node. Provide an accessible short description of diagrams.

## Choose the deliverable

| Need | Shape |
| --- | --- |
| One bounded question | One report with nearby evidence and explicit limits |
| Fact checking | Claim, supported verdict, evidence and scope |
| Investigation record | Question, scope/method, findings and evidence |
| Technical change proposal | Current state, target state, implementation gaps, options and decisions |
| Several repositories | `index` summary plus a detail page for each repository |
| Large technical investigation | `index` summary, `details`, and a separate `diagrams` volume if useful |
| Incident or bug | Symptom/impact, root cause, introduction point, detection gap, before/after and prevention |

Use only requested formats. When none is specified, produce Markdown and HTML from the same canonical content.
Existing report filenames and explicit output locations take precedence over the examples above.
Do not split a small report just to produce more files. Split when evidence, diagrams or domain details obscure the decision.

## Summary versus detail

The summary shows the current conclusion and the delta from the current system.
For implementation proposals, show what must be added, removed, retained or deferred, and why.
Do not confuse that delta with changes between report versions.
Keep obsolete conclusions, revision tables and investigation chronology out of a current-state summary unless explicitly requested.
The detail keeps sources, constraints, reasoning, alternative options and verification records accessible through links.
A concise summary must not delete the only evidence or hide a material blocker.
Do not put pending investigation items or their verification procedures into any report volume, appendix or attached ledger; communicate them separately to the user.

For multi-issue progress, use a compact `課題 × 状態 × 確認方法` matrix.
Prefer one-word cells; place conditions, evidence links and explanations immediately below the table.
Use labels such as `確認済み`, `推論`, `未対応`, `対象外` for supported findings, defining any ambiguity outside the table. `未対応` requires evidence that work is absent; it is not a substitute for unverified status.
Keep items needing human decisions in a separate numbered list with options that can be answered by number.
Do not turn every unresolved research question into an approval request.

## Technical investigations

Use current implementation as the baseline, while preserving the requested target and constraints.
Distinguish mock-only, code-present, deployed and runtime-verified behavior.
When a change spans layers, cover the relevant frontend, backend, database and infrastructure responsibilities.
Show what exists, what is missing and what changes; do not prescribe a stack replacement when the request preserves the stack.
For architecture or migration comparisons, include feasible options, the recommended option, tradeoffs, dependencies and decision conditions.
For operational descriptions, label code-derived deployment flows with their evidence scope. Communicate inaccessible runtime facts and their verification methods separately to the user.

For a database investigation, compare relevant entities, keys, relationships, constraints and indexes.
Generate As-Is and To-Be diagrams from the same definitions used in the detail; do not hand-copy independently maintained versions.
Only include data migration, staged rollout or rollback requirements when the proposal actually changes stored data or deployment behavior.
Do not implement the proposal as a side effect of writing it.

## Fact checks and incidents

State the precise proposition being checked; avoid a verdict on a vaguer or stronger claim.
For incomplete evidence, state only the supported conclusion and its scope instead of forcing a binary verdict; send the unverified item and its verification method separately.
For incidents, identify the root cause, introduction point and why prior checks missed it when evidence allows.
Do not manufacture an introduction date or a before/after history for an unreproduced symptom. Communicate these gaps and concrete verification steps separately.
An investigation can finish with unresolved facts if the report stays within the established scope and the user receives every remaining verification item separately.

## Update existing content

Find the existing section, row, node and source entry for each new finding and update those locations.
Refresh all affected summaries, details, diagrams and formats together so only the current conclusion is presented.
Do not add sections such as `追加調査`, `新しい調査情報`, `Additional investigation`, or `New findings`, or any equivalent update log, unless explicitly requested.
Preserve unrelated user content and existing report organization. Repeating an update with unchanged evidence must not duplicate content or increase a version number.
