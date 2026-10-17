"""Candidates cannot publish installed provenance before a successful replacement."""
from contextlib import contextmanager
import importlib.util
import json
from pathlib import Path
import plistlib
import shlex
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path.home() / 'Apps/chapter/engine'))
sys.path.insert(0, str(Path.home() / 'Dev/tools/dev/lib/tools/macapp/ios'))
import app_sop
import sim_lane


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / filename)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


builder = module('hydromac_local_builder', 'build-local.py')
installer = module('hydromac_local_installer', 'install-local.py')


def bundle(path, build):
    binary = path / 'Contents/MacOS/HydroMac'
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_bytes(('binary-' + str(build)).encode())
    resource = path / 'Contents/Resources/bin/hydromac'
    resource.parent.mkdir(parents=True)
    resource.write_bytes(b'shipped CLI')
    info = dict(CFBundleIdentifier=installer.PRODUCT, CFBundleExecutable='HydroMac',
                CFBundleVersion=str(build), CFBundleShortVersionString='1.0.1')
    (path / 'Contents/Info.plist').write_bytes(plistlib.dumps(info))


@pytest.fixture
def product(tmp_path, monkeypatch):
    source = tmp_path / 'Sources/App.swift'
    source.parent.mkdir(); source.write_text('compiled production')
    canonical = tmp_path / 'perf/build-receipt.json'
    canonical.parent.mkdir(); canonical.write_bytes(b'previous-installed-receipt\n')
    registration = dict(id='hydro-mac-oss', repo=tmp_path, bundle_id=installer.PRODUCT,
                        form='mac', sop={'source': builder.PATTERNS})
    monkeypatch.setattr(builder, 'ROOT', tmp_path)
    monkeypatch.setattr(installer, 'ROOT', tmp_path)
    monkeypatch.setattr(app_sop, 'load_apps', lambda name: [registration])
    monkeypatch.setattr(app_sop, 'git', lambda *a, **kw: '')
    return dict(root=tmp_path, source=source, canonical=canonical, registration=registration)


@pytest.fixture
def build(product, monkeypatch):
    control = dict(build_exit=0, install_exit=0)
    events, installs = [], []

    @contextmanager
    def slot(reason, wait):
        assert wait == 0
        events.append('slot-enter')
        try:
            yield
        finally:
            events.append('slot-exit')

    def compile(command, **kwargs):
        assert kwargs['cwd'] == product['root']
        words = shlex.split(command)
        assert words[:4] == ['bash', 'build.sh', '&&', sys.executable]
        stage = Path(words[-1])
        assert stage.parent == product['root'] / 'build/accept'
        assert '--sign-built' in words
        if not control['build_exit']:
            bundle(stage / builder.APP_NAME, 38)
        events.append('build')
        return subprocess.CompletedProcess(command, control['build_exit'], '', 'builder result')

    def install(argv, **kwargs):
        assert events[-1] == 'slot-exit'
        assert Path(argv[1]) == product['root'] / 'scripts/install-local.py'
        candidate = Path(argv[argv.index('--app') + 1])
        receipt = Path(argv[argv.index('--receipt') + 1])
        valid, reason = app_sop.verify_build_receipt(product['registration'], candidate, receipt)
        assert valid, reason
        installs.append(argv)
        return subprocess.CompletedProcess(argv, control['install_exit'])

    monkeypatch.setattr(sim_lane, 'BuildSlot', slot)
    monkeypatch.setattr(app_sop, 'sh', compile)
    monkeypatch.setattr(builder.subprocess, 'run', install)
    return dict(**product, control=control, events=events, installs=installs)


def test_build_only_keeps_installed_receipt_and_retains_real_candidate(build, monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['build-local.py'])
    assert builder.main() == 0
    assert build['canonical'].read_bytes() == b'previous-installed-receipt\n'
    receipts = list((build['root'] / 'build/accept').glob('local-fast-*/build-receipt.json'))
    assert len(receipts) == 1
    body = json.loads(receipts[0].read_text())
    assert body['artifact']['build'] == '38'
    assert body['source']['files']['Sources/App.swift']
    assert body['built_at'] and body['build_command_sha256']
    assert not build['installs']
    assert build['events'] == ['slot-enter', 'build', 'slot-exit']


@pytest.mark.parametrize('exit_code', [1, 75])
def test_build_failure_never_replaces_installed_receipt(build, monkeypatch, exit_code):
    build['control']['build_exit'] = exit_code
    monkeypatch.setattr(sys, 'argv', ['build-local.py', '--install'])
    assert builder.main() == exit_code
    assert build['canonical'].read_bytes() == b'previous-installed-receipt\n'
    assert not list((build['root'] / 'build/accept').glob('local-fast-*/build-receipt.json'))
    assert not build['installs']


@pytest.mark.parametrize('exit_code', [1, 75])
def test_install_failure_retains_candidate_and_installed_receipt(build, monkeypatch, exit_code):
    build['control']['install_exit'] = exit_code
    monkeypatch.setattr(sys, 'argv', ['build-local.py', '--install'])
    assert builder.main() == exit_code
    assert build['canonical'].read_bytes() == b'previous-installed-receipt\n'
    assert len(build['installs']) == 1
    assert len(list((build['root'] / 'build/accept').glob('local-fast-*/build-receipt.json'))) == 1


def test_unverified_candidate_cannot_reach_installer(build, monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['build-local.py', '--install'])
    monkeypatch.setattr(app_sop, 'verify_build_receipt', lambda *a, **kw: (False, 'unproved production'))
    with pytest.raises(ValueError, match='unproved production'):
        builder.main()
    assert not build['installs']
    assert build['canonical'].read_bytes() == b'previous-installed-receipt\n'


