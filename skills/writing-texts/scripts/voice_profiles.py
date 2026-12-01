#!/usr/bin/env python3
"""Inspect or initialize agent-independent voice profiles. Python 3.9+, stdlib only.

Never infer preferences, merge differing bodies, or scan unrelated directories.
The agent supplies the project root and handles semantic decisions separately.
"""
import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

SCHEMA_VERSION = 1
STATES = {"unconfigured", "imported", "configured"}
ASSETS = Path(__file__).resolve().parent.parent / "assets"


class ProfileError(Exception):
    def __init__(self, message, status="error"):
        super().__init__(message)
        self.status = status


class InspectionChanged(ProfileError):
    """An optimistic inspection observed two different filesystem states."""


@dataclass(frozen=True)
class Snapshot:
    kind: str
    data: bytes = b""
    target: str = ""
    identity: tuple = ()


def file_identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_mode)


def changed_since(path, identity):
    try:
        return file_identity(path.lstat()) != identity
    except FileNotFoundError:
        return True


def snapshot(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return Snapshot("missing")
    identity = file_identity(info)
    if stat.S_ISLNK(info.st_mode):
        try:
            target = os.readlink(path)
        except OSError as error:
            if changed_since(path, identity):
                raise InspectionChanged(f"Link changed while reading: {path}") from error
            raise
        return Snapshot("link", target=target, identity=identity)
    if not stat.S_ISREG(info.st_mode):
        raise ProfileError(f"Expected a regular file: {path}")
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0))
    except OSError as error:
        if changed_since(path, identity):
            raise InspectionChanged(f"File changed while opening: {path}") from error
        raise
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        if (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino):
            raise InspectionChanged(f"File changed while reading: {path}")
        data = stream.read()
        after = os.fstat(stream.fileno())
    if (after.st_size, after.st_mtime_ns) != (info.st_size, info.st_mtime_ns):
        raise InspectionChanged(f"File changed while reading: {path}")
    return Snapshot("file", data=data, identity=identity)


def assert_unchanged(path, expected):
    if snapshot(path) != expected:
        raise ProfileError(f"File changed during migration; inspect again: {path}")


def plain_directory(path, create=False, mode=0o700):
    if path.is_symlink():
        raise ProfileError(f"Refusing a symlinked storage directory: {path}")
    if create:
        path.mkdir(mode=mode, exist_ok=True)
    if path.exists() and not path.is_dir():
        raise ProfileError(f"Expected a directory: {path}")


def parse_profile(data, scope):
    """Parse only our small metadata format; retain legacy content byte-for-byte."""
    text = data.decode("utf-8")
    match = re.match(rb"\A(?:\xef\xbb\xbf)?---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", data, re.S)
    if not match:
        if text.lstrip("\ufeff").startswith("---") and re.search(r"(?m)^schema_version\s*:", text):
            raise ProfileError("Unclosed profile metadata; refusing to rewrite")
        return {"version": 0, "state": None, "body": data}
    header = match[1].decode("utf-8")
    if not re.search(r"(?m)^schema_version\s*:", header):
        return {"version": 0, "state": None, "body": data}
    fields = {}
    for line in header.splitlines():
        field = re.fullmatch(r"([a-z_]+):\s*([^\r\n]+)", line)
        if not field or field[1] in fields:
            raise ProfileError("Invalid or duplicate profile metadata field")
        value = field[2].strip()
        if value.startswith(('"', "'")):
            if len(value) < 2 or value[-1] != value[0]:
                raise ProfileError("Unmatched quote in profile metadata")
            value = value[1:-1]
        if '"' in value or "'" in value:
            raise ProfileError("Invalid quote in profile metadata")
        fields[field[1]] = value
    version = fields.get("schema_version", "")
    if not version.isdecimal():
        raise ProfileError("schema_version must be a non-negative integer")
    version = int(version)
    if version > SCHEMA_VERSION:
        raise ProfileError(f"Unsupported schema version {version}; do not downgrade", "unsupported")
    if set(fields) != {"schema_version", "scope", "state"}:
        raise ProfileError("Unknown or missing profile metadata; preserve it for review")
    if fields["scope"] != scope:
        raise ProfileError(f"Profile scope must be {scope}")
    if fields["state"] not in STATES:
        raise ProfileError("Unknown profile state; preserve it for review")
    return {"version": version, "state": fields["state"], "body": data[match.end():]}


