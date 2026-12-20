#!/usr/bin/env python3
"""Copies corrected content files from the app into content/v1/ and
updates manifest.json (contentVersion + 1, fresh SHA-256 for every file).

Run from the root of this repository, after the matching autism-app pull
request is ready:

  python3 tools/publish_content.py ../autism-app sources.json changelog.json

Never type a hash by hand: this script writes them all. Nothing reaches
anyone until the pull request with these changes is merged.
"""
import hashlib
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'content' / 'v1'


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    # The app keeps English content in assets/content/en/ (older copies of
    # the app used assets/content/). Updates are English only.
    app = pathlib.Path(sys.argv[1]) / 'assets' / 'content' / 'en'
    if not app.is_dir():
        app = app.parent
    names = sys.argv[2:]
    manifest_path = CONTENT / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    if 'changelog.json' not in names:
        print('Note: changelog.json not included. Add an entry for the '
              'correction in autism-app first, then include it here.')
    for name in names:
        if name not in manifest['files']:
            sys.exit(f'{name} is not a content file the app reads')
        src = app / name
        json.loads(src.read_bytes())  # must parse
        shutil.copyfile(src, CONTENT / name)
        print(f'copied {name}')
    manifest['contentVersion'] += 1
    manifest['files'] = {
        name: hashlib.sha256((CONTENT / name).read_bytes()).hexdigest()
        for name in manifest['files']
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    print(f"contentVersion is now {manifest['contentVersion']}")


if __name__ == '__main__':
    main()
