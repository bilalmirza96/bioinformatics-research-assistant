"""Small shared primitives for local project records. No scientific dependencies."""
import contextlib
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def file_hash(path, deadline=None):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError('Wall-time budget exhausted while checking file dependencies')
            h.update(block)
    return h.hexdigest()


def project(root):
    root = Path(root).expanduser().resolve()
    if not (root / 'bra/project.json').is_file():
        raise ValueError('Use an existing BRA project; no research project is created implicitly')
    return root


def local_path(root, name):
    if not isinstance(name, str) or not name:
        raise ValueError('Expected a nonempty project-relative path')
    path = (root / name).resolve()
    if Path(name).is_absolute() or not path.is_relative_to(root.resolve()):
        raise ValueError(f'Path must stay within the project: {name}')
    return path


def load(path, default=None):
    path = Path(path)
    if not path.exists():
        return {} if default is None else default
    return json.loads(path.read_text(encoding='utf8'))


def save(path, value):
    path = Path(path)
    content = json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf8', dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


@contextlib.contextmanager
def locked(root, name):
    """Serialize cooperating commands. Crash releases the OS lock; no stale lock deletion needed."""
    if os.name != 'posix':
        raise ValueError('Mutating research-operations commands currently require a POSIX host for process locking')
    import fcntl
    path = root / 'bra' / f'.{name}.lock'
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError(f'Another BRA {name} operation is active') from exc
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def archive_then_save(root, relative, value):
    path = local_path(root, relative)
    if path.exists():
        old = load(path)
        if old == value:
            return
        archive = root / 'bra/history' / path.stem / f'{digest(old)}.json'
        if not archive.exists():
            save(archive, old)
    save(path, value)
