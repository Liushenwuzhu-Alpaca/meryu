"""Build all deliverables into a new or empty directory."""
import argparse
import hashlib
import json
import re
import tomllib
from pathlib import Path

import build
import package_preview as preview
from build import ROOT
from bundles import SOURCES, content


def versioned(name, meta):
    version = meta['version']
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+){2}(?:[-+][\w.-]+)?', version):
        raise ValueError(version)
    return f'{name}-{version}'


def archives():
    for key in SOURCES:
        files = content(key)
        folder = stem = key
        if key == 'tern':
            stem = versioned('meryu-tern', tomllib.loads(files['plugin.toml'].decode()))
        elif key == 'antigravity':
            folder = 'meryu'
            stem = versioned('meryu-antigravity', json.loads(files['plugin.json']))
        for doc in preview.ROOT_FILES:
            files[doc] = (ROOT / doc).read_bytes()
        members = {f'{folder}/{k}': v for k, v in files.items()}
        yield stem + '.zip', preview.zip_bytes(members)
        if key == 'tern':
            yield stem + '.tar.gz', preview.tar_gz_bytes(members)

    version, members = preview.collect_files()
    stem = versioned(preview.ARCHIVE_STEM, {'version': version})
    yield stem + '.zip', preview.zip_bytes(members)
    yield stem + '.tar.gz', preview.tar_gz_bytes(members)
    meta = json.loads((ROOT / 'vscode/package.json').read_bytes())
    yield versioned('meryu-vscode', meta) + '.vsix', (ROOT / 'vscode/meryu.vsix').read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    output = parser.parse_args().output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error('Use an empty output directory')
    build.main()
    sums = []
    for name, data in archives():
        (output / name).write_bytes(data)
        sums.append(f'{hashlib.sha256(data).hexdigest()}  {name}\n')
    (output / 'SHA256SUMS').write_bytes(''.join(sorted(sums)).encode())
    print(output)


if __name__ == '__main__':
    main()
