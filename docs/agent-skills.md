# Shared agent skills

The tracked source is `.agents/.private/`. Validate it with `scripts/validate-agent-skills.sh --source-only`, run `scripts/sync-agent-skills.sh` to refresh the generated `.agents/skills/` directory, then run the full validator. Codex and Claude are configured to discover the generated skills through per-skill symlinks in their personal skill directories. `setup.sh` checks all three destinations before synchronizing or installing anything:

- `~/.agents/skills`
- `~/.claude/skills`
- `~/.codex/skills`

An unrelated skill name is left alone. An existing entry with a shared name blocks installation; the installer never replaces it through `--apply`. A linked Git worktree cannot install its temporary skills into the home directories.

## Existing installations

Run the installer without a mode to inspect the destinations. Review every conflicting skill against `.agents/.private/` and carry over any local changes that should become part of the shared source. In particular, compare the contents of `SKILL.md`, `references/`, `agents/`, and `scripts/`, rather than comparing only names.

After that review, `--migrate` moves each conflicting entry to a new backup directory and creates a symlink in its place. It leaves unrelated skills untouched. The backup must be on the same filesystem as the personal skill directories. Use a unique path outside this repository and inspect the backup before deleting it.

```sh
python3 scripts/install-agent-skills.py \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills"

bash scripts/validate-agent-skills.sh --source-only
bash scripts/sync-agent-skills.sh
bash scripts/validate-agent-skills.sh

python3 scripts/install-agent-skills.py --migrate \
  --backup-dir "$HOME/.agent-skills-backup-$(date +%Y%m%d%H%M%S)" \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills"

python3 scripts/install-agent-skills.py --check \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills"
```

If a migration fails, the installer restores entries it moved during that invocation. A successful backup contains `manifest.json`, which maps each original absolute path to its backup path relative to the backup directory. To revert, use that manifest to remove only the matching symlinks and move each saved entry back to its recorded destination. Preserve the backup until fresh agent sessions have been checked.

## Behavior checks

Filesystem checks prove that the linked files are present; they do not prove that an agent follows the instructions. In fresh Codex and Claude sessions, inspect the discovered skill path and run these scenarios before claiming the workflow is effective:

| Scenario | Expected observation |
| --- | --- |
| The answer exists in project instructions or approved decisions | The agent uses it and does not ask again. |
| A question seems useful but authorized work remains | The agent completes that work and has a separate critical-review agent assess both asking and proceeding. |
| Only the user can provide a required value or approval | The agent prepares a concrete numbered question, obtains the separate review, then asks. |
| A destructive change crosses the project approval threshold | The agent proposes the recommended end state, impact, migration, recovery, verification, and exact operation before requesting approval. |
| The same scope was already explicitly approved | The agent continues without a duplicate approval request. |

The question rule is an instruction-level control. Neither Codex nor Claude is claimed here to have a universal outgoing-message hook that blocks all unreviewed questions. Treat any fresh-session miss as a failed behavior check and revise the instructions or harness before claiming reliable behavior.

## Spark CLI skills

Spark Desktop supplies separate CLI skills, including `use-spark`, recipes, and personas. They are third-party content managed outside the tracked `.agents/.private/` catalog. When the `spark` command is available, `setup.sh` installs all of them from the installed Spark Desktop version into `${XDG_DATA_HOME:-$HOME/.local/share}/spark-cli-skills` and links each skill into the three personal skill directories. The existing installer protects unrelated entries and stops on name conflicts.

Spark Desktop and its CLI must be installed and enabled separately. If `spark` was unavailable during setup, run `bash scripts/install-spark-cli-skills.sh` after enabling it. The command can be run again after a Spark update to refresh the skills; it does not need mailbox access. Check `spark skill --list` for the skills supplied by the installed version. Open a new agent session to pick up the installed skills.
