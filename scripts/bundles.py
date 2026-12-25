"""Runtime inputs shared by the installer and the release packager."""
from build import ROOT

SKILLS = ROOT / '.agents/skills'
SOURCES = {
    'tern': (ROOT / 'tern', ['plugin.toml', 'window.luau', 'crescent.svg',
                             'themes/*-meryu.json', 'themes/*-meryu-observatory.css']),
    'antigravity': (ROOT / 'antigravity', ['plugin.json', 'themes/meryu-*.json',
                                          'assets/logo.svg', 'assets/home-*.svg',
                                          'assets/chat-*.svg', 'assets/column-*.svg']),
    'meryu-aesthetic': (SKILLS / 'meryu-aesthetic', ['SKILL.md', 'design.md', 'scenarios.md',
                                                   'plates/*.png', 'plates/*.gif']),
    'stellar-light': (SKILLS / 'stellar-light', ['SKILL.md', 'references/*.md',
                                               'references/plates/*.svg', 'scripts/proof.py']),
    'art-profile': (ROOT / 'art-profile', ['AGENTS.md', 'APPEND_SYSTEM.md',
                                           'PERSONALITY.md', 'SYSTEM_TEMPLATE.md']),
}


def content(name):
    base, patterns = SOURCES[name]
    files = {}
    for pattern in patterns:
        matches = list(base.glob(pattern))
        if not matches:
            raise FileNotFoundError(base / pattern)
        for path in matches:
            if path.resolve() != path:
                raise ValueError(f'Unexpected link: {path}')
            files[path.relative_to(base).as_posix()] = path.read_bytes()
    if name == 'meryu-aesthetic':
        files['palette.json'] = (ROOT / 'palette.json').read_bytes()
    return files