def serialize_profile(scope, state, body):
    return f"---\nschema_version: {SCHEMA_VERSION}\nscope: {scope}\nstate: {state}\n---\n".encode() + body


def paths_for(root, scope):
    return root / ".voice" / f"{scope}.md", root / (".agents" if scope == "user" else ".claude") / "voice.md"


def inspect_profile(root, scope):
    current, legacy = paths_for(root, scope)
    plain_directory(root)
    if not root.is_dir():
        raise ProfileError(f"Root does not exist: {root}")
    plain_directory(current.parent)
    plain_directory(legacy.parent)
    current_snapshot, legacy_snapshot = snapshot(current), snapshot(legacy)
    if snapshot(current) != current_snapshot or snapshot(legacy) != legacy_snapshot:
        raise InspectionChanged("Profile changed during inspection; inspect again")
    if current_snapshot.kind == "link":
        raise ProfileError(f"Canonical profile must be a regular file: {current}")
    if legacy_snapshot.kind == "link":
        direct_targets = {os.path.relpath(current, legacy.parent), str(current), str(current.resolve())}
        if legacy_snapshot.target not in direct_targets:
            raise ProfileError(f"Unexpected legacy symlink; inspect manually: {legacy}")
        if current_snapshot.kind == "missing":
            raise ProfileError(f"Dangling compatibility link; restore the canonical profile from backup: {legacy}")
        if legacy.resolve(strict=True) != current.resolve(strict=True):
            raise ProfileError(f"Compatibility link does not resolve to the canonical profile: {legacy}")

    canonical = parse_profile(current_snapshot.data, scope) if current_snapshot.kind == "file" else None
    old = parse_profile(legacy_snapshot.data, scope) if legacy_snapshot.kind == "file" else None
    if canonical and old and canonical["body"] != old["body"]:
        raise ProfileError(f"Profiles differ; review both files before merging: {current} and {legacy}", "conflict")
    source = canonical or old
    if source is None:
        payload = (ASSETS / f"{scope}.md").read_bytes()
        parse_profile(payload, scope)
        action = "create"
    elif canonical and canonical["version"] == SCHEMA_VERSION:
        payload = current_snapshot.data
        action = "reconcile" if old else "none"
    else:
        state = source["state"] or ("imported" if source["body"].strip() else "unconfigured")
        payload = serialize_profile(scope, state, source["body"])
        action = "migrate"
    return {"action": action, "payload": payload, "current": current_snapshot, "legacy": legacy_snapshot}


