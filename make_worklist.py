#!/usr/bin/env python3
"""Create a compact numbered worklist for translating strings.json."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, 'strings.json'), encoding='utf-8'))
with open(os.path.join(HERE, 'worklist.txt'), 'w', encoding='utf-8') as fh:
    for i, (text, info) in enumerate(data.items()):
        safe = text.replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
        fh.write(f'{i:04d}|{info["min_capacity"]}|{safe}\n')
print('wrote worklist with', len(data), 'entries')
