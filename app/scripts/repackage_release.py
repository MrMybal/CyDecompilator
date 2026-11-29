"""Repackage verified release payloads locally, preserving every application binary.

Only the README files and generated offline documentation are refreshed. Run the
Linux target in an existing WSL distribution; this script never builds the app,
publishes assets, changes an installation or invokes GitHub Actions.
"""
import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ENGINE_HASHES = {
    'win-x64': 'd7101dea81fcc572ceb12033638ec3a2367d02dc5f28fe80424b25193e2ae43d',
    'linux-x64': '139e5720dc2ce44e4664db1a3dc7f549908bbeb104bcd263be435118ae92edd6',
}


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def document(name):
    return name in ('README.md', 'README.fr.md') or name.startswith('app/Documentation/')


def validate_policy(current, previous):
    if current['app']['id'] != 'cy.tool.decompilator' or current['app']['name'] != 'CyDecompilator':
        raise ValueError('Preserve the application identity and its real product name.')
    if current['install'].get('allow_custom_dir') is not True:
        raise ValueError('Custom installation directories must remain enabled.')
    for value in current['install'].get('default_dir', {}).values():
        if value.replace('\\', '/').rstrip('/').split('/')[-1] not in ('{app.name}', 'CyDecompilator'):
            raise ValueError('The final default directory must use the real application name.')
    for shortcut in current.get('integration', {}).get('shortcuts', []):
        if shortcut['name'] != 'CyDecompilator':
            raise ValueError('Shortcuts must use the real application name.')
    # These are the only manifest changes permitted during a packaging correction.
    def stable_fields(value):
        value = copy.deepcopy(value)
        value['app'].pop('name', None)
        for field in ('default_dir', 'allow_custom_dir'):
            value['install'].pop(field, None)
        for shortcut in value.get('integration', {}).get('shortcuts', []):
            shortcut.pop('name', None)
        return value
    if stable_fields(current) != stable_fields(previous):
        raise ValueError('Repackaging must preserve trust, scope, data paths and application settings.')


def extract(archive, destination):
    with zipfile.ZipFile(io.BytesIO(Path(archive).read_bytes())) as bundle:
        seen = set()
        for item in bundle.infolist():
            path = PurePosixPath(item.filename)
            mode = item.external_attr >> 16
            if (path.is_absolute() or '..' in path.parts or '\\' in item.filename
                    or any(':' in p for p in path.parts) or stat.S_ISLNK(mode)
                    or item.filename.casefold() in seen):
                raise ValueError('Unsafe or duplicate archive member: ' + item.filename)
            seen.add(item.filename.casefold())
            target = destination.joinpath(*path.parts)
            if not target.resolve().is_relative_to(destination.resolve()):
                raise ValueError('Archive member escaped the destination.')
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(item) as incoming, target.open('wb') as outgoing:
                shutil.copyfileobj(incoming, outgoing)
            if os.name != 'nt':
                target.chmod(0o755 if mode & 0o111 else 0o644)


def fingerprints(folder):
    return {p.relative_to(folder).as_posix(): digest(p)
            for p in folder.rglob('*') if p.is_file() and not document(p.relative_to(folder).as_posix())}


