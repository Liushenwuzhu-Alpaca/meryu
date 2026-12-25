"""Check release contents and copy installs without touching any host profile."""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

from build import ROOT, run
from bundles import content
from install import config_dir, link_tern
from package_preview import collect_files


def check_archives(output):
    sums = (output / 'SHA256SUMS').read_text(encoding='ascii').splitlines()
    assert len(sums) == 9
    for row in sums:
        digest, name = row.split('  ')
        path = output / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
        if name.endswith('.tar.gz'):
            with tarfile.open(path) as tar, zipfile.ZipFile(output / (name[:-7] + '.zip')) as z:
                assert sorted(tar.getnames()) == sorted(z.namelist())
                for member in tar.getmembers():
                    assert member.isfile() and tar.extractfile(member).read() == z.read(member.name)
            continue
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            if path.suffix == '.vsix':
                manifest = json.loads(z.read('extension/package.json'))
                for theme in manifest['contributes']['themes']:
                    json.loads(z.read('extension/' + Path(theme['path']).as_posix()))
                continue
            folder = z.namelist()[0].split('/')[0]
            if folder == 'tern-preview':
                expected = collect_files()[1]
            else:
                files = content('antigravity' if folder == 'meryu' else folder)
                for doc in ('LICENSE', 'NOTICE'):
                    files[doc] = (ROOT / doc).read_bytes()
                expected = {f'{folder}/{k}': v for k, v in files.items()}
            assert sorted(z.namelist()) == sorted(expected)
            for key, data in expected.items():
                assert z.read(key) == data


def check_installs(temp):
    for flag, env, key in [('skill', 'AGY_SKILL_DIR', 'meryu-aesthetic'),
                           ('antigravity', 'AGY_PLUGIN_DIR', 'antigravity')]:
        dest = temp / key
        dest.mkdir()
        (dest / 'local').write_bytes(b'keep')
        with patch.dict(os.environ, {env: str(dest)}):
            for _ in range(2):
                run('scripts/install.py', '--' + flag)
        assert (dest / 'local').read_bytes() == b'keep'
        for rel, data in content(key).items():
            assert (dest / rel).read_bytes() == data

    with patch.dict(os.environ, {'TERN_CONFIG_DIR': str(temp)}), patch.object(subprocess, 'run') as cli:
        assert config_dir() == temp
        (temp / 'plugins').mkdir()
        for preview, suffix in [(False, ''), (True, '-preview')]:
            src = str(ROOT / ('tern' + suffix))
            link_tern(preview)
            cli.assert_called_with(['tern', 'plugin', 'link', src], check=True)
            name = 'meryu' + suffix
            (temp / 'plugins' / (name + '.path')).write_text(src + '\n', encoding='utf8')
            link_tern(preview)
            cli.assert_called_with(['tern', 'plugin', 'reload', name], check=True)


if __name__ == '__main__':
    check_archives(Path(sys.argv[1]))
    with tempfile.TemporaryDirectory(prefix='Meryu 安装 ') as temp:
        check_installs(Path(temp))
