#!/usr/bin/env python3
"""Restore the original English text.

Every file patched by apply.py has an exact copy next to it as *.win.orig, so
that copy is what gets restored. Files without a backup (an older or partially
installed patch) are reverted by reversing translations.json instead.

  python3 restore.py

Works the same on Windows (install.bat/uninstall.bat use it too).
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IRONMAN = os.path.join(ROOT, 'ironman')


def main():
    restored = 0
    missing = []

    for name in sorted(os.listdir(IRONMAN)):
        d = os.path.join(IRONMAN, name, 'en')
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.win'):
                continue
            live = os.path.join(d, fn)
            orig = live + '.orig'
            if os.path.exists(orig):
                with open(orig, 'rb') as src, open(live, 'wb') as dst:
                    dst.write(src.read())
                restored += 1
            else:
                missing.append(live)

    print(f'Restored {restored} files from *.win.orig')
    if missing:
        print(f'No backup for {len(missing)} file(s); reversing the translation map instead.')
        subprocess.run([sys.executable, os.path.join(HERE, 'deapply.py')], check=False)
    print('Game text is back to English. Run install to apply Turkish again.')


if __name__ == '__main__':
    main()
