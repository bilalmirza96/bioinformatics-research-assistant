"""Local reference index. Only bundled Markdown sections enter the disk cache."""
from contextlib import closing
from functools import lru_cache
import json
import os
from pathlib import Path
import sqlite3

GUIDE = Path(__file__).resolve().parents[1] / 'skills/internal/taxonomy/references'
DEFAULT = GUIDE / 'functional_taxonomy.json'


def revision(path):
    s = path.stat()
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def canonical(value):
    return value.strip().casefold() if isinstance(value, str) else ''


@lru_cache(maxsize=4)
def _catalog(path, stamp):
    catalog = json.loads(path.read_text(encoding='utf8'))
    if not isinstance(catalog['version'], str) or not catalog['version'].strip() or not catalog['lineages']:
        raise ValueError('Missing version or lineages')
    names, states, families, lineages = {}, {}, {}, {}
    for lineage, group in catalog['lineages'].items():
        for key, state in group['states'].items():
            states[key] = (lineage, state)
            identity = state.get('identity')
            if identity:
                families.setdefault(identity, []).append(key)
            lineages.setdefault(lineage, []).append(key)
            def add(value, field):
                term = canonical(value)
                if term and term != 'none':
                    fields = names.setdefault(term, {}).setdefault(key, [])
                    if field not in fields:
                        fields.append(field)
            add(key, 'id')
            for field in ('label', 'display_name', 'stanford_label', 'tam_class', 'cl_parent'):
                add(state.get(field), field)
            add((state.get('type_specimen') or {}).get('state'), 'type_specimen')
            for field in ('synonyms', 'candidate_names', 'comparators'):
                for item in state.get(field) or []:
                    add(item['state'], 'synonym' if field == 'synonyms' else field)
            for alias in state.get('search_aliases') or []:
                add(alias, 'search_alias')
            add(identity, 'identity')
            parent = catalog.get('identity', {}).get(identity, {})
            add(parent.get('display_name'), 'identity_name')
            add(state.get('programme'), 'programme')
            add(lineage, 'lineage')
    return catalog, names, states, families, lineages


def index(path):
    return _catalog(path, revision(path))


def edition_conflict(catalog):
    bundled = index(DEFAULT)[0]
    return catalog['version'] == bundled['version'] and catalog != bundled


def sections(path):
    result = {}
    for chunk in path.read_text(encoding='utf8').split('\n## ')[1:]:
        title, _, body = chunk.partition('\n')
        result[title] = body
    return result


@lru_cache(maxsize=32)
def memory_sections(path, stamp):
    return sections(path)


def section(path, key):
    return _section(path, revision(path), key, os.getenv('BRA_TAXONOMY_CACHE'))


@lru_cache(maxsize=512)
def _section(path, stamp, key, setting):
    if setting != 'off' and path.parent == GUIDE and not path.is_symlink():
        try:
            directory = Path(setting) if setting else Path(
                os.getenv('XDG_CACHE_HOME') or Path.home() / '.cache') / 'bra'
            directory.mkdir(parents=True, exist_ok=True, mode=0o700)
            with closing(sqlite3.connect(directory / 'taxonomy-v1.sqlite', timeout=0.1)) as db:
                db.execute('CREATE TABLE IF NOT EXISTS cards '
                           '(file TEXT, revision TEXT, id TEXT, body TEXT, PRIMARY KEY(file,id))')
                args = (str(path), str(stamp))
                row = db.execute('SELECT body FROM cards WHERE file=? AND revision=? AND id=?',
                                 (*args, key)).fetchone()
                if row:
                    return row[0]
                content = sections(path)
                with db:
                    db.execute('DELETE FROM cards WHERE file=?', args[:1])
                    db.executemany('INSERT INTO cards VALUES (?,?,?,?)',
                                   ((*args, k, v) for k, v in content.items()))
                return content.get(key, '')
        except (sqlite3.Error, OSError, RuntimeError):
            pass
    return memory_sections(path, stamp).get(key, '')
