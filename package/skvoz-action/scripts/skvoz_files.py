"""Small local file operations. One active writer, no sandbox guarantees."""
import contextlib
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import sys

VERSION = '0.1.1'
PAGES = {'Сегодня', 'Неделя', 'Мой курс', 'Опоры', 'Как мне помогать'}
AUTOMATIC = {'Сегодня', 'Неделя'}


class Conflict(ValueError):
    """Current bytes differ from an expected or managed version."""


def valid_id(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,95}', value):
        raise ValueError('Invalid ID; input is never repaired')
    return value


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


class Store:
    def __init__(self, permitted_root, home, *, view_root=None, writable=True, permitted_view_root=None):
        if not Path(permitted_root).is_absolute() or not Path(home).is_absolute():
            raise ValueError('Explicit absolute permitted root and home required')
        if '..' in Path(permitted_root).parts or '..' in Path(home).parts:
            raise ValueError('Parent traversal is not accepted')
        if view_root is not None and (not Path(view_root).is_absolute() or '..' in Path(view_root).parts):
            raise ValueError('Explicit absolute view root without traversal required')
        self.root = Path(permitted_root).resolve(strict=True)
        self.home = Path(home).absolute()
        self.views = Path(view_root).absolute() if view_root is not None else None
        self.external_views = False
        self.writable = writable
        self.fault = lambda stage: None
        if not self.home.resolve().is_relative_to(self.root) or self.home.resolve() == self.root:
            raise PermissionError('Home must be contained in permitted root')
        if permitted_view_root is not None:
            scope = Path(permitted_view_root)
            if not scope.is_absolute() or '..' in scope.parts:
                raise ValueError('Explicit absolute view scope without traversal required')
            if self.views is None or scope != self.views:
                raise PermissionError('View scope must exactly equal view root')
            self.check_view_folder()
        if self.views is not None:
            self.external_views = not self.views.resolve().is_relative_to(self.root)
            if self.external_views and permitted_view_root is None:
                raise PermissionError('Explicit contained view root required')
            home_path, view_path = self.home.resolve(), self.views.resolve()
            if home_path == view_path or home_path.is_relative_to(view_path) or view_path.is_relative_to(home_path):
                raise PermissionError('View root must be separate from home')
        for directory in ('records', 'operations'):
            path = self.path(directory)
            if writable:
                path.mkdir(parents=True, exist_ok=True)
            elif not path.is_dir():
                raise FileNotFoundError(path)

    def check_view_folder(self):
        """An explicit scope grants one folder, never missing parent chains or aliases."""
        assert self.views is not None
        cursor = self.views
        while cursor != cursor.parent:
            if cursor.is_symlink():
                raise PermissionError('Symlink not permitted')
            cursor = cursor.parent
        if not self.views.parent.is_dir():
            raise PermissionError('View parent must already exist as a real directory')
        if self.views.exists() and not self.views.is_dir():
            raise PermissionError('View scope must be a directory')

    def require_write(self):
        if not self.writable:
            raise PermissionError('No write permission supplied to this Store')

    def path(self, relative):
        rel = Path(relative)
        if rel.is_absolute() or '..' in rel.parts or not rel.parts:
            raise PermissionError('Unauthorized relative path')
        base = self.home
        view_target = rel.parts[0] == '@views'
        if view_target:
            if self.views is None or len(rel.parts) != 2 or rel.name not in {p + '.md' for p in PAGES}:
                raise PermissionError('Only explicitly named view pages permitted')
            base, rel = self.views, Path(rel.name)
            if self.external_views:
                self.check_view_folder()
        path = base / rel
        if not (view_target and self.external_views) and not path.absolute().is_relative_to(self.root):
            raise PermissionError('Path outside permitted root')
        cursor = path
        boundary = Path(path.anchor) if view_target and self.external_views else self.root
        while cursor != boundary:
            if cursor.is_symlink():
                raise PermissionError('Symlink not permitted')
            cursor = cursor.parent
        if not path.resolve().is_relative_to(base.resolve()):
            raise PermissionError('Path escape')
        return path

    @contextlib.contextmanager
    def locked(self):
        self.require_write()
        with self.path('.lock').open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)

    def atomic(self, relative, raw):
        self.require_write()
        if len(raw) > 17 * 1024 * 1024:
            raise ValueError('Managed file exceeds 17 MiB')
        path = self.path(relative)
        path.parent.mkdir(parents=not relative.startswith('@views/'), exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix='.skvoz-', dir=path.parent)
        try:
            with os.fdopen(fd, 'wb') as output:
                output.write(raw)
                output.flush()
                os.fsync(output.fileno())
            self.path(relative)  # Recheck before replacement; not hostile-editor isolation.
            os.replace(temporary, path)
            directory = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
            if path.read_bytes() != raw:
                raise OSError('Read-after-write mismatch')
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)  # Only our own generated temporary file.

    def record_path(self, record_id):
        return f'records/{valid_id(record_id)}.md'

    def version_path(self, record_id, version):
        if type(version) is not int or version < 1:
            raise ValueError('Positive integer version required')
        return f'versions/{valid_id(record_id)}/{version}.md'

    def get(self, record_id, *, version=None, check_dependencies=True):
        relative = self.record_path(record_id) if version is None else self.version_path(record_id, version)
        raw = self.read(relative)
        header, body = raw[4:].split(b'\n---\n', 1)
        meta = json.loads(header)
        if not raw.startswith(b'---\n') or meta['id'] != record_id:
            raise ValueError('Invalid record')
        stale = []
        if check_dependencies:
            for dependency, expected in meta.get('dependencies', {}).items():
                if self.file_hash(self.record_path(dependency)) != expected['hash']:
                    stale.append(dependency)
        return {**meta, 'body': body.decode('utf-8'), 'content_hash': digest(raw),
                'stale': bool(stale), 'stale_dependencies': sorted(stale)}

    def operation_path(self, operation_id):
        return f'operations/{valid_id(operation_id)}.json'

    def read(self, relative):
        path = self.path(relative)
        if path.stat().st_size > 17 * 1024 * 1024:
            raise ValueError('Managed file exceeds 17 MiB; not read')
        return path.read_bytes()

    def file_hash(self, relative):
        path = self.path(relative)
        return digest(self.read(relative)) if path.exists() else None

    def _recover(self, operation_id):
        relative = self.operation_path(operation_id)
        intent = json.loads(self.read(relative))
        if 'view_root' in intent:
            if self.views is None or intent['view_root'] != str(self.views):
                return dict(status='conflict', operation_id=operation_id, reason='view scope changed')
        elif intent['target'].startswith('@views/') and (self.views is None or self.external_views):
            return dict(status='conflict', operation_id=operation_id, reason='legacy view scope unavailable')
        actual = self.file_hash(intent['target'])
        archive = intent.get('archive')
        if intent['state'] == 'applied' and archive and self.file_hash(archive) == intent['after_hash']:
            return intent['result']  # Verified historical result, even if current target changed.
        if actual == intent['after_hash']:
            extra = intent.get('extra')
            if extra:
                wanted = encoded(extra['value'])
                existing = self.file_hash(extra['path'])
                if existing not in (extra['before_hash'], digest(wanted)):
                    return dict(status='conflict', operation_id=operation_id, reason='baseline changed')
                if existing != digest(wanted):
                    self.atomic(extra['path'], wanted)
            if intent['state'] != 'applied':
                intent['state'] = 'applied'
                self.atomic(relative, encoded(intent))
            return intent['result']

        if intent['state'] == 'intent' and actual == intent['before_hash']:
            return dict(status='not_applied', operation_id=operation_id)
        return dict(status='conflict', operation_id=operation_id, actual_hash=actual)

    def recover(self, operation_id):
        with self.locked():
            return self._recover(operation_id)

    def replay(self, operation_id, payload):
        path = self.path(self.operation_path(operation_id))
        if not path.exists():
            return None
        intent = json.loads(self.read(self.operation_path(operation_id)))
        if intent['payload_hash'] != digest(encoded(payload)):
            raise ValueError('Operation ID reused with different payload')
        return self._recover(operation_id)

    def effect(self, operation_id, payload, target, raw, result, archive=None, extra=None):
        intent = dict(state='intent', payload_hash=digest(encoded(payload)),
                      target=target, before_hash=self.file_hash(target),
                      after_hash=digest(raw), result=result, archive=archive, extra=extra)
        if payload.get('action') == 'projection':
            intent['view_root'] = str(self.views)
        relative = self.operation_path(operation_id)
        self.atomic(relative, encoded(intent))  # Persisted before any target effect.
        self.fault('before_effect')
        if archive:
            previous = self.file_hash(archive)
            if previous is not None and previous != digest(raw):
                raise Conflict('Immutable version already exists')
            if previous is None:
                self.atomic(archive, raw)
        self.atomic(target, raw)
        self.fault('after_effect')
        return self._recover(operation_id)

    def put(self, operation_id, record_id, body, *, kind='task', source='',
            expected_version=None, expected_hash=None, status='active', links=None, dependencies=None):
        relative = self.record_path(record_id)
        valid_id(operation_id)
        valid_id(kind)
        valid_id(status)
        if expected_version is not None and (type(expected_version) is not int or expected_version < 1):
            raise ValueError('Expected version must be a positive integer')
        if expected_hash is not None and (not isinstance(expected_hash, str) or not re.fullmatch(r'[0-9a-f]{64}', expected_hash)):
            raise ValueError('Expected hash must be an exact lowercase SHA-256')
        if not isinstance(body, str) or len(body.encode('utf-8')) > 16 * 1024 * 1024:
            raise ValueError('UTF-8 text body up to 16 MiB required')
        if not isinstance(source, str) or len(source) > 4096:
            raise ValueError('Text source required')
        links = {} if links is None else dict(links)
        for relation, destination in links.items():
            valid_id(relation)
            valid_id(destination)
        dependencies = {} if dependencies is None else dict(dependencies)
        for dependency, dep_version in dependencies.items():
            self.version_path(dependency, dep_version)
        payload = dict(action='put', id=record_id, body=body, kind=kind, source=source,
                       expected_version=expected_version, expected_hash=expected_hash,
                       status=status, links=links, dependencies=dependencies)
        with self.locked():
            replay = self.replay(operation_id, payload)
            if replay is not None:
                return replay
            version = 1
            if self.path(relative).exists():
                if expected_version is None and expected_hash is None:
                    raise ValueError('Update requires expected version and/or full content hash')
                old = self.get(record_id)
                if old['type'] == 'diary-original':
                    raise Conflict('Original immutable; create a related correction record')
                if old['type'] != kind:
                    raise Conflict('Record type cannot change')
                if expected_version is not None and old['version'] != expected_version:
                    raise Conflict('Stale version')
                if expected_hash is not None and old['content_hash'] != expected_hash:
                    raise Conflict('Stale content hash')
                baseline = self.file_hash(self.version_path(record_id, old['version']))
                if baseline is None or baseline != old['content_hash']:
                    raise Conflict('Manual change or unapproved existing record; no adoption')
                version = old['version'] + 1
            elif expected_version is not None or expected_hash is not None:
                raise Conflict('Expected record is absent')
            dep_meta = {}
            for dependency, dep_version in dependencies.items():
                current = self.get(dependency, check_dependencies=False)
                historical = self.get(dependency, version=dep_version, check_dependencies=False)
                if current['content_hash'] != historical['content_hash']:
                    raise Conflict('Dependency is stale or manually edited')
                dep_meta[dependency] = dict(version=dep_version, hash=historical['content_hash'])
            link_versions = {relation: self.get(destination, check_dependencies=False)['version']
                             for relation, destination in links.items()}
            meta = dict(id=record_id, type=kind, schema_version=1, version=version,
                        status=status, source=source, links=links, link_versions=link_versions,
                        dependencies=dep_meta)
            raw = b'---\n' + encoded(meta) + b'\n---\n' + body.encode('utf-8')
            result = dict(status='applied', record={**meta, 'body': body, 'content_hash': digest(raw),
                                                  'stale': False, 'stale_dependencies': []})
            return self.effect(operation_id, payload, relative, raw, result,
                               archive=self.version_path(record_id, version))

    def sync_projection(self, operation_id, page, body, *, mode):
        valid_id(operation_id)
        if page not in PAGES or mode not in {'init', 'auto', 'explicit_refresh'}:
            raise ValueError('Unknown explicit page or update mode')
        if not isinstance(body, str) or len(body.encode('utf-8')) > 16 * 1024 * 1024:
            raise ValueError('UTF-8 text body up to 16 MiB required')
        target = f'@views/{page}.md'
        self.path(target)
        payload = dict(action='projection', page=page, body=body, mode=mode,
                       view_root=str(self.views))
        with self.locked():
            replay = self.replay(operation_id, payload)
            if replay is not None:
                return replay
            if mode == 'auto' and page not in AUTOMATIC:
                return self.effect(operation_id, payload, f'outcomes/{operation_id}.json',
                                   encoded(payload), dict(status='skipped', page=page))
            baseline_rel = f'projections/{page}.json'
            baseline_path = self.path(baseline_rel)
            baseline = json.loads(self.read(baseline_rel)) if baseline_path.exists() else None
            actual = self.file_hash(target)
            expected = baseline['hash'] if baseline else None
            if actual != expected or (mode == 'init' and actual is not None):
                proposed = f'proposals/{operation_id}.md'
                result = dict(status='conflict', page=page, proposed=proposed,
                              actual_hash=actual, baseline_hash=expected)
                return self.effect(operation_id, payload, proposed, body.encode('utf-8'), result)
            if mode != 'init' and baseline is None:
                raise Conflict('Projection must be explicitly initialized first')
            raw = body.encode('utf-8')
            extra = dict(path=baseline_rel, before_hash=self.file_hash(baseline_rel),
                         value=dict(hash=digest(raw), page=page, operation_id=operation_id))
            result = dict(status='applied', page=page, content_hash=digest(raw))
            return self.effect(operation_id, payload, target, raw, result,
                               archive=f'projection-versions/{operation_id}.md', extra=extra)

    def export(self):
        """Explicit full export; not used by ordinary get or agent entry."""
        records = [self.get(path.stem) for path in sorted(self.path('records').glob('*.md'))]
        versions = []
        version_root = self.path('versions')
        if version_root.exists():
            for directory in sorted(version_root.iterdir()):
                checked = self.path(f'versions/{valid_id(directory.name)}')
                for path in sorted(checked.glob('*.md')):
                    versions.append(self.get(directory.name, version=int(path.stem)))
        return dict(schema_version=1, helper_version=VERSION, records=records, versions=versions)