def archive_fingerprints(archive):
    with zipfile.ZipFile(io.BytesIO(Path(archive).read_bytes())) as bundle:
        return {item.filename: hashlib.sha256(bundle.read(item)).hexdigest()
                for item in bundle.infolist() if not item.is_dir() and not document(item.filename)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release-dir', type=Path, required=True,
                        help='Complete original release, verified against GitHub asset digests')
    parser.add_argument('--payload-sha256', required=True, help='Payload digest obtained from the published release')
    parser.add_argument('--platform', choices=ENGINE_HASHES, required=True)
    parser.add_argument('--out', type=Path, required=True, help='New, unused platform output directory')
    args = parser.parse_args()
    expected_platform = 'win-x64' if os.name == 'nt' else 'linux-x64'
    if args.platform != expected_platform:
        parser.error('Run each target on its own operating system (use existing WSL for Linux).')
    original = args.release_dir.resolve()
    output = args.out.resolve()
    if output.exists() or output == original or output.is_relative_to(original):
        parser.error('Use a new output directory outside the original release.')
    update = json.loads((original / 'update.json').read_text('utf-8'))
    manifest = ROOT / '.cyinstaller/cyinstaller.json'
    validate_policy(json.loads(manifest.read_text('utf-8')),
                    json.loads((original / 'cyinstaller.json').read_text('utf-8')))
    version = update['version']
    if update['app_id'] != 'cy.tool.decompilator':
        raise ValueError('Unexpected release identity.')
    assets = update['assets'][args.platform]
    payload = original / assets['payload']['file']
    engine_archive = original / assets['engine']['file']
    if (digest(payload) != args.payload_sha256 or args.payload_sha256 != assets['payload']['sha256']
            or payload.stat().st_size != assets['payload']['size']):
        raise ValueError('The original payload does not match the published release.')
    if digest(engine_archive) != ENGINE_HASHES[args.platform] or digest(engine_archive) != assets['engine']['sha256']:
        raise ValueError('The CyInstaller engine does not match the verified release.')
    output.parent.mkdir(parents=True, exist_ok=True)
    # Keep WSL's thousands of runtime files on its native filesystem. Only the
    # completed archives cross the Windows mount.
    with tempfile.TemporaryDirectory(prefix='cydec-repackage-', dir=output.parent if os.name == 'nt' else None) as temporary:
        temporary = Path(temporary)
        stage, engine = temporary / 'payload', temporary / 'engine'
        extract(payload, stage)
        extract(engine_archive, engine)
        if (stage / '_cyinstall').exists() or (stage / 'data').exists():
            raise ValueError('Use the unmodified application payload, without user data or engine state.')
        if json.loads((stage / 'app/CyTool.json').read_text('utf-8'))['version'] != version:
            raise ValueError('Application and release versions differ.')
        before = archive_fingerprints(payload)
        for name in ('README.md', 'README.fr.md'):
            shutil.copy2(ROOT / name, stage / name)
        documentation = stage / 'app/Documentation'
        if documentation.is_symlink() or not documentation.resolve().is_relative_to(stage.resolve()):
            raise ValueError('Documentation escaped the isolated payload.')
        shutil.rmtree(documentation)
        shutil.copytree(ROOT / 'app/Documentation', documentation)
        cli = engine / ('cyinstall.exe' if os.name == 'nt' else 'cyinstall')
        subprocess.run([str(cli), 'manifest', 'validate', str(manifest)], check=True)
        prepared = temporary / 'release'
        subprocess.run([str(cli), 'release', '--manifest', str(manifest),
                        '--changelog', str(ROOT / 'CHANGELOG.md'), '--app-dir', str(stage),
                        '--version', version, '--platform', args.platform, '--out', str(prepared)], check=True)
        generated = json.loads((prepared / 'update.json').read_text('utf-8'))
        after = archive_fingerprints(prepared / generated['assets'][args.platform]['payload']['file'])
        if after != before:
            raise ValueError('Repackaged application files differ from the original release.')
        shutil.copytree(prepared, output)
        report = {'version': version, 'platform': args.platform, 'originalPayloadSha256': args.payload_sha256,
                  'preservedFiles': before, 'manifest': json.loads(manifest.read_text('utf-8')),
                  'assets': {p.name: digest(p) for p in output.iterdir() if p.is_file()}}
        output.with_name(output.name + '-repackage.json').write_text(
            json.dumps(report, indent=2) + '\n', encoding='utf-8')
        print(f'{args.platform}: preserved {len(before)} application/runtime files; version {version}.')


if __name__ == '__main__':
    main()
