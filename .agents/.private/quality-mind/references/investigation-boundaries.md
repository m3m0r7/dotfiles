# Investigation Operations

Apply these boundaries to investigation, diagnosis and fact checking, with or without a report file.
They do not turn an explicitly authorized implementation or test task into an investigation-only task.

## Read-only by default

Without explicit user instructions permitting another operation, use only commands and tools that inspect the investigation target.
SSH connection is allowed within the requested scope and access constraints; it does not authorize changes after connecting.
Use `cd`, `pwd`, `ls`, `cat`, `head`, `tail`, `less`, `rg`, `grep`, `find`, or equivalent viewing operations.
Read-only version history and logs, such as `git show`, `git log`, `git diff`, and log-viewing tools, are equivalent inspections.
Inspect each command's arguments and every pipeline stage: `find -delete`, mutating `find -exec`, `sed -i`, target-file redirection, and commands that invoke arbitrary scripts are not viewing operations.
Do not run target application code, tests, migrations, package installation, builds, service restarts, file copies to the target, uploads, or configuration edits merely to investigate.
HTTP, browser and connector operations must also only inspect; a read-looking method or tool name does not establish the absence of mutations.

Creating or updating the requested report and local evidence is separate from modifying the investigation target.
Local rendering and screenshots of the report are permitted within the deliverable scope; they do not authorize running or changing the target application.
Honor narrower constraints, including no-network or local-only instructions.

## Database queries

Before sending a query to any investigation database, including a local copy or a read-only connection:

1. Prepare the exact SQL statements and bound values, the target environment/database label, the purpose, and the intended result scope. Use safe labels and omit credentials or secret values.
2. Show the SQL in a fenced `sql` block and ask for explicit confirmation before execution. Include all statements to be sent, including metadata queries, `SELECT`, `SHOW`, and `EXPLAIN`; a connection mode or read-only account does not waive this requirement.
3. Explain that this confirmation is required by this skill's investigation boundary, quote the relevant rule and link to the applicable `SKILL.md`. Offer numbered choices to execute the shown SQL or continue with existing files and logs.
4. Wait for the user's answer while continuing independent permitted inspections. Silence or a general instruction to investigate is not confirmation of the SQL.
5. Execute only the confirmed statements, values and target. Existing explicit authorization for the same SQL and scope remains valid; do not ask again. A changed statement, parameter or target needs confirmation of the change.

SQL confirmation alone does not authorize a write. Statements with writes, locks, side-effecting functions, or execution such as `EXPLAIN ANALYZE` need explicit permission for those effects.
Do not bypass confirmation using an ORM, application shell, database connector, stored routine, or schema introspection that sends hidden queries.
If the tool cannot expose or limit its queries to the confirmed SQL, use another controllable method or leave that check unverified.
For a non-SQL database, present the exact native query and target for the same confirmation; do not invent SQL that will not run.

## When a check cannot proceed

Stop only the disallowed or unconfirmed operation and continue other useful read-only investigation.
Tell the user what remains unverified, why, the concrete command/query or source that would establish it, the necessary access or materials, and the result that would resolve the question.
For a report deliverable, communicate this separately in chat, not in the report, appendix or attached source ledger.
Keep report claims bounded to the evidence actually obtained; do not hide uncertainty by asserting an unverified fact.
