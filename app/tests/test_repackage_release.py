"""Repackaging preserves release trust and refuses unsafe input archives."""
import copy
import importlib.util
import json
from pathlib import Path
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('repackage_release', ROOT / 'app/scripts/repackage_release.py')
repackage = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(repackage)


def test_correction_preserves_installed_identity_trust_and_data():
    current = json.loads((ROOT / '.cyinstaller/cyinstaller.json').read_text('utf-8'))
    previous = copy.deepcopy(current)
    previous['install']['default_dir'] = {'user': '{programs}/CyDecompilator-CyInstaller'}
    repackage.validate_policy(current, previous)
    for section, field, value in [('signing', 'mode', 'ed25519'), ('app', 'publisher', 'Other'),
                                  ('portable', 'data', 'other-data'), ('install', 'scopes', ['machine'])]:
        changed = copy.deepcopy(current)
        changed[section][field] = value
        with pytest.raises(ValueError, match='preserve trust'):
            repackage.validate_policy(changed, previous)


@pytest.mark.parametrize('name', ['../outside', '/outside', 'C:/outside', 'folder\\..\\..\\outside'])
def test_release_extraction_rejects_escaping_paths(tmp_path, name):
    archive = tmp_path / 'unsafe.zip'
    with zipfile.ZipFile(archive, 'w') as bundle:
        entry = zipfile.ZipInfo('member')
        entry.filename = name
        bundle.writestr(entry, 'untrusted')
    with pytest.raises(ValueError, match='Unsafe'):
        repackage.extract(archive, tmp_path / 'payload')
    assert not (tmp_path / 'outside').exists()


def test_fingerprints_detect_binary_changes_but_allow_manual_refresh(tmp_path):
    (tmp_path / 'app/Documentation').mkdir(parents=True)
    binary = tmp_path / 'CyDecompilator.exe'
    binary.write_bytes(b'validated executable')
    manual = tmp_path / 'app/Documentation/index.html'
    manual.write_text('old manual')
    before = repackage.fingerprints(tmp_path)
    manual.write_text('updated manual')
    assert repackage.fingerprints(tmp_path) == before
    binary.write_bytes(b'changed executable')
    assert repackage.fingerprints(tmp_path) != before


def test_archive_comparison_preserves_binary_content(tmp_path):
    archive = tmp_path / 'payload.zip'
    def package(binary, manual):
        with zipfile.ZipFile(archive, 'w') as bundle:
            bundle.writestr('CyDecompilator.exe', binary)
            bundle.writestr('app/Documentation/Documentation.html', manual)
    package(b'validated executable', 'old manual')
    before = repackage.archive_fingerprints(archive)
    package(b'validated executable', 'updated manual')
    assert repackage.archive_fingerprints(archive) == before
    package(b'changed executable', 'updated manual')
    assert repackage.archive_fingerprints(archive) != before
