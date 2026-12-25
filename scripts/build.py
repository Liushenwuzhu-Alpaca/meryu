"""Build all themes and the VSIX with the current Python interpreter."""
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT):
    subprocess.run([sys.executable, '-X', 'utf8', *args], cwd=cwd, check=True)


def main():
    run('scripts/build.py', cwd=ROOT / 'antigravity')
    for svg in (ROOT / 'antigravity/assets').glob('*.svg'):
        ET.parse(svg)
    run('scripts/build.py', cwd=ROOT / 'tern')
    run('-m', 'vscode.scripts.build')
    run('vscode/scripts/package.py')


if __name__ == '__main__':
    main()
