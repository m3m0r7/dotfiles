import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "validate-agent-skills.sh"


class ValidateAgentSkillsTests(unittest.TestCase):
    def test_source_only_checks_before_generated_target_exists(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = root / "scripts" / SCRIPT.name
            script.parent.mkdir()
            shutil.copy2(SCRIPT, script)
            skill = root / ".agents" / ".private" / "quality-mind"
            (skill / "agents").mkdir(parents=True)
            skill_file = skill / "SKILL.md"
            skill_file.write_text(
                "---\nname: quality-mind\n"
                "description: Check intent, failure modes, and verification for every task.\n"
                "---\n\n# Quality Mind\n"
            )
            (skill / "agents" / "openai.yaml").write_text(
                'interface:\n  short_description: "Check intent and task failure modes"\n'
                '  default_prompt: "$quality-mind を使う"\n'
            )
            command = ["bash", str(script), "--source-only"]

            valid = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(valid.returncode, 0, valid.stderr)
            self.assertFalse((root / ".agents" / "skills").exists())

            generated = root / ".agents" / "skills"
            shutil.copytree(skill, generated / "quality-mind")
            (generated / ".gitkeep").touch()
            (generated / ".DS_Store").touch()
            full = subprocess.run(["bash", str(script)], capture_output=True, text=True, check=False)
            self.assertEqual(full.returncode, 0, full.stderr)

            (generated / "unmanaged.txt").write_text("keep")
            unmanaged = subprocess.run(["bash", str(script)], capture_output=True, text=True, check=False)
            self.assertNotEqual(unmanaged.returncode, 0)
            (generated / "unmanaged.txt").unlink()

            skill_file.write_text("---\nname: wrong\ndescription: invalid\n---\n")
            invalid = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertNotEqual(invalid.returncode, 0)


if __name__ == "__main__":
    unittest.main()
