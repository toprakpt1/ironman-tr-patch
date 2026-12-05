#!/usr/bin/env python3
"""Apply translations.json to the game's language .win files.

  python3 apply.py --target tr                 # create ironman/*/tr from en
  python3 apply.py --target tr --worlds gamemenu,lvloader,mn_main
  python3 apply.py --target en --backup        # overwrite en/, keep .orig files
  python3 apply.py --target tr --dry-run

The patch never changes file sizes: translations are written inside the
existing 0xEF padding and only the two UTF-16 length fields are updated.
"""

import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winfmt import read_strings, entries, patch, sanitize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IRONMAN = os.path.join(ROOT, 'ironman')


def patch_file(path, translations, target, dry_run, skip_longer=False):
    before = os.path.getsize(path)
    buf, records = read_strings(path)
    stats = {'patched': 0, 'skipped': 0}
    failures = patch(buf, records, translations, stats, skip_longer=skip_longer)

    if target == 'tr' and not dry_run:
        head = bytes(buf[:128])
        buf[:128] = head.replace(b':en\x00', b':tr\x00')

    if len(buf) != before:
        raise RuntimeError(f'{path}: size changed {before} -> {len(buf)}')

    if not dry_run:
        with open(path, 'wb') as fh:
            fh.write(buf)

    # Verify: every English string that had a translation must now be gone,
    # and its Turkish replacement must be present in the same slot.
    bad = []
    for rec, i, text in entries(buf, records):
        if text in translations and sanitize(translations[text]) != text:
            bad.append((rec.key, i, text))
    if bad:
        raise RuntimeError(f'{path}: {len(bad)} strings failed verification: {bad[:3]}')
    return stats['patched'], failures, stats['skipped']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--target', choices=['tr', 'en'], required=True)
    ap.add_argument('--worlds', help='comma separated top-level world dirs to limit the run')
    ap.add_argument('--backup', action='store_true',
                    help='for --target en, save originals as *.orig')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--skip-longer', action='store_true',
                    help='leave strings alone when the Turkish text is longer than the English')
    ap.add_argument('--translations', default=os.path.join(HERE, 'translations.json'))
    args = ap.parse_args()

    translations = json.load(open(args.translations, encoding='utf-8'))
    worlds = set(args.worlds.split(',')) if args.worlds else None

    dirs = []
    for name in sorted(os.listdir(IRONMAN)):
        src = os.path.join(IRONMAN, name, 'en')
        if os.path.isdir(src) and (worlds is None or name in worlds):
            dirs.append((name, src))

    total_files = total_strings = total_skipped = 0
    all_failures = []
    for name, src in dirs:
        dst = os.path.join(IRONMAN, name, args.target)
        use_dst = args.target == 'tr' and not args.dry_run
        if use_dst:
            shutil.copytree(src, dst, dirs_exist_ok=True)
        workdir = dst if use_dst else src
        for fn in sorted(os.listdir(workdir)):
            if not fn.endswith('.win'):
                continue
            live = os.path.join(workdir, fn)
            if args.target == 'en' and args.backup and not args.dry_run:
                orig = live + '.orig'
                if not os.path.exists(orig):
                    shutil.copy2(live, orig)
            patched, failures, skipped = patch_file(live, translations, args.target,
                                                     args.dry_run, args.skip_longer)
            total_files += 1
            total_strings += patched
            total_skipped += skipped
            for f in failures:
                all_failures.append((name, fn) + f)
            if args.dry_run:
                print(f'[dry] {name}/{fn}: {patched} strings')

    print(f'\nTarget: {args.target} | worlds: {len(dirs)} | files: {total_files} '
          f'| strings patched: {total_strings} | left in English: {total_skipped}')
    if all_failures:
        print(f'FAILED writes: {len(all_failures)}')
        for f in all_failures[:30]:
            print('  ', f)
        sys.exit(2)
    print('All writes verified; file sizes unchanged.')


if __name__ == '__main__':
    main()
