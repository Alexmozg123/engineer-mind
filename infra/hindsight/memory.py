#!/usr/bin/env python3
"""
EN: Exports and imports a Hindsight bank with a SHA-256 manifest.
    Archives contain project memory, never OAuth credentials. Imports refuse
    existing banks through the official CLI. Uses only the Python standard library.

RU: Экспортирует и импортирует банк Hindsight с манифестом SHA-256.
    Архив содержит память проекта, но не OAuth. Официальный CLI запрещает импорт
    поверх существующего банка. Используется только стандартная библиотека Python.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[2]
COMPOSE = ['docker', 'compose', '-f', str(ROOT / 'infra/hindsight/compose.yaml')]
BANK = 'engineer-mind'

def run(args, **kwargs):
    """
    EN: Runs an argument list without a shell; fails on nonzero exit status.
    RU: Выполняет список аргументов без shell; останавливается при ошибке.
    """
    return subprocess.run(args, check=True, **kwargs)

def digest(path):
    """
    EN: Hashes a file without loading the whole archive into memory.
    RU: Считает хеш файла, не загружая весь архив в память.
    """
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def validate(folder):
    """
    EN: Checks archive integrity and provenance before import or copying.
    RU: Проверяет целостность и метаданные архива перед импортом или копированием.
    """
    folder = folder.resolve()
    metadata = json.loads((folder / 'manifest.json').read_text())
    archive = folder / 'bank.zip'
    if metadata['bank'] != BANK or metadata['sha256'] != digest(archive):
        raise ValueError('Банк или SHA-256 не совпадает с манифестом')
    with zipfile.ZipFile(archive) as stream:
        if stream.testzip() is not None:
            raise ValueError('Повреждён ZIP')
        embedded = json.loads(stream.read('manifest.json'))
        if embedded['source_bank_id'] != BANK:
            raise ValueError('В архиве другой банк')
    return archive, metadata

def export_bank():
    """
    EN: Creates a versioned snapshot from the running service without stopping it.
    RU: Создаёт версионный снимок работающего сервиса без остановки.
    """
    os.umask(0o077)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = ROOT / 'backups' / 'portable' / (stamp + '-' + uuid.uuid4().hex[:8])
    folder.mkdir(parents=True, mode=0o700)
    container = subprocess.check_output(COMPOSE + ['ps', '-q', 'hindsight'], text=True).strip()
    if not container:
        raise RuntimeError('Сначала запустите Hindsight')
    config = json.loads(subprocess.check_output(COMPOSE + ['config', '--format', 'json'], text=True))
    temporary = '/tmp/engineer-mind-export-' + uuid.uuid4().hex + '.zip'
    try:
        run(['docker', 'exec', container, 'hindsight-admin', 'export-bank', '--bank', BANK, '--output', temporary])
        run(['docker', 'cp', container + ':' + temporary, str(folder / 'bank.zip')])
        (folder / 'bank.zip').chmod(0o600)
        with zipfile.ZipFile(folder / 'bank.zip') as stream:
            embedded = json.loads(stream.read('manifest.json'))
        metadata = {'format': 1, 'created_at': stamp, 'bank': BANK,
                    'image': config['services']['hindsight']['image'],
                    'git_commit': subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
                    'working_tree_dirty': bool(subprocess.check_output(['git', '-C', str(ROOT), 'status', '--porcelain'], text=True).strip()),
                    'sha256': digest(folder / 'bank.zip'), 'export': embedded}
        (folder / 'manifest.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n')
        validate(folder)
        print('Снимок:', folder)
        return folder
    finally:
        run(['docker', 'exec', container, 'rm', '-f', temporary])

def import_bank(folder, container=None):
    """
    EN: Imports a verified snapshot; never clears or deletes an existing bank.
    RU: Импортирует проверенный снимок; не очищает и не удаляет существующий банк.
    """
    archive, metadata = validate(folder)
    container = container or subprocess.check_output(COMPOSE + ['ps', '-q', 'hindsight'], text=True).strip()
    if not container:
        raise RuntimeError('Сначала запустите Hindsight')
    image = subprocess.check_output(['docker', 'inspect', container, '--format', '{{.Config.Image}}'], text=True).strip()
    if image != metadata['image']:
        raise ValueError('Для воспроизводимого переноса используйте образ из manifest.json')
    temporary = '/tmp/engineer-mind-import-' + uuid.uuid4().hex + '.zip'
    try:
        run(['docker', 'cp', str(archive), container + ':' + temporary])
        run(['docker', 'exec', '--user', '0', container, 'chown', '1000:1000', temporary])
        run(['docker', 'exec', container, 'hindsight-admin', 'import-bank', '--archive', temporary])
    finally:
        run(['docker', 'exec', container, 'rm', '-f', temporary])

def copy_snapshot(folder, destination):
    """
    EN: Copies a verified snapshot to an explicit destination without overwriting.
    RU: Копирует проверенный снимок в явное назначение без перезаписи.
    """
    validate(folder)
    target = destination.expanduser().resolve() / folder.name
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(folder, target)
    validate(target)
    print('Копия проверена:', target)

if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description='Переносимая память Hindsight')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('export')
    for name in ['verify', 'import', 'copy']:
        sub = commands.add_parser(name)
        sub.add_argument('snapshot', type=Path)
        if name == 'copy': sub.add_argument('destination', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'export': export_bank()
        elif args.command == 'import': import_bank(args.snapshot)
        elif args.command == 'copy': copy_snapshot(args.snapshot, args.destination)
        else:
            _, metadata = validate(args.snapshot)
            print('Архив проверен:', metadata['bank'], metadata['sha256'])
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        print('Ошибка:', error, file=sys.stderr)
        sys.exit(1)
