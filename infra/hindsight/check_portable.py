#!/usr/bin/env python3
"""
EN: Tests bank migration in an empty database, comparing exported counts and recall.
    Deletes only its own temporary container and database volume, never the source.
RU: Проверяет перенос банка в пустую БД, сравнивая состав экспорта и результаты поиска.
    Удаляет только свои временные контейнер и том БД, не меняя источник.
"""
import argparse
import json
from pathlib import Path
import subprocess
import time
import urllib.request
import uuid
import zipfile
from memory import ROOT, import_bank, run, validate

parser = argparse.ArgumentParser(description='Проверка переноса в чистую БД')
parser.add_argument('snapshot', type=Path)
args = parser.parse_args()
archive, metadata = validate(args.snapshot)
name = 'engineer-mind-portable-' + uuid.uuid4().hex[:12]
volume = name + '-data'
run(['docker', 'volume', 'create', volume])
try:
    run(['docker', 'run', '-d', '--name', name, '-p', '127.0.0.1:18889:8888',
         '-e', 'HINDSIGHT_API_LLM_PROVIDER=chatgpt', '-e', 'HINDSIGHT_API_LLM_MODEL=gpt-6-luna',
         '-e', 'HINDSIGHT_API_LLM_CHATGPT_HOME=/home/hindsight/.hindsight/chatgpt',
         '-v', volume + ':/home/hindsight/.pg0',
         '-v', 'engineer-mind-memory_models:/home/hindsight/.cache',
         '-v', 'engineer-mind-memory_chatgpt-auth:/home/hindsight/.hindsight/chatgpt', metadata['image']])
    for _ in range(90):
        try:
            with urllib.request.urlopen('http://127.0.0.1:18889/health', timeout=2) as response:
                if json.load(response)['status'] == 'healthy': break
        except Exception: time.sleep(2)
    else: raise RuntimeError('Временный API не запустился')
    import_bank(args.snapshot, name)
    run(['docker', 'exec', name, 'hindsight-admin', 'export-bank', '--bank', 'engineer-mind', '--output', '/tmp/reexport.zip'])
    output = ROOT / '.runtime' / (name + '.zip')
    output.parent.mkdir(exist_ok=True)
    run(['docker', 'cp', name + ':/tmp/reexport.zip', str(output)])
    with zipfile.ZipFile(output) as stream:
        restored = json.loads(stream.read('manifest.json'))
    def texts(path):
        with zipfile.ZipFile(path) as stream:
            documents = [json.loads(stream.read(n)) for n in stream.namelist() if n.startswith('documents/') and n.endswith('.json')]
            return {'documents': sorted(d['original_text'] for d in documents),
                    'facts': sorted(f['text'] for d in documents for f in d['facts']),
                    'observations': sorted(x['text'] for x in json.loads(stream.read('observations.json')))}
    if texts(archive) != texts(output):
        raise RuntimeError('Текст документов, фактов или наблюдений изменился при переносе')
    fields = ['document_count', 'fact_count', 'observation_count', 'mental_model_count',
              'knowledge_page_count', 'directive_count', 'webhook_count']
    for key in fields:
        if metadata['export'].get(key) != restored.get(key):
            raise RuntimeError('Не совпало поле ' + key)
    for query, expected in [('Where does Aurora-742 store its toolbox?', 'cobalt'),
                             ('What is the EngineerMind migration verification marker?', 'amber-cabinet-930')]:
        request = urllib.request.Request('http://127.0.0.1:18889/v1/default/banks/engineer-mind/memories/recall',
                  data=json.dumps({'query': query, 'budget': 'low', 'max_tokens': 2048}).encode(),
                  headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(request, timeout=120) as response: result = json.load(response)
        if not any(expected in item['text'].lower() for item in result['results']):
            raise RuntimeError('Факт не найден: ' + expected)
    report = {'result': 'PASS', 'snapshot': str(args.snapshot), 'counts': {key: restored.get(key) for key in fields},
              'queries_checked': 2, 'image': metadata['image'], 'fresh_database': True,
              'new_computer_oauth': 'не проверялось; тест использует действующий OAuth-том'}
    (ROOT / '.runtime' / 'portable-check.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2))
finally:
    subprocess.run(['docker', 'rm', '-f', name], check=False)
    subprocess.run(['docker', 'volume', 'rm', volume], check=False)
