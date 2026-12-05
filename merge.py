#!/usr/bin/env python3
"""Merge translator chunk files into translations.json and validate them."""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winfmt import sanitize

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    return json.load(open(os.path.join(HERE, name), encoding='utf-8'))


def unescape(text):
    """Translators wrote literal backslash escapes; the game wants real chars."""
    return (text.replace('\\r\\n', '\n').replace('\\n', '\n')
            .replace('\\r', '\r').replace('\\t', '\t'))


def main():
    # worklist.txt was generated from strings_old.json; extra_ids.json covers
    # the strings found after the parser was generalised.
    base = load('strings_old.json')
    ids = {f'{i:04d}': text for i, text in enumerate(base)}
    ids.update(load('extra_ids.json'))
    capacities = load('strings.json')

    chunks = {}
    for path in sorted(glob.glob(os.path.join(HERE, 'tr_chunk_*.json'))):
        part = json.load(open(path, encoding='utf-8'))
        print(os.path.basename(path), len(part), 'entries')
        chunks.update(part)

    missing = [tid for tid in ids if tid not in chunks]
    extra = [tid for tid in chunks if tid not in ids]
    if missing:
        print('MISSING IDs:', missing[:40], '... total', len(missing))
    if extra:
        print('EXTRA IDs:', extra[:40], '... total', len(extra))

    translations = {}
    too_long = []
    placeholder_mismatch = []
    for tid, english in ids.items():
        tr = chunks.get(tid)
        if tr is None:
            continue
        cap = capacities.get(english, {}).get('min_capacity', 10**9)
        if len(tr) > cap:
            too_long.append((tid, len(tr), cap, tr[:70]))
        tr = unescape(tr)
        eph = sorted(re.findall(r'%[a-zA-Z0-9]|\^[A-Za-z_0-9]+', english))
        tph = sorted(re.findall(r'%[a-zA-Z0-9]|\^[A-Za-z_0-9]+', tr))
        if eph != tph:
            placeholder_mismatch.append((tid, eph, tph, english[:60], tr[:60]))
        translations[english] = tr

    # Strings listed in exclude.json are functional identifiers the engine
# looks up by value; keep them exactly as the original English.
    exclude_path = os.path.join(HERE, 'exclude.json')
    if os.path.exists(exclude_path):
        excluded = load('exclude.json')
        for english in excluded:
            if english in translations:
                translations[english] = english
                print('excluded:', repr(english[:70]))

    override_path = os.path.join(HERE, 'overrides.json')
    if os.path.exists(override_path):
        overrides = load('overrides.json')
        for english, turkish in overrides.items():
            if english in translations:
                translations[english] = turkish
                cap = capacities.get(english, {}).get('min_capacity', 10**9)
                if len(turkish) > cap:
                    too_long.append(('override', len(turkish), cap, turkish[:70]))
                eph = sorted(re.findall(r'%[a-zA-Z0-9]|\^[A-Za-z_0-9]+', english))
                tph = sorted(re.findall(r'%[a-zA-Z0-9]|\^[A-Za-z_0-9]+', turkish))
                if eph != tph:
                    placeholder_mismatch.append(('override', eph, tph, english[:60], turkish[:60]))

    # Font-glyph / non-text entries need no translation: keep them as-is.
    untranslated_words = []
    for english in capacities:
        if english in translations:
            continue
        if not re.search(r'[A-Za-z]', english):
            translations[english] = english
        else:
            untranslated_words.append(english)
    if untranslated_words:
        print('WARNING: untranslated text entries:', len(untranslated_words))
        for k in untranslated_words[:20]:
            print('  ', repr(k[:80]))
        sys.exit(1)

    # Fold letters the game font cannot render (ş/ğ/İ) so no value can crash
    # the renderer at runtime.
    translations = {english: sanitize(turkish)
                    for english, turkish in translations.items()}

    with open(os.path.join(HERE, 'translations.json'), 'w', encoding='utf-8') as fh:
        json.dump(translations, fh, ensure_ascii=False, indent=1)

    print('\nmerged translations:', len(translations))
    print('too long:', len(too_long))
    for row in too_long[:30]:
        print('  ', row)
    print('placeholder mismatches:', len(placeholder_mismatch))
    for row in placeholder_mismatch[:30]:
        print('  ', row)
    if missing or too_long or placeholder_mismatch:
        sys.exit(1)
    print('Validation OK')


if __name__ == '__main__':
    main()
