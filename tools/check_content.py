#!/usr/bin/env python3
"""Checks content/v1/ before a pull request can merge.

  python3 tools/check_content.py [BASE_MANIFEST]

- manifest.json and changelog.json parse as JSON;
- every file listed in the manifest exists, parses, and its SHA-256
  matches the manifest;
- content/v1/ holds nothing except manifest.json and the listed files;
- if BASE_MANIFEST (the manifest on main) is given: when any file in
  content/v1/ changed, contentVersion went up by exactly 1; when nothing
  changed, it stayed the same. A missing base counts as version 0.
"""
import hashlib
import json
import pathlib
import sys

CONTENT = pathlib.Path(__file__).resolve().parent.parent / 'content' / 'v1'


def fail(msg):
    print(f'::error::{msg}')
    return 1


def main():
    errors = 0
    try:
        manifest = json.loads((CONTENT / 'manifest.json').read_bytes())
    except Exception as e:  # noqa: BLE001
        sys.exit(fail(f'manifest.json does not parse: {e}'))
    try:
        changelog = json.loads((CONTENT / 'changelog.json').read_bytes())
        for entry in changelog['entries']:
            for key in ('date', 'screen', 'title', 'text'):
                if not isinstance(entry.get(key), str):
                    errors += fail(f'changelog entry missing "{key}": {entry}')
    except Exception as e:  # noqa: BLE001
        errors += fail(f'changelog.json does not parse: {e}')

    version = manifest.get('contentVersion')
    if not isinstance(version, int):
        errors += fail('contentVersion must be a whole number')
    if not isinstance(manifest.get('minAppVersion'), str):
        errors += fail('minAppVersion must be text such as "1.0.0"')
    files = manifest.get('files', {})
    if 'changelog.json' not in files:
        errors += fail('manifest must list changelog.json')
    for name, expected in files.items():
        path = CONTENT / name
        if not path.exists():
            errors += fail(f'{name} is listed but missing')
            continue
        data = path.read_bytes()
        try:
            json.loads(data)
        except Exception as e:  # noqa: BLE001
            errors += fail(f'{name} does not parse: {e}')
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            errors += fail(f'{name}: SHA-256 is {actual}, manifest says '
                           f'{expected}. Run tools/publish_content.py.')
    for path in CONTENT.iterdir():
        if path.name != 'manifest.json' and path.name not in files:
            errors += fail(f'{path.name} is not allowed in content/v1/ '
                           '(only manifest.json and the listed JSON files)')

    if len(sys.argv) > 1:
        base_path = pathlib.Path(sys.argv[1])
        base = (json.loads(base_path.read_text())
                if base_path.exists() and base_path.stat().st_size
                else {'contentVersion': 0, 'files': {}})
        changed = base.get('files') != files
        want = base['contentVersion'] + (1 if changed else 0)
        if version != want:
            errors += fail(
                f'contentVersion is {version} but must be {want} '
                f'(main has {base["contentVersion"]}; content '
                f'{"changed" if changed else "did not change"})')

    if errors:
        sys.exit(1)
    print(f'content/v1 OK: contentVersion {version}, {len(files)} files')


if __name__ == '__main__':
    main()
