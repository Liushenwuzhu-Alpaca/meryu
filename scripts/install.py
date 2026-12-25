"""Install from a checkout. No host configuration or theme preference is edited."""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from build import ROOT, run


def config_dir():
    if custom := os.getenv('TERN_CONFIG_DIR'):
        return Path(custom)
    if sys.platform == 'darwin':
        return Path.home() / 'Library/Application Support/Tern'
    if os.name == 'nt':
        return Path(os.environ['APPDATA']) / 'Tern'
    return Path(os.getenv('XDG_CONFIG_HOME') or Path.home() / '.config') / 'tern'


def link_tern(preview):
    name = 'meryu-preview' if preview else 'meryu'
    src = ROOT / ('tern-preview' if preview else 'tern')
    marker = config_dir() / 'plugins' / (name + '.path')
    if marker.is_file():
        current = Path(marker.read_text(encoding='utf8').rstrip('\r\n'))
        if current.resolve() == src:
            subprocess.run(['tern', 'plugin', 'reload', name], check=True)
            return
        subprocess.run(['tern', 'plugin', 'unlink', name], check=True)
    subprocess.run(['tern', 'plugin', 'link', str(src)], check=True)


def copy_target(skill):
    from bundles import content
    key = 'AGY_SKILL_DIR' if skill else 'AGY_PLUGIN_DIR'
    default = 'skills/meryu-aesthetic' if skill else 'plugins/meryu'
    dest = Path(os.getenv(key) or Path.home() / '.gemini/config' / default).resolve()
    if dest == ROOT or dest in ROOT.parents or ROOT in dest.parents:
        raise SystemExit(f'Choose a separate installation directory: {dest}')
    for rel, data in content('meryu-aesthetic' if skill else 'antigravity').items():
        path = dest / rel
        if path.resolve() != path or path.is_symlink():
            raise SystemExit(f'Unexpected link: {path}')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for mode in ('all', 'antigravity', 'tern', 'tern-preview', 'skill', 'vscode'):
        group.add_argument('--' + mode, dest='mode', action='store_const', const=mode)
    mode = parser.parse_args().mode or 'all'
    if mode in ('all', 'tern', 'tern-preview') and not shutil.which('tern'):
        parser.error('tern not found')
    if mode in ('all', 'antigravity'):
        copy_target(False)
    if mode in ('all', 'tern', 'tern-preview'):
        link_tern(mode == 'tern-preview')
    if mode in ('all', 'skill'):
        copy_target(True)
    if mode in ('all', 'vscode'):
        cli = shutil.which(os.getenv('VSCODE_CLI') or 'code')
        if not cli:
            if mode == 'all':
                print('Skipping VS Code: CLI not found')
                return
            parser.error('VS Code CLI not found')
        run('vscode/scripts/package.py')
        subprocess.run([cli, '--install-extension', str(ROOT / 'vscode/meryu.vsix'), '--force'], check=True)


if __name__ == '__main__':
    main()
