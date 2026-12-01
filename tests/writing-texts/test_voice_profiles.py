"""Filesystem contracts; every test uses its own synthetic home and project."""
import importlib.util
import codecs
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[2] / "skills/writing-texts/scripts/voice_profiles.py"
spec = importlib.util.spec_from_file_location("voice_profiles", SCRIPT)
voice = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = voice
spec.loader.exec_module(voice)


class ProfilesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.home = self.root / "home"
        self.project = self.root / "project"
        self.home.mkdir()
        self.project.mkdir()
        self.old = self.home / ".agents/voice.md"
        self.new = self.home / ".voice/user.md"

    def write(self, path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def run_profile(self, apply=True, root=None, scope="user"):
        return voice.process_profile(root or self.home, scope, apply=apply)

    def cli(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), "--home", str(self.home), *args],
                                capture_output=True, text=True)
        return result, json.loads(result.stdout)

    def test_inspection_creates_nothing(self):
        result = self.run_profile(apply=False)
        self.assertEqual(result["action"], "create")
        self.assertFalse((self.home / ".voice").exists())

    def test_initialization_creates_two_unconfigured_profiles(self):
        result, report = self.cli("apply", "--project-root", str(self.project))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(report["ok"])
        for path, scope in [(self.new, "user"), (self.project / ".voice/project.md", "project")]:
            profile = voice.parse_profile(path.read_bytes(), scope)
            self.assertEqual(profile["version"], 1)
            self.assertEqual(profile["state"], "unconfigured")
        self.assertFalse((self.home / ".agents").exists())
        self.assertFalse((self.project / ".claude").exists())

    def test_user_only_does_not_create_project_in_cwd(self):
        result, report = self.cli("apply", "--scope", "user")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(report["profiles"]), 1)
        self.assertFalse((self.project / ".voice").exists())

    def test_project_scope_does_not_touch_home(self):
        result, report = self.cli("apply", "--scope", "project", "--project-root", str(self.project))
        self.assertEqual(result.returncode, 0)
        self.assertFalse(self.new.exists())

    def test_repeat_is_byte_and_mtime_noop(self):
        self.run_profile()
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.home.rglob("*") if p.is_file()}
        result = self.run_profile()
        after = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.home.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(result["action"], "none")

    def test_migration_preserves_exact_legacy_bytes_and_alias(self):
        data = '# Голос\r\n\r\n«Сохранить» → «Готово». 2025-01-01\r\n'.encode()
        self.write(self.old, data)
        result = self.run_profile()
        self.assertTrue(result["ok"], result)
        self.assertEqual(voice.parse_profile(self.new.read_bytes(), "user")["body"], data)
        self.assertEqual(voice.parse_profile(self.new.read_bytes(), "user")["state"], "imported")
        self.assertTrue(self.old.is_symlink())
        self.assertEqual(self.old.resolve(), self.new)
        backups = list((self.home / ".voice/backups").glob("*.md"))
        self.assertEqual([p.read_bytes() for p in backups], [data])
        self.assertIn('/backups/', (self.home / '.voice/.gitignore').read_text())
        self.run_profile()
        self.assertEqual(backups, list((self.home / ".voice/backups").glob("*.md")))

    def test_project_migration(self):
        old = self.project / ".claude/voice.md"
        self.write(old, b"# Product\nUse formal address.\n")
        result = self.run_profile(root=self.project, scope="project")
        self.assertTrue(result["ok"])
        self.assertEqual(old.resolve(), self.project / ".voice/project.md")

    def test_unversioned_canonical_is_upgraded(self):
        data = b"# Existing canonical voice\nKeep my terms.\n"
        self.write(self.new, data)
        self.assertTrue(self.run_profile()["ok"])
        self.assertEqual(voice.parse_profile(self.new.read_bytes(), "user")["body"], data)

    def test_legacy_unrelated_frontmatter_is_preserved(self):
        data = b"---\ntitle: Old voice\n---\nKeep all of this.\n"
        self.write(self.old, data)
        self.assertTrue(self.run_profile()["ok"])
        self.assertEqual(voice.parse_profile(self.new.read_bytes(), "user")["body"], data)

    def test_zero_schema_upgrades_without_changing_body(self):
        data = voice.serialize_profile("user", "imported", b"Existing rule\n").replace(b"schema_version: 1", b"schema_version: 0")
        self.write(self.new, data)
        self.assertTrue(self.run_profile()["ok"])
        self.assertEqual(voice.parse_profile(self.new.read_bytes(), "user")["body"], b"Existing rule\n")

    def test_identical_old_and_current_keep_current_and_link_old(self):
        body = b"# Voice\nKeep exact terms.\n"
        self.write(self.old, body)
        current = voice.serialize_profile("user", "configured", body)
        self.write(self.new, current)
        self.assertTrue(self.run_profile()["ok"])
        self.assertEqual(self.new.read_bytes(), current)
        self.assertTrue(self.old.is_symlink())

    def test_conflicting_profiles_are_not_changed(self):
        self.write(self.old, b"Use informal address.\n")
        self.write(self.new, voice.serialize_profile("user", "configured", b"Use formal address.\n"))
        before = (self.old.read_bytes(), self.new.read_bytes())
        result = self.run_profile()
        self.assertEqual(result["status"], "conflict")
        self.assertFalse(result["ok"])
        self.assertEqual(before, (self.old.read_bytes(), self.new.read_bytes()))
        self.assertFalse((self.home / ".voice/backups").exists())

    def test_newer_schema_not_downgraded(self):
        data = voice.serialize_profile("user", "configured", b"Rule\n").replace(b"schema_version: 1", b"schema_version: 9")
        self.write(self.new, data)
        result = self.run_profile()
        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(self.new.read_bytes(), data)

    def test_bom_does_not_hide_newer_schema(self):
        data = codecs.BOM_UTF8 + voice.serialize_profile("user", "configured", b"Rule\n").replace(b"schema_version: 1", b"schema_version: 9")
        self.write(self.new, data)
        self.assertEqual(self.run_profile()["status"], "unsupported")
        self.assertEqual(self.new.read_bytes(), data)

    def test_unmatched_metadata_quote_is_rejected(self):
        data = voice.serialize_profile("user", "configured", b"Rule").replace(b"state: configured", b'state: "configured')
        self.write(self.new, data)
        self.assertFalse(self.run_profile()["ok"])
        self.assertEqual(self.new.read_bytes(), data)

    def test_invalid_metadata_not_overwritten(self):
        for data in [b"---\nschema_version: nope\n---\nRule", b"---\nschema_version: 1\n", voice.serialize_profile("project", "configured", b"Rule")]:
            with self.subTest(data=data):
                self.write(self.new, data)
                self.assertFalse(self.run_profile()["ok"])
                self.assertEqual(self.new.read_bytes(), data)

    def test_unknown_metadata_is_preserved_by_refusing_rewrite(self):
        data = voice.serialize_profile("user", "configured", b"Rule").replace(b"scope:", b"custom: important\nscope:")
        self.write(self.new, data)
        self.assertFalse(self.run_profile()["ok"])
        self.assertEqual(self.new.read_bytes(), data)

    def test_canonical_symlink_not_followed(self):
        elsewhere = self.root / 'other.md'
        elsewhere.write_bytes(b"Other data")
        self.new.parent.mkdir()
        self.new.symlink_to(elsewhere)
        self.assertFalse(self.run_profile()["ok"])
        self.assertEqual(elsewhere.read_bytes(), b"Other data")

    def test_unexpected_legacy_link_not_followed(self):
        elsewhere = self.root / 'other.md'
        elsewhere.write_bytes(b"Other voice")
        self.old.parent.mkdir()
        self.old.symlink_to(elsewhere)
        self.assertFalse(self.run_profile()["ok"])
        self.assertFalse(self.new.exists())

    def test_dangling_compatibility_link_is_not_silently_reset(self):
        self.old.parent.mkdir()
        self.old.symlink_to(self.new)
        self.assertFalse(self.run_profile()["ok"])
        self.assertFalse(self.new.exists())

    def test_lexically_matching_but_broken_link_is_not_ready(self):
        self.run_profile()
        self.old.parent.mkdir()
        self.old.symlink_to('../missing/../.voice/user.md')
        self.assertFalse(self.old.exists())
        self.assertFalse(self.run_profile(apply=False)["ok"])

    def test_legacy_link_traversing_symlink_before_dotdot_is_rejected(self):
        self.run_profile()
        outside = self.root / 'outside'
        (outside / 'child').mkdir(parents=True)
        self.write(outside / '.voice/user.md', b'Unrelated data')
        (self.home / 'redirect').symlink_to(outside / 'child', target_is_directory=True)
        self.old.parent.mkdir()
        self.old.symlink_to('../redirect/../.voice/user.md')
        self.assertNotEqual(self.old.resolve(), self.new)
        self.assertFalse(self.run_profile()["ok"])

    def test_backup_ignore_rules_override_earlier_negation(self):
        subprocess.run(['git', 'init', '-q', str(self.home)], check=True)
        self.write(self.new.parent / '.gitignore', b'/backups/\n!/backups/\n')
        self.write(self.old, b'Original voice')
        self.assertTrue(self.run_profile()["ok"])
        backup = next((self.new.parent / 'backups').glob('*.md'))
        result = subprocess.run(['git', 'check-ignore', '-q', str(backup)], cwd=self.home)
        self.assertEqual(result.returncode, 0)

    def test_symlinked_storage_directory_is_not_used(self):
        other = self.root / "other"
        other.mkdir()
        (self.home / '.voice').symlink_to(other, target_is_directory=True)
        self.assertFalse(self.run_profile()["ok"])
        self.assertEqual(list(other.iterdir()), [])

    def test_symlinked_backups_are_not_used(self):
        other = self.root / "other"
        other.mkdir()
        self.new.parent.mkdir()
        (self.new.parent / 'backups').symlink_to(other, target_is_directory=True)
        self.write(self.old, b"Original voice")
        self.assertFalse(self.run_profile()["ok"])
        self.assertEqual(list(other.iterdir()), [])
        self.assertEqual(self.old.read_bytes(), b"Original voice")

    def test_partial_alias_failure_is_reported_and_retry_recovers(self):
        self.write(self.old, b"Important original voice")
        with patch.object(voice, "install_alias", side_effect=OSError("simulated alias failure")):
            result = self.run_profile()
        self.assertFalse(result["ok"])
        self.assertFalse(self.old.is_symlink())
        self.assertEqual(self.old.read_bytes(), b"Important original voice")
        self.assertTrue(self.run_profile()["ok"])
        self.assertTrue(self.old.is_symlink())
        self.assertEqual(len(list((self.new.parent / "backups").glob("*.md"))), 1)

    def test_failed_new_file_publish_keeps_original(self):
        self.write(self.old, b"Original voice")
        with patch.object(voice, "atomic_write", side_effect=OSError("simulated disk failure")):
            result = self.run_profile()
        self.assertFalse(result["ok"])
        self.assertFalse(self.new.exists())
        self.assertEqual(self.old.read_bytes(), b"Original voice")

    def test_reports_backup_written_before_later_backup_failure(self):
        body = b'Original voice'
        self.write(self.old, body)
        self.write(self.new, body)
        broken = self.new.parent / 'backups' / ('user.legacy.' + hashlib.sha256(body).hexdigest() + '.md')
        self.write(broken, b'Unexpected existing contents')
        result = self.run_profile()
        self.assertFalse(result['ok'])
        self.assertEqual(len(result['backups']), 1)
        self.assertEqual(Path(result['backups'][0]).read_bytes(), body)
        self.assertEqual(self.new.read_bytes(), body)
        self.assertEqual(self.old.read_bytes(), body)

    def test_changed_source_aborts_before_alias(self):
        self.write(self.old, b"Original voice")
        original = voice.install_alias
        def concurrent_edit(*args, **kwargs):
            self.old.write_bytes(b"Updated while migrating")
            return original(*args, **kwargs)
        with patch.object(voice, "install_alias", side_effect=concurrent_edit):
            result = self.run_profile()
        self.assertFalse(result["ok"])
        self.assertEqual(self.old.read_bytes(), b"Updated while migrating")
        self.assertFalse(self.old.is_symlink())
        self.assertEqual(self.run_profile()["status"], "conflict")

    def test_cli_reports_each_scope_after_one_conflict(self):
        self.write(self.old, b"Old")
        self.write(self.new, voice.serialize_profile("user", "configured", b"New"))
        result, report = self.cli("apply", "--project-root", str(self.project))
        self.assertEqual(result.returncode, 2)
        self.assertFalse(report["ok"])
        self.assertTrue((self.project / '.voice/project.md').exists())

    def test_two_concurrent_runs_converge(self):
        self.write(self.old, b"Original voice")
        command = [sys.executable, str(SCRIPT), 'apply', '--home', str(self.home), '--scope', 'user']
        processes = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(2)]
        for process in processes:
            stdout, stderr = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 0, stdout + stderr)
        self.assertTrue(self.old.is_symlink())
        self.assertEqual(len(list((self.new.parent / 'backups').glob('*.md'))), 1)

    def test_second_run_finishing_during_first_inspection_is_rechecked(self):
        self.write(self.old, b'Original voice')
        original = voice.snapshot
        interleaved = False
        def interleave(path):
            nonlocal interleaved
            observed = original(path)
            if path == self.new and observed.kind == 'missing' and not interleaved:
                interleaved = True
                result, report = self.cli('apply', '--scope', 'user')
                self.assertEqual(result.returncode, 0, report)
            return observed
        with patch.object(voice, 'snapshot', side_effect=interleave):
            result = self.run_profile()
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['action'], 'none')

    def test_legacy_replaced_between_lstat_and_open_is_rechecked(self):
        self.write(self.old, b'Original voice')
        original = voice.os.open
        interleaved = False
        def interleave(path, *args, **kwargs):
            nonlocal interleaved
            if Path(path) == self.old and not interleaved:
                interleaved = True
                result, report = self.cli('apply', '--scope', 'user')
                self.assertEqual(result.returncode, 0, report)
            return original(path, *args, **kwargs)
        with patch.object(voice.os, 'open', side_effect=interleave):
            result = self.run_profile()
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['action'], 'none')

    def test_bad_home_expansion_reports_error_but_checks_project(self):
        result = subprocess.run([sys.executable, str(SCRIPT), 'apply', '--home', '~synthetic-account-not-existing', '--project-root', str(self.project)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertFalse(report['profiles'][0]['ok'])
        self.assertTrue(report['profiles'][1]['ok'])

    def test_project_only_does_not_resolve_unused_home(self):
        result = subprocess.run([sys.executable, str(SCRIPT), 'apply', '--scope', 'project', '--home', '~synthetic-account-not-existing', '--project-root', str(self.project)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_project_root_cannot_be_home(self):
        result = subprocess.run([sys.executable, str(SCRIPT), 'apply', '--home', str(self.home), '--project-root', str(self.home)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.home / '.voice/project.md').exists())


if __name__ == "__main__":
    unittest.main()
