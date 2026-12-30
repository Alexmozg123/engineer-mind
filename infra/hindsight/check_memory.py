#!/usr/bin/env python3
"""
EN: Checks retain, recall or reflect against a synthetic local-memory fact.
    Usage: python3 infra/hindsight/check_memory.py retain|recall|reflect [base_url]
    Writes raw results to the ignored .runtime/ directory.

RU: Проверяет retain, recall или reflect на синтетическом факте локальной памяти.
    Запуск: python3 infra/hindsight/check_memory.py retain|recall|reflect [base_url]
    Сохраняет исходные ответы в исключённом из Git каталоге .runtime/.
"""
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

mode = sys.argv[1]
base = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:8888'
root = base.rstrip('/') + '/v1/default/banks/engineer-mind'
if mode == 'retain':
    url = root + '/memories'
    data = {'items': [{'content': 'This is a synthetic bootstrap test, not a real user fact. The test robot Aurora-742 stores its toolbox in the cobalt workshop.',
                       'context': 'Synthetic acceptance test / Синтетическая проверка',
                       'document_id': 'phase0-canary-aurora-742',
                       'tags': ['bootstrap-canary'],
                       'metadata': {'source': 'infra/hindsight/check_memory.py', 'status': 'synthetic', 'date': '2026-12-26'}}], 'async': False}
elif mode == 'recall':
    url = root + '/memories/recall'
    data = {'query': 'Where does test robot Aurora-742 store its toolbox?', 'budget': 'low', 'max_tokens': 1024, 'tags': ['bootstrap-canary'], 'tags_match': 'all_strict'}
elif mode == 'reflect':
    url = root + '/reflect'
    data = {'query': 'Where does test robot Aurora-742 store its toolbox? Answer using stored facts only.', 'budget': 'low', 'max_tokens': 256, 'include': {'facts': {}}, 'tags': ['bootstrap-canary'], 'tags_match': 'all_strict'}
else:
    raise SystemExit('Expected retain, recall or reflect')
req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={'Content-Type': 'application/json'})
start = time.monotonic()
try:
    with urllib.request.urlopen(req, timeout=600) as response:
        result = json.load(response)
except urllib.error.HTTPError as error:
    print(error.read().decode(), file=sys.stderr)
    raise
elapsed = round(time.monotonic() - start, 2)
Path('.runtime').mkdir(exist_ok=True)
Path(f'.runtime/{mode}.json').write_text(json.dumps({'elapsed_seconds': elapsed, 'response': result}, ensure_ascii=False, indent=2))
print(json.dumps({'operation': mode, 'elapsed_seconds': elapsed, 'response': result}, ensure_ascii=False))
if mode == 'recall':
    assert any('cobalt' in item.get('text', '').lower() for item in result.get('results', [])), 'Recall did not retrieve the canary fact'
if mode == 'reflect':
    assert 'cobalt' in result.get('text', '').lower(), 'Reflect did not answer with the stored fact'
