#!/usr/bin/env python3
"""
EN: Restores the latest backup into a temporary volume and verifies recall.
    Starts a separate API on loopback port 18888 and removes its temporary
    container and volume afterward. Leaves the main data volume unchanged.

RU: Восстанавливает последнюю копию во временный том и проверяет recall.
    Запускает отдельный API на loopback-порту 18888, затем удаляет свои
    временные контейнер и том. Основной том данных не изменяется.
"""
from pathlib import Path
import subprocess
import time
import urllib.request

root = Path(__file__).resolve().parents[2]
image = 'images.hindsight.ai/hindsight@sha256:173c2d5c0960995231f722bcb93ac66a73b22ddf3fd97ba797538e49b9f022c4'
archive = max((root/'backups').glob('hindsight-*.tgz'), key=lambda p:p.stat().st_mtime)
stamp = str(time.time_ns())
volume = 'engineer-mind-restore-' + stamp
container = 'engineer-mind-restore-' + stamp

def run(*args, **kw):
    return subprocess.run(args, check=True, **kw)

run('docker', 'volume', 'create', volume)
try:
    run('docker', 'run', '--rm', '--user', '0', '--entrypoint', '/bin/sh',
        '-v', volume + ':/target', '-v', str(archive.parent) + ':/backup:ro', image,
        '-c', 'tar xzf "/backup/$1" -C /target', 'sh', archive.name)
    run('docker', 'run', '-d', '--name', container, '-p', '127.0.0.1:18888:8888',
        '-e', 'HINDSIGHT_API_LLM_PROVIDER=chatgpt',
        '-e', 'HINDSIGHT_API_LLM_MODEL=gpt-6-luna',
        '-e', 'HINDSIGHT_API_LLM_CHATGPT_HOME=/home/hindsight/.hindsight/chatgpt',
        '-v', 'engineer-mind-memory_chatgpt-auth:/home/hindsight/.hindsight/chatgpt',
        '-v', volume + ':/home/hindsight/.pg0',
        '-v', 'engineer-mind-memory_models:/home/hindsight/.cache', image)
    ready = False
    for _ in range(60):
        try:
            with urllib.request.urlopen('http://127.0.0.1:18888/health', timeout=2) as res:
                print(res.read().decode(), flush=True)
            ready = True
            break
        except Exception:
            time.sleep(2)
    if not ready:
        run('docker', 'logs', '--tail', '30', container)
        raise RuntimeError('Restored API not ready')
    run('python3', str(root/'infra/hindsight/check_memory.py'), 'recall', 'http://127.0.0.1:18888', cwd=root)
    print('RESTORE PASS:', archive.name, flush=True)
finally:
    subprocess.run(['docker', 'rm', '-f', container], check=False)
    subprocess.run(['docker', 'volume', 'rm', volume], check=False)
