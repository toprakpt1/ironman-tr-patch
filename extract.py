#!/usr/bin/env python3
"""Extract every localisable string from the English .win files.

Usage: python3 extract.py [game_root]

Writes strings.json next to this script:
{
  "<english text>": {
      "count": N,
      "min_capacity": M,       # smallest slot the text must fit into
      "files": ["gamemenu/en/gamemenu.win", ...],
      "keys": ["IGM_PAUSE_TITLE", ...]
  }, ...
}
Also prints complex (multi-segment) records that need manual attention.
"""

import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winfmt import read_strings, entries

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = args[0] if args else os.path.dirname(HERE)
    use_originals = '--originals' in sys.argv
    ironman = os.path.join(root, 'ironman')
    data = defaultdict(lambda: {'count': 0, 'min_capacity': 10**9,
                               'files': [], 'keys': []})
    complex_records = []
    total = 0

    for dirpath, _, filenames in os.walk(ironman):
        if os.path.basename(dirpath) != 'en':
            continue
        for fn in sorted(filenames):
            if not fn.endswith('.win'):
                continue
            path = os.path.join(dirpath, fn)
            if use_originals and os.path.exists(path + '.orig'):
                path = path + '.orig'
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            if rel.endswith('.orig'):
                rel = rel[:-5]
            buf, records = read_strings(path)
            for rec, slot_index, text in entries(buf, records):
                total += 1
                info = data[text]
                info['count'] += 1
                info['min_capacity'] = min(info['min_capacity'],
                                           rec.slots[slot_index].capacity)
                if rel not in info['files']:
                    info['files'].append(rel)
                if rec.key not in info['keys']:
                    info['keys'].append(rec.key)
            for rec in records:
                if rec.count > 1:
                    complex_records.append({'file': rel, 'key': rec.key,
                                            'count': rec.count, 'offset': rec.offset})

    out = {k: dict(v) for k, v in sorted(data.items())}
    target = os.path.join(HERE, 'strings.json')
    with open(target, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, 'complex_records.json'), 'w', encoding='utf-8') as fh:
        json.dump(complex_records, fh, ensure_ascii=False, indent=1)

    print(f'Scanned English .win files under {ironman}')
    print(f'  string occurrences : {total}')
    print(f'  unique strings     : {len(out)}')
    print(f'  complex records    : {len(complex_records)}')
    caps = [v['min_capacity'] for v in out.values()]
    print(f'  capacity min/median/max: {min(caps)}/{sorted(caps)[len(caps)//2]}/{max(caps)}')
    print(f'Wrote {target}')


if __name__ == '__main__':
    main()
