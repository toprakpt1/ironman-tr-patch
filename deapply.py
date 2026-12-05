#!/usr/bin/env python3
"""Restore the original English text by reversing translations.json.

Translation values are mapped back to their English source, so this works even
if the *.win.orig backups are missing or stale.

  python3 deapply.py               # all worlds
  python3 deapply.py --worlds gamemenu,lvloader

File size and all offsets stay unchanged.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winfmt import read_strings, patch, sanitize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IRONMAN = os.path.join(ROOT, 'ironman')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--worlds')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    translations = json.load(open(os.path.join(HERE, 'translations.json'), encoding='utf-8'))
    reverse = {}
    for english, turkish in translations.items():
        if turkish == english:
            continue
        # apply.py writes the sanitized form, so map that back to English
        reverse.setdefault(sanitize(turkish), english)

    worlds = set(args.worlds.split(',')) if args.worlds else None
    total = 0
    for name in sorted(os.listdir(IRONMAN)):
        d = os.path.join(IRONMAN, name, 'en')
        if not os.path.isdir(d) or (worlds and name not in worlds):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.win'):
                continue
            path = os.path.join(d, fn)
            if os.path.exists(path + '.orig'):
                # uninstall.sh already restored the exact original file
                continue
            buf, records = read_strings(path)
            stats = {'patched': 0}
            patch(buf, records, reverse, stats)
            total += stats['patched']
            if not args.dry_run and stats['patched']:
                with open(path, 'wb') as fh:
                    fh.write(buf)
    print(f'Restored {total} strings to English' + (' (dry run)' if args.dry_run else ''))


if __name__ == '__main__':
    main()
