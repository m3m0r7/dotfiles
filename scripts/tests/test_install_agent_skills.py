import subprocess
import sys
import tempfile
import unittest
import importlib.util
import json
import stat
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "install-agent-skills.py"


class InstallAgentSkillsTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        self.source.mkdir()
        for name in ("quality-mind", "product-mind"):
            skill = self.source / name
            skill.mkdir()
            (skill / "SKILL.md").write_text(f"---\nname: {name}\n---\n")
        self.target = self.root / "home" / "skills"

    def run_installer(self, *options):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--source", str(self.source), "--target", str(self.target), *options],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_dry_run_and_idempotent_install_preserve_local_skill(self):
        local = self.target / "local-only"
        local.mkdir(parents=True)
        (local / "notes.txt").write_text("keep")

        self.assertEqual(self.run_installer().returncode, 0)
        self.assertFalse((self.target / "quality-mind").exists())
        self.assertEqual(self.run_installer("--check").returncode, 1)

        self.assertEqual(self.run_installer("--apply").returncode, 0)
        installed = self.target / "quality-mind"
        self.assertTrue(installed.is_symlink())
        self.assertEqual(installed.resolve(), (self.source / "quality-mind").resolve())
        inode = installed.lstat().st_ino

        self.assertEqual(self.run_installer("--apply").returncode, 0)
        self.assertEqual(self.run_installer("--check").returncode, 0)
        self.assertEqual(installed.lstat().st_ino, inode)
        self.assertEqual((local / "notes.txt").read_text(), "keep")

    def test_conflict_stops_before_creating_other_links(self):
        existing = self.target / "product-mind"
        existing.mkdir(parents=True)
        (existing / "local.txt").write_text("keep")

        result = self.run_installer("--apply")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("同名", result.stderr)
        self.assertFalse((self.target / "quality-mind").exists())
        self.assertEqual((existing / "local.txt").read_text(), "keep")

    def test_conflict_in_second_target_stops_all_targets(self):
        second = self.root / "second" / "skills"
        existing = second / "quality-mind"
        existing.mkdir(parents=True)
        (existing / "SKILL.md").write_text("local")

        result = self.run_installer("--target", str(second), "--apply")

        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.target.exists())
        self.assertEqual((existing / "SKILL.md").read_text(), "local")

    def test_catalog_preflight_detects_conflict_before_generated_source_is_updated(self):
        generated = self.root / "generated"
        generated.mkdir()
        (generated / "quality-mind").mkdir()
        old = self.target / "product-mind"
        old.mkdir(parents=True)
        (old / "SKILL.md").write_text("local")

        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--source", str(generated), "--catalog", str(self.source),
             "--target", str(self.target)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(old), result.stderr)
        self.assertFalse((generated / "product-mind").exists())

    def test_explicit_migration_preserves_old_copies_and_local_only_skill(self):
        old = self.target / "quality-mind"
        old.mkdir(parents=True)
        (old / "SKILL.md").write_text("local change")
        local = self.target / "local-only"
        local.mkdir()
        (local / "SKILL.md").write_text("keep")
        second = self.root / "second" / "skills"
        second_old = second / "quality-mind"
        second_old.mkdir(parents=True)
        (second_old / "SKILL.md").write_text("second local change")
        backup = self.root / "skill-backup"

        self.assertEqual(self.run_installer("--target", str(second), "--migrate", "--backup-dir", str(backup)).returncode, 0)
        self.assertTrue(old.is_symlink())
        self.assertEqual(old.resolve(), (self.source / "quality-mind").resolve())
        self.assertTrue(second_old.is_symlink())
        manifest = json.loads((backup / "manifest.json").read_text())
        self.assertEqual(stat.S_IMODE(backup.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE((backup / "manifest.json").stat().st_mode), 0o600)
        backed_up = {row["destination"]: (backup / row["backup"] / "SKILL.md").read_text() for row in manifest}
        self.assertEqual(backed_up[str(old)], "local change")
        self.assertEqual(backed_up[str(second_old)], "second local change")
        self.assertEqual((local / "SKILL.md").read_text(), "keep")
        self.assertEqual(self.run_installer("--target", str(second), "--check").returncode, 0)

    def test_failed_symlink_creation_restores_moved_copy_and_other_target(self):
        spec = importlib.util.spec_from_file_location("install_agent_skills", SCRIPT)
        self.assertIsNotNone(spec)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        self.addCleanup(sys.modules.pop, spec.name, None)
        spec.loader.exec_module(module)

        old = self.target / "quality-mind"
        old.mkdir(parents=True)
        (old / "SKILL.md").write_text("original")
        second = self.root / "second" / "skills" / "product-mind"
        entries = [
            module.Entry(self.source / "product-mind", second),
            module.Entry(self.source / "quality-mind", old, True),
        ]
        backup = self.root / "backup"
        original_symlink = module.os.symlink
        calls = 0

        def failing_symlink(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("injected failure")
            return original_symlink(*args, **kwargs)

        with mock.patch.object(module.os, "symlink", side_effect=failing_symlink):
            with self.assertRaises(OSError):
                module.apply_entries(entries, backup)
        self.assertEqual((old / "SKILL.md").read_text(), "original")
        self.assertFalse(second.exists())
        self.assertFalse(backup.exists())

    def test_unrelated_symlink_is_a_conflict(self):
        other = self.root / "other"
        other.mkdir()
        self.target.mkdir(parents=True)
        (self.target / "quality-mind").symlink_to(other)

        self.assertNotEqual(self.run_installer("--apply").returncode, 0)
        self.assertFalse((self.target / "product-mind").exists())

    def test_target_already_is_source(self):
        self.target.parent.mkdir(parents=True)
        self.target.symlink_to(self.source, target_is_directory=True)

        self.assertEqual(self.run_installer("--check").returncode, 0)
        self.assertEqual(self.run_installer("--apply").returncode, 0)
        self.assertEqual(len(list(self.source.iterdir())), 2)

    def test_default_source_in_worktree_cannot_be_installed_to_home(self):
        if not (SCRIPT.parent.parent / ".git").is_file():
            self.skipTest("linked worktree 以外では適用しない")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--target", str(self.target), "--apply"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.target.exists())

        explicit = subprocess.run(
            [sys.executable, str(SCRIPT), "--source", str(SCRIPT.parent.parent / ".agents" / "skills"),
             "--target", str(self.target), "--apply"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(explicit.returncode, 0)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