def atomic_write(path, data, expected):
    """Publish complete bytes; never overwrite a newly appeared destination."""
    fd, name = tempfile.mkstemp(prefix=".voice-tmp-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        assert_unchanged(path, expected)
        if expected.kind == "missing":
            os.link(temporary, path)
        else:
            os.replace(temporary, path)
        if snapshot(path).data != data:
            raise ProfileError(f"Verification failed after writing: {path}")
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def migration_lock(directory):
    """OS-owned advisory lock; released on exit or crash, no stale lock deletion."""
    path = directory / ".migration.lock"
    if path.is_symlink():
        raise ProfileError(f"Refusing a symlinked migration lock: {path}")
    fd = os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        if os.name == "nt":
            import msvcrt
            if os.fstat(fd).st_size == 0:
                os.write(fd, b"0")
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def protect_local_files(directory):
    ignore = directory / ".gitignore"
    before = snapshot(ignore)
    if before.kind == "link":
        raise ProfileError(f"Refusing a symlinked ignore file: {ignore}")
    safety_block = b"# Local writing-texts migration files\n/backups/\n/.migration.lock\n/.voice-tmp-*\n"
    if not before.data.endswith(safety_block):
        data = before.data
        if data and not data.endswith(b"\n"):
            data += b"\n"
        atomic_write(ignore, data + safety_block, before)


def backup(directory, scope, label, data):
    folder = directory / "backups"
    plain_directory(folder, create=True)
    digest = hashlib.sha256(data).hexdigest()
    path = folder / f"{scope}.{label}.{digest}.md"
    before = snapshot(path)
    if before.kind == "file" and before.data == data:
        return path
    if before.kind != "missing":
        raise ProfileError(f"Unexpected backup contents; refusing to overwrite: {path}")
    atomic_write(path, data, before)
    return path


def install_alias(legacy, current, expected_legacy, expected_current):
    fd, name = tempfile.mkstemp(prefix=".voice-tmp-", dir=legacy.parent)
    os.close(fd)
    temporary = Path(name)
    try:
        temporary.unlink()
        temporary.symlink_to(os.path.relpath(current, legacy.parent))
        assert_unchanged(legacy, expected_legacy)
        assert_unchanged(current, expected_current)
        os.replace(temporary, legacy)
        if not legacy.is_symlink() or legacy.resolve(strict=True) != current.resolve(strict=True):
            raise ProfileError(f"Compatibility link verification failed: {legacy}")
    finally:
        temporary.unlink(missing_ok=True)


def process_profile(root, scope, apply=False):
    root = Path(os.path.abspath(root))
    current, legacy = paths_for(root, scope)
    result = {"scope": scope, "path": str(current), "legacy_path": str(legacy), "ok": False}
    try:
        if scope not in {"user", "project"}:
            raise ProfileError("Scope must be user or project")
        for attempt in range(3):
            try:
                plan = inspect_profile(root, scope)
                break
            except InspectionChanged:
                if attempt == 2:
                    raise
        result["action"] = plan["action"]
        if not apply or plan["action"] == "none":
            result.update(ok=True, status="ready" if plan["action"] == "none" else "pending")
            return result
        plain_directory(current.parent, create=True, mode=0o700 if scope == "user" else 0o755)
        with migration_lock(current.parent):
            # Another invocation may have finished after our first inspection.
            plan = inspect_profile(root, scope)
            result["action"] = plan["action"]
            if plan["action"] == "none":
                result.update(ok=True, status="ready")
                return result
            protect_local_files(current.parent)
            backups = []
            result["backups"] = backups
            for label, before in [("canonical", plan["current"]), ("legacy", plan["legacy"])]:
                if before.kind == "file" and (label == "legacy" or before.data != plan["payload"]):
                    backups.append(str(backup(current.parent, scope, label, before.data)))
            assert_unchanged(legacy, plan["legacy"])
            assert_unchanged(current, plan["current"])
            if plan["current"].kind == "missing" or plan["current"].data != plan["payload"]:
                atomic_write(current, plan["payload"], plan["current"])
            published = snapshot(current)
            if published.data != plan["payload"]:
                raise ProfileError(f"Canonical profile changed before alias installation: {current}")
            if plan["legacy"].kind == "file":
                install_alias(legacy, current, plan["legacy"], published)
            verified = inspect_profile(root, scope)
            if verified["action"] != "none":
                raise ProfileError("Migration is incomplete; inspect again")
            result.update(ok=True, status="ready")
    except (OSError, UnicodeError, ProfileError, ValueError) as error:
        result.update(ok=False, status=getattr(error, "status", "error"), message=str(error))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["inspect", "apply"])
    parser.add_argument("--home", type=Path, default=Path.home(), help="User home (explicit isolated directory in tests)")
    parser.add_argument("--project-root", type=Path, help="Explicit project root; never inferred from cwd")
    parser.add_argument("--scope", choices=["user", "project", "both"], default="both")
    args = parser.parse_args(argv)
    if args.scope != "user" and args.project_root is None:
        parser.error("Supply --project-root, or use --scope user outside a project")
    targets = []
    if args.scope != "project":
        targets.append((args.home, "user"))
    if args.scope != "user":
        targets.append((args.project_root, "project"))
    results = []
    for raw_root, scope in targets:
        try:
            root = raw_root.expanduser().resolve()
            if scope == "project":
                # Never resolve an unused --home in a project-only operation.
                homes = {Path.home().resolve()}
                if args.scope == "both":
                    try:
                        homes.add(args.home.expanduser().resolve())
                    except (OSError, RuntimeError, ValueError):
                        pass
                if root in homes or root == Path(root.anchor):
                    raise ProfileError("The home directory and filesystem root are not projects")
            results.append(process_profile(root, scope, apply=args.command == "apply"))
        except (OSError, RuntimeError, ValueError, ProfileError) as error:
            results.append({"scope": scope, "root": str(raw_root), "ok": False,
                            "status": "error", "message": str(error)})
    report = {"schema_version": SCHEMA_VERSION, "command": args.command,
              "ok": all(r["ok"] for r in results), "profiles": results}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
