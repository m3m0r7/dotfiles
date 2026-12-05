#!/usr/bin/env python3
"""共有 skill を個人用 skill を保護しながら導入・移行する。"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = REPOSITORY_ROOT / ".agents" / "skills"
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


@dataclass(frozen=True)
class Entry:
    source: Path
    destination: Path
    conflict: bool = False


def skill_directories(catalog: Path) -> list[Path]:
    if catalog.is_symlink() or not catalog.is_dir():
        raise ValueError(f"共有 skill の正本が通常の directory ではありません: {catalog}")

    skills = []
    for entry in sorted(catalog.iterdir()):
        if entry.is_symlink():
            raise ValueError(f"共有 skill の正本に symlink があります: {entry}")
        if not entry.is_dir():
            continue
        if not SKILL_NAME.fullmatch(entry.name):
            raise ValueError(f"不正な skill 名です: {entry.name}")
        manifest = entry / "SKILL.md"
        if manifest.is_symlink() or not manifest.is_file():
            raise ValueError(f"SKILL.md が通常の file ではありません: {manifest}")
        skills.append(entry)

    if not skills:
        raise ValueError(f"共有 skill がありません: {catalog}")
    return skills


def inspect_target(source: Path, target: Path, skills: list[Path]) -> tuple[list[Entry], list[Entry]]:
    if target.is_symlink():
        if target.resolve() == source:
            return [], []
        raise ValueError(f"導入先 root は別の symlink です: {target}")
    if target.exists() and not target.is_dir():
        raise ValueError(f"導入先 root は directory ではありません: {target}")
    if target.exists() and target.resolve() == source:
        return [], []

    missing = []
    conflicts = []
    for skill in skills:
        intended = source / skill.name
        destination = target / skill.name
        if destination.is_symlink() and destination.resolve() == intended:
            continue
        if destination.is_symlink() or destination.exists():
            conflicts.append(Entry(intended, destination, True))
        else:
            missing.append(Entry(intended, destination))
    return missing, conflicts


def apply_entries(entries: list[Entry], backup_dir: Path | None) -> None:
    moved: list[tuple[Path, Path]] = []
    created: list[Entry] = []
    created_roots: list[Path] = []
    backup_created = False
    try:
        if backup_dir is not None:
            backup_dir.mkdir(mode=0o700, exist_ok=False)
            backup_created = True
            manifest = [
                {"destination": str(entry.destination), "backup": str(Path(str(index)) / entry.destination.name)}
                for index, entry in enumerate(entries) if entry.conflict
            ]
            manifest_fd = os.open(backup_dir / "manifest.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(manifest_fd, "w", encoding="utf-8") as manifest_file:
                manifest_file.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        for index, entry in enumerate(entries):
            root = entry.destination.parent
            if not root.exists():
                root.mkdir(parents=True)
                created_roots.append(root)
            if entry.conflict:
                assert backup_dir is not None
                backup = backup_dir / str(index) / entry.destination.name
                backup.parent.mkdir(mode=0o700, exist_ok=False)
                os.replace(entry.destination, backup)
                moved.append((entry.destination, backup))
            os.symlink(entry.source, entry.destination, target_is_directory=True)
            created.append(entry)
    except OSError:
        for entry in reversed(created):
            destination = entry.destination
            if destination.is_symlink() and os.readlink(destination) == str(entry.source):
                destination.unlink()
        for destination, backup in reversed(moved):
            os.replace(backup, destination)
        for _, backup in reversed(moved):
            try:
                backup.parent.rmdir()
            except OSError:
                pass
        if backup_created and backup_dir is not None:
            try:
                (backup_dir / "manifest.json").unlink(missing_ok=True)
                backup_dir.rmdir()
            except OSError:
                pass
        for root in reversed(created_roots):
            try:
                root.rmdir()
            except OSError:
                pass
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--catalog", type=Path, help="配布前検査用の skill 正本")
    parser.add_argument("--target", type=Path, action="append", required=True)
    parser.add_argument("--backup-dir", type=Path, help="移行前の同名 skill を退避する新規 directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="衝突しない skill の symlink を作る")
    mode.add_argument("--check", action="store_true", help="全共有 skill の導入済みを検証する")
    mode.add_argument("--migrate", action="store_true", help="同名 skill を退避して symlink に移行する")
    args = parser.parse_args()

    try:
        if args.catalog and (args.apply or args.check or args.migrate):
            raise ValueError("--catalog は読み取り専用の事前検査でだけ使えます。")
        if args.migrate != bool(args.backup_dir):
            raise ValueError("--migrate には未使用の --backup-dir が必要です。")
        source = args.source.expanduser().resolve(strict=not args.catalog)
        if (args.apply or args.migrate) and (REPOSITORY_ROOT / ".git").is_file() and source.is_relative_to(REPOSITORY_ROOT):
            raise ValueError("一時的な worktree の skill を home へ導入できません。")
        catalog = args.catalog.expanduser().resolve(strict=True) if args.catalog else source
        skills = skill_directories(catalog)
        targets = [target.expanduser().absolute() for target in args.target]
        if len(set(targets)) != len(targets):
            raise ValueError("同じ導入先を重複指定できません。")

        missing: list[Entry] = []
        conflicts: list[Entry] = []
        for target in targets:
            target_missing, target_conflicts = inspect_target(source, target, skills)
            missing.extend(target_missing)
            conflicts.extend(target_conflicts)

        if args.migrate:
            backup_dir = args.backup_dir.expanduser().absolute()
            if backup_dir.exists() or backup_dir.is_symlink():
                raise ValueError(f"退避先は未使用の directory にしてください: {backup_dir}")
            if not backup_dir.parent.is_dir():
                raise ValueError(f"退避先の親 directory がありません: {backup_dir.parent}")
            if backup_dir == source or source in backup_dir.parents or any(
                backup_dir == target or target in backup_dir.parents for target in targets
            ):
                raise ValueError("退避先を正本または導入先の内部に置けません。")
            if backup_dir.resolve().is_relative_to(REPOSITORY_ROOT):
                raise ValueError("退避先を repository の内部に置けません。")
            for entry in conflicts:
                if entry.destination.parent.stat().st_dev != backup_dir.parent.stat().st_dev:
                    raise ValueError("退避先と導入先は同じ filesystem に置いてください。")
            apply_entries(missing + conflicts, backup_dir if conflicts else None)
            print(f"共有 skill {len(skills)} 件を照合し、{len(missing)} 件を導入、{len(conflicts)} 件を退避・移行しました。")
            if conflicts:
                print(f"退避先: {backup_dir}")
            return 0

        if conflicts:
            for entry in conflicts:
                print(f"同名の既存内容があります: {entry.destination}", file=sys.stderr)
            print("既存内容を保護するため、何も変更していません。差分を確認後 --migrate と --backup-dir で退避・移行できます。", file=sys.stderr)
            return 1
        if args.check:
            if missing:
                print(f"未導入の共有 skill: {len(missing)} 件", file=sys.stderr)
                return 1
            print(f"共有 skill {len(skills)} 件は全導入先で導入済みです。")
            return 0
        if args.apply:
            apply_entries(missing, None)
            print(f"共有 skill {len(skills)} 件を照合し、{len(missing)} 件を導入しました。")
            return 0
        print(f"共有 skill {len(skills)} 件、導入予定 {len(missing)} 件、同名衝突 0 件です。")
        for entry in missing:
            print(entry.destination)
        return 0
    except (OSError, RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
