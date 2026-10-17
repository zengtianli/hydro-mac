#!/usr/bin/env python3
"""Test an isolated candidate without replacing the installed product's receipt."""
import os
import fcntl
import hashlib
import json
from contextlib import ExitStack
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[1]
patterns = ['Sources/**', 'build.sh', 'scripts/*.py', 'scripts/*.sh', 'scripts/hydromac', 'cli/src/**', 'cli/data/**', 'cli/Cargo.toml', 'cli/Cargo.lock', 'icon/**']


def main():
    # Same output guard as build-local.py; unrelated products keep their SDK slots.
    (ROOT / 'build').mkdir(exist_ok=True)
    with (ROOT / 'build/current-source-build.lock').open('a') as guard:
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Build deferred: this product build/test entry is already running', file=sys.stderr, flush=True)
            return 75
        sys.path.insert(0, str(Path.home() / 'Dev/tools/dev/lib/tools/macapp/ios'))
        import sim_lane
        sys.path.insert(0, str(Path.home() / 'Apps/chapter/engine'))
        import app_sop
        # perf/build-receipt.json belongs to the install/build producer. A test
        # can compile a newer candidate while the installed bundle stays in use.
        artifact = ROOT / 'build/水利工具箱.app'
        receipt = ROOT / 'build/accept/product-test/build-receipt.json'
        try:
            recorded = json.loads(receipt.read_text())['source']['files']
            known_changes = not recorded or any(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h for p, h in recorded.items())
        except (OSError, KeyError, ValueError):
            known_changes = True
        try:
            with ExitStack() as slots:
                if known_changes:
                    slots.enter_context(sim_lane.BuildSlot('hydro-mac-oss test candidate build', wait=0))
                app = app_sop.load_apps('hydro-mac-oss')[0]
                valid, reason = app_sop.verify_build_receipt(app, artifact, receipt_path=receipt)
                if not valid:
                    print('Current source build: ' + reason, flush=True)
                    if not known_changes:
                        slots.enter_context(sim_lane.BuildSlot('hydro-mac-oss test candidate build', wait=0))
                    # Tests need the self-contained ad-hoc bundle; preparing a
                    # signed/notarized release is a separate producer action.
                    app_sop.build_receipt(app, artifact, patterns, 'bash build.sh', output_path=receipt)
        except sim_lane.Busy as error:
            print('Build deferred: ' + str(error), file=sys.stderr, flush=True)
            return 75
        except app_sop.BuildCommandError as error:
            print(str(error), file=sys.stderr, flush=True)
            return error.returncode
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', HYDROMAC_ACCEPT_APP=str(artifact),
                   HYDROMAC_ACCEPT_RECEIPT=str(receipt), SOP_OUT_DIR=str(ROOT / 'build/accept/unit'))
        # Chapter's environment describes the installed product. The candidate
        # must instead pass the original verifier against its own real receipt.
        for name in ('SOP_CODE_BINDING_SHA256', 'SOP_BUILD_CURRENT'):
            env.pop(name, None)
        for check in ['functionality', 'recovery', 'privacy']:
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/accept/product_checks.py'), '--check', check], cwd=ROOT, env=env)
            if result.returncode:
                return result.returncode
        print('Product tests: all passed', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
