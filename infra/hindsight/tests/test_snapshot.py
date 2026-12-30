"""
EN: Tests snapshot integrity and refusal to overwrite an existing copy.
RU: Проверяет целостность снимков и запрет перезаписи существующей копии.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location('memory', Path(__file__).resolve().parents[1] / 'memory.py')
memory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(memory)

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name) / 'snapshot'
        self.folder.mkdir()
        with zipfile.ZipFile(self.folder / 'bank.zip', 'w') as archive:
            archive.writestr('manifest.json', json.dumps({'source_bank_id': 'engineer-mind'}))
        self.write_manifest()

    def write_manifest(self):
        data = {'bank': 'engineer-mind', 'sha256': hashlib.sha256((self.folder / 'bank.zip').read_bytes()).hexdigest()}
        (self.folder / 'manifest.json').write_text(json.dumps(data))

    def test_tampering_is_rejected(self):
        memory.validate(self.folder)
        with (self.folder / 'bank.zip').open('ab') as archive:
            archive.write(b'changed')
        with self.assertRaises(ValueError): memory.validate(self.folder)

    def test_wrong_bank_is_rejected(self):
        with zipfile.ZipFile(self.folder / 'bank.zip', 'w') as archive:
            archive.writestr('manifest.json', json.dumps({'source_bank_id': 'another-project'}))
        self.write_manifest()
        with self.assertRaises(ValueError): memory.validate(self.folder)

    def test_copy_preserves_integrity_and_refuses_overwrite(self):
        target = Path(self.directory.name) / 'copies'
        memory.copy_snapshot(self.folder, target)
        memory.validate(target / self.folder.name)
        with self.assertRaises(FileExistsError): memory.copy_snapshot(self.folder, target)

if __name__ == '__main__': unittest.main()