def test_busy_build_slot_preserves_installed_provenance(product, monkeypatch):
    @contextmanager
    def busy(*args, **kwargs):
        raise sim_lane.Busy('SDK slots occupied')
        yield
    monkeypatch.setattr(sim_lane, 'BuildSlot', busy)
    monkeypatch.setattr(sys, 'argv', ['build-local.py', '--install'])
    assert builder.main() == 75
    assert product['canonical'].read_bytes() == b'previous-installed-receipt\n'
    assert not (product['root'] / 'build/accept').exists()


@pytest.fixture
def transaction(product, monkeypatch):
    root = product['root']
    stage = root / 'build/accept/local-fast-fixture'
    candidate = stage / builder.APP_NAME
    bundle(candidate, 38)
    manifest = installer.files(candidate)
    (stage / 'files.json').write_text(json.dumps(manifest))
    receipt = stage / 'build-receipt.json'
    receipt.write_text(json.dumps(dict(schema_version=1, built_at='2026-10-17T00:00:00Z',
        build_command_sha256='a' * 64, artifact=app_sop.artifact_snapshot(candidate),
        source=app_sop.app_source_snapshot(product['registration'], builder.PATTERNS, include_files=True))))
    applications = root / 'Applications'
    destination = applications / builder.APP_NAME
    bundle(destination, 37)
    previous_files = installer.files(destination)
    monkeypatch.setattr(installer, 'APPLICATION_ROOTS', (applications,))
    monkeypatch.setattr(installer, 'TRASH', root / 'Trash')
    monkeypatch.setattr(installer, 'CLI_LINK', root / 'bin/hydromac')
    monkeypatch.setattr(installer, 'signature', lambda path: ('Developer ID Application: fixture', 'designated => fixture'))
    control = dict(cli_exit=0)

    def call(argv):
        argv = list(map(str, argv))
        if argv[0] == 'ps':
            return subprocess.CompletedProcess(argv, 0, '', '')
        if argv[0] == 'ditto':
            shutil.copytree(argv[1], argv[2], symlinks=True)
        else:
            assert argv == [str(destination / 'Contents/Resources/bin/hydromac'), '--help']
            if control['cli_exit']:
                raise subprocess.CalledProcessError(control['cli_exit'], argv)
        return subprocess.CompletedProcess(argv, 0, '', '')

    def assess(argv, **kwargs):
        assert argv[0] in ('spctl', 'xcrun')
        return subprocess.CompletedProcess(argv, 1, '', 'fixture: not notarized')

    monkeypatch.setattr(installer, 'call', call)
    monkeypatch.setattr(installer.subprocess, 'run', assess)
    monkeypatch.setattr(sys, 'argv', ['install-local.py', '--app', str(candidate), '--receipt', str(receipt)])
    return dict(**product, candidate=candidate, receipt=receipt, manifest=manifest, destination=destination,
                previous_files=previous_files, control=control)


def test_only_verified_installed_transaction_publishes_original_receipt(transaction):
    original = transaction['receipt'].read_bytes()
    installer.main()
    assert transaction['canonical'].read_bytes() == original
    assert installer.files(transaction['destination']) == transaction['manifest']
    proof = json.loads((transaction['root'] / 'build/install-product-basics-20261015/installed-proof.json').read_text())
    archived = Path(proof['receipt'])
    assert archived.is_relative_to(transaction['root'] / 'build/accept/installed-receipts')
    assert archived.read_bytes() == original and proof['receipt_sha256'] == installer.sha(archived)
    assert json.loads((archived.parent / 'files.json').read_text()) == transaction['manifest']
    assert proof['all_files_match'] and proof['build'] == '38'
    assert installer.info(Path(proof['retired_app']))['CFBundleVersion'] == '37'
    assert not proof['published'] and not proof['launched'] and not proof['processes_terminated']
    valid, reason = app_sop.verify_build_receipt(transaction['registration'], transaction['destination'], archived, code_only=True)
    assert valid, reason
    transaction['receipt'].write_bytes(b'later candidate')
    assert archived.read_bytes() == transaction['canonical'].read_bytes() == original


@pytest.mark.parametrize('change', ['changed', 'added', 'deleted', 'bundle', 'manifest'])
def test_stale_or_altered_candidate_preserves_installed_provenance(transaction, change):
    if change == 'changed':
        transaction['source'].write_text('new compiled production')
    elif change == 'added':
        transaction['source'].with_name('New.swift').write_text('new compiled file')
    elif change == 'deleted':
        transaction['source'].unlink()
    elif change == 'bundle':
        (transaction['candidate'] / 'Contents/MacOS/HydroMac').write_bytes(b'altered product')
    else:
        (transaction['candidate'].parent / 'files.json').write_text('{}')
    with pytest.raises(AssertionError):
        installer.main()
    assert transaction['canonical'].read_bytes() == b'previous-installed-receipt\n'
    assert installer.files(transaction['destination']) == transaction['previous_files']
    assert not (transaction['root'] / 'build/accept/installed-receipts').exists()


def test_failed_installed_cli_rolls_back_before_receipt_publication(transaction):
    transaction['control']['cli_exit'] = 1
    with pytest.raises(subprocess.CalledProcessError):
        installer.main()
    assert transaction['canonical'].read_bytes() == b'previous-installed-receipt\n'
    assert installer.files(transaction['destination']) == transaction['previous_files']
    assert not (transaction['root'] / 'build/accept/installed-receipts').exists()
