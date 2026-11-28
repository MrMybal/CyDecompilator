"""Build Linux x64 CyInstaller packages from the application and verified tools."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import tarfile
import tempfile
import zipfile

from build_windows import APP, ROOT, digest, git, run, source_files


PYTHON_SHA256 = '17c4978a36c496dc53c08899ef8dad1ad2734f6325f08d6033a1e66419e0af26'
CYINSTALLER_SHA256 = '139e5720dc2ce44e4664db1a3dc7f549908bbeb104bcd263be435118ae92edd6'


def runtime_member(member, destination):
    # CyInstaller requires case-unique paths. Use the host's terminfo database.
    if member.name == 'python/share/terminfo' or member.name.startswith('python/share/terminfo/'):
        return None
    return tarfile.data_filter(member, destination)


def prepare_python(stage, archive):
    home = stage / 'runtime/python'
    home.parent.mkdir(parents=True)
    with tarfile.open(archive, 'r:gz') as bundle:
        bundle.extractall(home.parent, filter=runtime_member)
    for path in list(home.rglob('*')):
        if path.is_symlink():
            target = path.resolve(strict=True)
            if not target.is_relative_to(home) or not target.is_file():
                raise ValueError(f'Unexpected runtime link: {path}')
            path.unlink()
            shutil.copy2(target, path)
    # Use the shared dependency versions with platform-specific Linux wheels.
    requirements = (APP / 'packaging/windows-requirements.lock').read_text('utf-8').splitlines()
    versions = [line.split()[0] for line in requirements if '==' in line
                and not line.lstrip().startswith(('#', 'pywin32=='))]
    python = home / 'bin/python'
    run([python, '-I', '-m', 'pip', 'install', '--no-cache-dir', '--no-compile', '--only-binary=:all:', *versions])
    run([python, '-I', '-m', 'pip', 'check'])
    return python


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python-runtime', required=True, type=Path)
    parser.add_argument('--cyinstaller-engine', required=True, type=Path)
    parser.add_argument('--sdk-output', required=True, type=Path)
    parser.add_argument('--allow-working-tree', action='store_true')
    args = parser.parse_args()
    if sys.platform != 'linux' or platform.machine() != 'x86_64':
        parser.error('Run this build on Linux x64.')
    if digest(args.python_runtime) != PYTHON_SHA256 or digest(args.cyinstaller_engine) != CYINSTALLER_SHA256:
        raise ValueError('The Python or CyInstaller archive has an unexpected SHA-256.')
    dirty = bool(git('status', '--porcelain', '--untracked-files=no'))
    if dirty and not args.allow_working_tree:
        parser.error('Commit the package sources before creating a release.')
    sys.path.insert(0, str(APP))
    from scripts import build_documentation
    build_documentation.check_current()
    version = json.loads((APP / 'CyTool.json').read_text('utf-8'))['version']
    sdk = json.loads((args.sdk_output / 'build.json').read_text('utf-8'))
    expected = json.loads((APP / 'native/cymcpsdk-source.json').read_text('utf-8'))
    if sdk['revision'] != expected['revision']:
        raise ValueError('The Linux native SDK revision does not match the application pin.')
    output_root = ROOT / ('runtime/build/linux-cyinstaller-candidate' if dirty else 'dist/cyinstaller')
    output = output_root / version / 'linux-x64'
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='cydecompilator-linux-') as work:
        work = Path(work)
        stage = work / 'payload'
        for name in source_files(args.allow_working_tree):
            source = ROOT / name
            if source.is_symlink() or not source.resolve().is_relative_to(ROOT):
                raise ValueError(f'Refusing linked source input: {source}')
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        launcher = stage / 'CyDecompilator.sh'
        launcher.write_text((ROOT / launcher.name).read_text('utf-8'), encoding='utf-8', newline='\n')
        launcher.chmod(0o755)
        native = stage / 'app/native/bin'
        native.mkdir(exist_ok=True, parents=True)
        for name in ('libcydec_mcp.so', 'build.json'):
            shutil.copy2(args.sdk_output / name, native / name)
        python = prepare_python(stage, args.python_runtime)
        env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        run([python, '-c', 'import imgui_bundle, capstone, psutil'], env=env)
        engine = work / 'engine'
        engine.mkdir()
        with zipfile.ZipFile(args.cyinstaller_engine) as archive:
            for name in ('cyinstall', 'cyinstall-ui'):
                path = engine / name
                path.write_bytes(archive.read(name))
                path.chmod(0o755)
        cli = engine / 'cyinstall'
        manifest = ROOT / '.cyinstaller/cyinstaller.json'
        run([cli, 'manifest', 'validate', manifest])
        run([cli, 'release', '--manifest', manifest, '--changelog', ROOT / 'CHANGELOG.md',
             '--app-dir', stage, '--version', version, '--platform', 'linux-x64', '--out', output])
    print(output)


if __name__ == '__main__':
    main()
