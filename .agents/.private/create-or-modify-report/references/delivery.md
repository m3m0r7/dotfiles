# Output and Verification

Read this when rendering, reviewing or updating the deliverables.

## Markdown and canonical content

Use [the Markdown starter](../assets/report.md) as a small starting point, removing sections that do not help the reader.
Its markers describe content to replace; none belong in a finished report.
Use standard Markdown headings, tables, fenced code and relative links; keep blank lines around blocks.
Cite material claims near the claim and link to the source ledger where additional context is needed.

Keep one canonical source for facts, numbers, states and diagram definitions.
When producing both formats, write Markdown first unless the existing report uses another explicit source of truth.
Prefer an available, established Markdown renderer for conversion. Do not invent a partial Markdown parser or install project dependencies solely for a one-off report without need.
If formatting directly into the HTML starter, carry over the same claims and source IDs, then compare their actual values and qualifications.
Both formats must answer the same questions; presentation can differ without changing meaning.
If Markdown uses Mermaid, render its diagram to local SVG for HTML when tooling is available. Preserve the original definition and inspect the rendered result.
If rendering is unavailable, provide a readable table or tree equivalent and tell the user the limitation separately; do not label raw Mermaid source as a verified diagram.

## HTML

Use [the HTML starter](../assets/report.html) for a standalone, readable page when the project has no report design.
Replace its markers deliberately. Escape text and attribute values, including titles and source excerpts.
Only insert agent-authored, reviewed markup into `BODY_HTML` and `NAV_HTML`; never inject raw log/page content as markup.
Use safe `https`, `http`, relative or fragment links as appropriate; reject executable URL schemes.
The template's CSP reduces accidental active content but does not make unsanitized input safe.

The default page needs no external JavaScript, fonts, analytics or CDN to read its content.
Use semantic headings, descriptive links, `lang`, UTF-8 and viewport metadata.
Use table headers/captions, visible focus, adequate contrast and textual status labels rather than color alone.
Keep paragraphs readable, long paths wrappable, and wide tables/diagrams scrollable within their own region.
Use `.table-wrap` around wide tables and `.diagram` for diagrams. Keep important conclusions expanded and visible.
Large reports should link to their volumes in navigation. Every detail volume links back to the index.
Adapt the `@page` size if a requested format needs it; do not rely on interactive content to appear in print.
Avoid required information hidden behind hover, scripts or collapsed controls.

## Verify the artifact, then its claims

Check the output against the source content, not merely the presence of headings:

1. Report claims answer the requested questions within the established scope and have supporting sources. Every unverified question and its verification procedure is prepared for separate user communication, with no pending-check list in the deliverable or attachments.
2. Summary, detail, diagrams, HTML and Markdown agree on values, units, dates, status and conditions.
3. Files exist at the requested destination, placeholders are resolved, and relative links/anchors resolve. Citation targets support the associated claim.
4. Open every HTML page in a real headless browser using an available browser workflow. Follow index/detail/source navigation and inspect rendered diagrams.
5. Check a normal desktop width for clipped text or page-level overflow. Verify keyboard navigation and relevant accessibility issues.
6. Inspect print output or print preview for clipping, hidden evidence and broken tables. Save a screenshot and, when useful, the print artifact under the report's evidence directory.
7. Check browser console/page errors and required asset failures. If the report concerns actual application state, attach separately authorized runtime and persisted-value evidence; opening the report does not verify that application.

For a purely static report there is no application DB to validate; compare rendered content with its Markdown and cited source records.
Do not run smartphone, narrow-viewport or responsive E2E checks for HTML reports unless explicitly requested. Without such a request, these checks are outside the verification scope, not unverified items or remaining tasks.
Do not start services, contact production or edit data just to satisfy an inapplicable check.
If browser or print validation cannot run, tell the user the limitation and how to perform the check separately. Do not claim visual verification from source inspection alone.

## Updates and delivery

Reuse stable filenames and claim/source IDs for the same report.
Update the existing affected paragraphs, rows, diagrams and source entries across formats and volumes; retain unrelated user edits.
An unchanged input should not create duplicate claims, repeated sections or artificial version increments.
Keep current source provenance. Do not add correction entries, update histories, `追加調査` / `新しい調査情報` sections or equivalent appendices unless explicitly requested.
Use the requested destination or the repository's artifact convention; do not publish or commit outputs without authorization.
Before sharing, remove secrets and unnecessary personal/internal identifiers from content, source locators, screenshots and HTML metadata.
The final response links to the entry document and requested alternative format.
Communicate all unverified items separately in chat with the missing evidence, concrete verification method, needed access/materials and expected resolving observation.
Keep those items and next checks out of every report volume, appendix, attached ledger and report navigation.
