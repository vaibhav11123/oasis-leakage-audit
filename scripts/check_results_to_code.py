#!/usr/bin/env python3
"""Check local script references in RESULTS_TO_CODE.md against the worktree and HEAD."""

import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
MAP = 'RESULTS_TO_CODE.md'
HEADER = ('section', 'doc_number', 'script_path', 'command', 'inputs_with_hashes', 'status')
STATUSES = {'original', 'reconstruction', 'needs_gated_input', 'code_absent', 'not_applicable'}
EMPTY = {'', '-', 'n/a', 'na', 'none', 'unknown', 'missing', 'tbd'}


def cells(line):
    line = line.strip().removeprefix('|')
    if line.endswith('|') and not line.endswith(r'\|'):
        line = line[:-1]
    return tuple(cell.strip().replace(r'\|', '|') for cell in re.split(r'(?<!\\)\|', line))


def value(cell):
    return cell.strip().strip('`').strip()


def placeholder(cell):
    return value(cell).casefold() in EMPTY or value(cell) in ('–', '—')


def head_files():
    tree = subprocess.check_output(['git', 'ls-tree', '-r', '-z', 'HEAD'], cwd=ROOT)
    paths = set()
    for record in tree.split(b'\0'):
        if record:
            metadata, path = record.split(b'\t', 1)
            if metadata.split()[0] in (b'100644', b'100755'):
                paths.add(path.decode('utf-8', errors='surrogateescape'))
    return paths


def check_rows(text, committed, root):
    lines = [(number, cells(line)) for number, line in enumerate(text.splitlines(), 1) if line.strip()]
    headers = [i for i, (_, row) in enumerate(lines) if row == HEADER]
    if not headers:
        return 0, ['expected header: ' + ' | '.join(HEADER)]
    if len(headers) != 1:
        return 0, ['expected exactly one header row']
    rows = lines[headers[0] + 1:]
    if rows and len(rows[0][1]) == len(HEADER) and all(re.fullmatch(r':?-{3,}:?', cell) for cell in rows[0][1]):
        rows = rows[1:]
    if not rows:
        return 0, ['no result rows']
    errors = []
    for line, row in rows:
        prefix = f'line {line}: '
        if len(row) != len(HEADER):
            errors.append(prefix + f'expected six cells, got {len(row)} (escape literal pipes)')
            continue
        section, doc_number, script, command, inputs, status = row
        if not section or not doc_number:
            errors.append(prefix + 'section and doc_number must be present')
        if status not in STATUSES:
            errors.append(prefix + f'invalid status {status!r}')
            continue
        path = value(script)
        if status in ('code_absent', 'not_applicable'):
            if path not in ('', '-', 'none'):
                errors.append(prefix + f'{status} requires a blank, dash, or none script_path')
            continue
        if status == 'needs_gated_input' and placeholder(inputs):
            errors.append(prefix + 'inputs_with_hashes must name the gated input')
        elif placeholder(command) or placeholder(inputs):
            errors.append(prefix + 'command and inputs_with_hashes must be present')
        relative = PurePosixPath(path)
        if placeholder(script) or relative.is_absolute() or '..' in relative.parts or '\\' in path:
            errors.append(prefix + f'expected a repository-relative script_path, got {path!r}')
        elif not (root / path).is_file() or (root / path).is_symlink():
            errors.append(prefix + f'{path}: missing regular file in working tree')
        elif relative.as_posix() not in committed:
            errors.append(prefix + f'{path}: not committed at HEAD (staged alone is not enough)')
    return len(rows), errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-pending-map', action='store_true',
                        help='allow an absent map only before it appears in HEAD')
    args = parser.parse_args()
    try:
        committed = head_files()
    except (OSError, subprocess.CalledProcessError):
        print('Cannot verify commit membership: run from a Git checkout with a valid HEAD')
        return 1
    index = ROOT / MAP
    if not index.is_file():
        if args.allow_pending_map and MAP not in committed:
            print(f'{MAP}: pending, no map checked')
            return 0
        print(f'{MAP}: missing')
        return 1
    count, errors = check_rows(index.read_text(encoding='utf-8'), committed, ROOT)
    for error in errors:
        print(f'{MAP}: {error}')
    if not errors:
        print(f'{MAP}: checked {count} rows against the working tree and committed HEAD')
    return int(bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
