#!/usr/bin/env python3
import sys, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from collections import Counter

with open('data/preguntas.json', encoding='utf-8') as f:
    qs = json.load(f)

print(f'Total: {len(qs)} questions')
for q in qs[-5:]:
    print(f'  Q{q["id"]}: d={q["d"]} c={q["c"]} | {q["q"][:60]}')

domains = Counter(q['d'] for q in qs)
print('Domain distribution:', dict(sorted(domains.items())))

# Validate structure
errors = []
for q in qs:
    if 'q' not in q or 'opts' not in q or 'c' not in q or 'exp' not in q or 'd' not in q or 'id' not in q:
        errors.append(f'Q{q.get("id","?")} missing fields')
    elif len(q['opts']) != 4:
        errors.append(f'Q{q["id"]} has {len(q["opts"])} opts')
    elif not (0 <= q['c'] <= 3):
        errors.append(f'Q{q["id"]} invalid c={q["c"]}')
if errors:
    print('ERRORS:', errors)
else:
    print('All questions valid!')
