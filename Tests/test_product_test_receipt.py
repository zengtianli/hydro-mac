"""Test candidates must never replace provenance for the installed native UI."""
from contextlib import contextmanager
import fcntl
import importlib.util
import json
from pathlib import Path
import plistlib
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path.home() / 'Apps/chapter/engine'))
sys.path.insert(0, str(Path.home() / 'Dev/tools/dev/lib/tools/macapp/ios'))
import app_sop
import sim_lane

spec = importlib.util.spec_from_file_location('hydromac_test_product', ROOT / 'scripts/test_product.py')
producer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(producer)


@pytest.fixture
def product(tmp_path, monkeypatch):
    source = tmp_path / 'Sources/App.swift'
    source.parent.mkdir(); source.write_text('compiled production input')
    artifact = tmp_path / 'build/水利工具箱.app'
    receipt = tmp_path / 'build/accept/product-test/build-receipt.json'
    canonical = tmp_path / 'perf/build-receipt.json'
    canonical.parent.mkdir(); canonical.write_bytes(b'installed-build-37-receipt\n')
    installed = tmp_path / 'Installed.app'
    release = tmp_path / 'build/release/水利工具箱.app'

    def bundle(path, build):
        binary = path / 'Contents/MacOS/HydroMac'
        binary.parent.mkdir(parents=True, exist_ok=True)
        binary.write_bytes(('executable-' + str(build)).encode())
        info = {'CFBundleIdentifier': 'io.github.zengtianli.HydroMac', 'CFBundleExecutable': 'HydroMac',
                'CFBundleShortVersionString': '1.0.1', 'CFBundleVersion': str(build)}
        (path / 'Contents/Info.plist').write_bytes(plistlib.dumps(info))

    bundle(installed, 37); bundle(release, 37)
    product = {'id': 'hydro-mac-oss', 'repo': tmp_path, 'form': 'mac',
               'bundle_id': 'io.github.zengtianli.HydroMac', 'sop': {'source': producer.patterns}}
    events, invocations = [], []
    control = {'build_exit': 0, 'check_exit': 0, 'builds': 0}

    @contextmanager
    def slot(reason, wait):
        assert wait == 0
        events.append('slot-enter')
        try:
            yield
        finally:
            events.append('slot-exit')

    def registration(name):
        assert name == 'hydro-mac-oss'
        events.append('registry')
        return [product]

    def compile_candidate(command, **kwargs):
        assert command == 'bash build.sh'  # No release preparation or notarization.
        assert kwargs['cwd'] == tmp_path
        control['builds'] += 1
        events.append('build')
        if control['build_exit'] == 0:
            bundle(artifact, 37 + control['builds'])
        return subprocess.CompletedProcess(command, control['build_exit'], '', 'compiler result')

    def accept(argv, *, env, cwd):
        assert cwd == tmp_path
        assert 'SOP_BUILD_CURRENT' not in env and 'SOP_CODE_BINDING_SHA256' not in env
        assert env['HYDROMAC_ACCEPT_APP'] == str(artifact)
        assert env['HYDROMAC_ACCEPT_RECEIPT'] == str(receipt)
        # Use Chapter's real verifier on the real disposable candidate/receipt.
        valid, reason = app_sop.verify_build_receipt(product, artifact, receipt_path=receipt)
        assert valid, reason
        assert events[-1] == 'slot-exit' or 'build' not in events
        invocations.append(argv[-1])
        return subprocess.CompletedProcess(argv, control['check_exit'])

    monkeypatch.setattr(producer, 'ROOT', tmp_path)
    monkeypatch.setattr(sim_lane, 'BuildSlot', slot)
    monkeypatch.setattr(app_sop, 'load_apps', registration)
    monkeypatch.setattr(app_sop, 'git', lambda *args, **kwargs: '')
    monkeypatch.setattr(app_sop, 'sh', compile_candidate)
    monkeypatch.setattr(producer.subprocess, 'run', accept)
    monkeypatch.setenv('SOP_BUILD_CURRENT', '0')
    monkeypatch.setenv('SOP_CODE_BINDING_SHA256', 'a' * 64)
    before = {p: p.read_bytes() for p in [canonical, *installed.rglob('*'), *release.rglob('*')] if p.is_file()}
    return dict(repo=tmp_path, app=product, artifact=artifact, receipt=receipt, canonical=canonical,
                source=source, before=before, events=events, invocations=invocations, control=control)


def unchanged_install(product):
    assert all(path.read_bytes() == data for path, data in product['before'].items())


def test_candidate_build_has_separate_receipt_and_preserves_install(product):
    assert producer.main() == 0
    assert product['events'] == ['slot-enter', 'registry', 'build', 'slot-exit']
    assert product['invocations'] == ['functionality', 'recovery', 'privacy']
    receipt = json.loads(product['receipt'].read_text())
    assert receipt['artifact']['build'] == '38'
    assert receipt['source']['files']['Sources/App.swift']
    assert len(receipt['build_command_sha256']) == 64
    unchanged_install(product)


def test_verified_candidate_cache_does_not_take_a_build_slot(product):
    assert producer.main() == 0
    product['events'].clear()
    assert producer.main() == 0
    assert product['events'] == ['registry']
    assert product['control']['builds'] == 1
    unchanged_install(product)


@pytest.mark.parametrize('change', ['changed_source', 'added_source', 'missing_binary', 'changed_binary'])
def test_stale_candidate_rebuilds_without_replacing_installed_receipt(product, change):
    assert producer.main() == 0
    if change == 'changed_source':
        product['source'].write_text('changed production')
    elif change == 'added_source':
        product['source'].with_name('Added.swift').write_text('new production')
    else:
        binary = product['artifact'] / 'Contents/MacOS/HydroMac'
        if change == 'missing_binary': binary.unlink()
        else: binary.write_bytes(b'unrecorded executable')
    assert producer.main() == 0
    assert product['control']['builds'] == 2
    assert json.loads(product['receipt'].read_text())['artifact']['build'] == '39'
    unchanged_install(product)


def test_busy_build_slot_defers_without_writing_receipts(product, monkeypatch):
    @contextmanager
    def busy(*args, **kwargs):
        raise sim_lane.Busy('shared SDK slot busy')
        yield
    monkeypatch.setattr(sim_lane, 'BuildSlot', busy)
    assert producer.main() == 75
    assert not product['receipt'].exists() and not product['invocations']
    assert product['control']['builds'] == 0
    unchanged_install(product)


@pytest.mark.parametrize('exit_code', [1, 75])
def test_builder_error_keeps_its_status_and_does_not_write_receipt(product, exit_code):
    product['control']['build_exit'] = exit_code
    assert producer.main() == exit_code
    assert not product['receipt'].exists() and not product['invocations']
    unchanged_install(product)


@pytest.mark.parametrize('exit_code', [1, 75])
def test_check_failure_stops_with_its_actual_status(product, exit_code):
    product['control']['check_exit'] = exit_code
    assert producer.main() == exit_code
    assert product['invocations'] == ['functionality']
    unchanged_install(product)


def test_product_output_lock_defers_without_compiling(product):
    with (product['repo'] / 'build/current-source-build.lock').open('a') as held:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert producer.main() == 75
    assert not product['receipt'].exists() and not product['events']
    unchanged_install(product)