def export_home(permitted_root, home):
    """Independent JSON-compatible export, with no initialization writes."""
    return Store(permitted_root, home, writable=False).export()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--home', required=True)
    parser.add_argument('--views')
    parser.add_argument('--view-scope')
    parser.add_argument('--read-only', action='store_true')
    parser.add_argument('action', choices=['put', 'get', 'recover', 'project', 'export'])
    parser.add_argument('--id')
    parser.add_argument('--op')
    parser.add_argument('--version', type=int)
    args = parser.parse_args(argv)
    try:
        store = Store(args.root, args.home, view_root=args.views,
                      writable=not args.read_only and args.action not in {'get', 'export'},
                      permitted_view_root=args.view_scope)
        if args.action in {'put', 'project'}:
            raw = sys.stdin.buffer.read(17 * 1024 * 1024)
            if len(raw) > 16 * 1024 * 1024:
                raise ValueError('JSON request exceeds 16 MiB')
            request = json.loads(raw)
            result = store.put(**request) if args.action == 'put' else store.sync_projection(**request)
        elif args.action == 'get':
            result = store.get(args.id, version=args.version)
        elif args.action == 'recover':
            result = store.recover(args.op)
        else:
            result = store.export()
        print(encoded(result).decode('utf-8'))
        return 2 if result.get('status') in {'conflict', 'not_applied'} else 0
    except (ValueError, TypeError, OSError, KeyError) as error:
        print(encoded(dict(status='error', error=type(error).__name__, message=str(error))).decode('utf-8'),
              file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
