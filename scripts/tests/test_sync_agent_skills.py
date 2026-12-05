import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "sync-agent-skills.sh"


class SyncAgentSkillsTests(unittest.TestCase):
    def test_stale_generated_content_blocks_deletion(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = root / "scripts" / SCRIPT.name
            script.parent.mkdir()
            shutil.copy2(SCRIPT, script)
            source = root / ".agents" / ".private" / "quality-mind"
            source.mkdir(parents=True)
            (source / "SKILL.md").write_text("shared")
            target = root / ".agents" / "skills" / "quality-mind"
            target.mkdir(parents=True)
            (target / "SKILL.md").write_text("old")
            extra = target / "local-note.txt"
            extra.write_text("keep")

            result = subprocess.run(["bash", str(script)], capture_output=True, text=True, check=False)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("削除前に確認", result.stderr)
            self.assertEqual(extra.read_text(), "keep")
            self.assertEqual((target / "SKILL.md").read_text(), "old")


if __name__ == "__main__":
    unittest.main()
