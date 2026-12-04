#!/usr/bin/env python3
"""Enable or disable the TR language in engine.ini / GameLauncher.ini."""
import argparse
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BACKUP = os.path.join(HERE, 'backup')


def edit_ini(path, callback):
    with open(path, encoding='utf-8', errors='surrogateescape') as fh:
        lines = fh.read().splitlines()
    lines = callback(lines)
    with open(path, 'w', encoding='utf-8', errors='surrogateescape') as fh:
        fh.write('\n'.join(lines) + '\n')


def enable():
    os.makedirs(BACKUP, exist_ok=True)
    for name in ('engine.ini', 'GameLauncher.ini'):
        src = os.path.join(ROOT, name)
        dst = os.path.join(BACKUP, name + '.orig')
        if not os.path.exists(dst):
            shutil.copy2(src, dst)

    def engine(lines):
        out = []
        for line in lines:
            if line.startswith('DefaultLanguage'):
                out.append('DefaultLanguage = TR')
            elif line.startswith('AvailableLanguages'):
                langs = line.split('=', 1)[1].strip().split('-')
                if 'TR' not in langs:
                    langs.append('TR')
                out.append('AvailableLanguages = ' + '-'.join(langs))
            else:
                out.append(line)
        if not any(l.startswith('VideoAudioTrack_TR') for l in out):
            out.append('VideoAudioTrack_TR = 0')
        return out

    def launcher(lines):
        if any(l.strip() == '[TR]' for l in lines):
            return lines
        return lines + ['', '[TR]', 'LaunchTxt = Başlat', 'CancelTxt = Kapat']

    edit_ini(os.path.join(ROOT, 'engine.ini'), engine)
    edit_ini(os.path.join(ROOT, 'GameLauncher.ini'), launcher)
    print('TR enabled in engine.ini and GameLauncher.ini')


def disable():
    for name in ('engine.ini', 'GameLauncher.ini'):
        src = os.path.join(BACKUP, name + '.orig')
        dst = os.path.join(ROOT, name)
        if os.path.exists(src):
            shutil.copy2(src, dst)
    print('Original ini files restored')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['enable', 'disable'])
    args = ap.parse_args()
    (enable if args.action == 'enable' else disable)()
