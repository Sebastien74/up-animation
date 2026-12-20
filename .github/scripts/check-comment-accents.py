"""Comments are written in English: flags any comment line holding an accented letter.

Displayed wordings stay in French. Copies of Bootstrap and assets/lib are third-party.
Usage: python .github/scripts/check-comment-accents.py   (exit 1 and one line per hit when it fails)
"""
import os
import re
import sys

ROOTS = ['src', 'config', 'templates', 'assets', 'webpack.config.js']
SKIP = ('assets/lib/', '/bootstrap/')
EXTENSIONS = ('.php', '.twig', '.js', '.scss', '.yaml', '.yml')
ACCENT = re.compile('[À-ſ]')
LEAD = re.compile(r'^\s*(//|/\*|\*|<!--|\{#)')
HASH = re.compile(r'^\s*#')
INLINE = re.compile(r'\S\s+//\s')


def files():
    for root in ROOTS:
        if os.path.isfile(root):
            yield root
            continue
        for directory, _, names in os.walk(root):
            for name in names:
                path = os.path.join(directory, name).replace(os.sep, '/')
                if path.endswith(EXTENSIONS) and not any(s in path for s in SKIP):
                    yield path


hits = []
for path in files():
    twig = path.endswith('.twig')
    with open(path, encoding='utf-8', errors='replace') as handle:
        for number, line in enumerate(handle, 1):
            if not ACCENT.search(line):
                continue
            if LEAD.match(line) or (not twig and HASH.match(line)) or INLINE.search(line.split('://')[-1]):
                hits.append(f'{path}:{number}: {line.strip()[:160]}')

sys.stdout.reconfigure(encoding='utf-8')
print('\n'.join(hits))
print(f'{len(hits)} commentaire(s) accentue(s).')
sys.exit(1 if hits else 0)
