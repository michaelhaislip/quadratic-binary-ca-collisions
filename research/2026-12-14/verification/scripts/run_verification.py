"""Reproduce frozen controls in a temporary directory; Python >=3.10, standard library only.

Writes only a requested receipt outside verification/. No network or new search.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from contextlib import contextmanager


@contextmanager
def scratch_directory(parent):
    # mkdir's default mode avoids a Windows restricted-token ACL issue with
    # tempfile's mode=0700. Resolve the exact child before any recursive cleanup.
    parent = Path(parent or tempfile.gettempdir()).resolve()
    parent.mkdir(parents=True, exist_ok=True)
    path = parent / ('cx003-review-' + uuid.uuid4().hex)
    path.mkdir()
    try:
        yield path
    finally:
        resolved = path.resolve()
        if resolved.parent != parent or not resolved.name.startswith('cx003-review-'):
            raise RuntimeError('Scratch cleanup containment check failed')
        shutil.rmtree(resolved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Optional fresh JSON receipt path')
    parser.add_argument('--scratch-parent', type=Path, help='Optional writable parent for temporary work')
    args = parser.parse_args()
    start = time.process_time()
    here = Path(__file__).resolve().parent
    expected = json.loads((here / 'EXPECTED.json').read_text(encoding='utf8'))
    # These controls are single-process, standard-library computations. Restrict the
    # process and children to one available core where the operating system supports it.
    if hasattr(os, 'sched_getaffinity'):
        allowed = os.sched_getaffinity(0)
        os.sched_setaffinity(0, {min(allowed)})
    elif os.name == 'nt':
        import ctypes
        k = ctypes.WinDLL('kernel32', use_last_error=True)
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.GetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_size_t)]
        k.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        process = k.GetCurrentProcess()
        allowed, system = ctypes.c_size_t(), ctypes.c_size_t()
        if not k.GetProcessAffinityMask(process, ctypes.byref(allowed), ctypes.byref(system)):
            raise ctypes.WinError(ctypes.get_last_error())
        if not k.SetProcessAffinityMask(process, allowed.value & -allowed.value):
            raise ctypes.WinError(ctypes.get_last_error())
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    if args.scratch_parent:
        args.scratch_parent.mkdir(parents=True, exist_ok=True)
    with scratch_directory(args.scratch_parent) as scratch_name:
        scratch = Path(scratch_name)
        for name in ['construct_general.py', 'verify_general.py']:
            shutil.copy2(here / name, scratch / name)
        def run(name, *extra):
            return subprocess.run([sys.executable, '-B', '-X', 'utf8', str(scratch / name), *map(str, extra)],
                                  cwd=scratch, env=env, capture_output=True, text=True, timeout=120)
        generation = run('construct_general.py')
        if generation.returncode:
            raise RuntimeError(generation.stderr)
        generated = scratch / 'GENERAL_CERTIFICATES.jsonl'
        raw_generated = generated.read_bytes()
        frozen = (here / 'GENERAL_CERTIFICATES.jsonl').read_bytes()
        if hashlib.sha256(frozen).hexdigest() != expected['certificate_sha256']:
            raise RuntimeError('Supplied frozen certificate checksum mismatch')
        # The untouched historical constructor uses native text newlines. Compare
        # every substantive byte in LF form, then verify a generated CRLF copy so
        # the historical verifier's raw-file hash remains identical on all OSes.
        canonical_generated = raw_generated.replace(b'\r\n', b'\n')
        canonical_frozen = frozen.replace(b'\r\n', b'\n')
        if canonical_generated != canonical_frozen:
            raise RuntimeError('Generated and supplied certificate content differs')
        verification_bytes = canonical_generated.replace(b'\n', b'\r\n')
        if verification_bytes != frozen:
            raise RuntimeError('Frozen file is not the documented CRLF representation')
        generated.write_bytes(verification_bytes)
        digest = hashlib.sha256(verification_bytes).hexdigest()
        lf_control = canonical_frozen.replace(b'\r\n', b'\n')
        if lf_control.replace(b'\n', b'\r\n') != frozen:
            raise RuntimeError('LF/CRLF portability control failed')
        verified = run('verify_general.py', generated)
        if verified.returncode:
            raise RuntimeError(verified.stderr)
        result = json.loads(verified.stdout)
        for key, value in expected.items():
            if result.get(key) != value:
                raise RuntimeError(f'Verification mismatch for {key}')
        invalid = scratch / 'INVALID_GENERAL_CERTIFICATE.jsonl'
        shutil.copy2(here / invalid.name, invalid)
        negative = run('verify_general.py', invalid)
        if negative.returncode == 0 or 'Collision failure' not in negative.stderr:
            raise RuntimeError('Corrupted certificate was not rejected for unequal images')
        receipt = {'status': 'PASS', 'python': sys.version, 'platform': sys.platform,
                   'generated_raw_certificate_sha256': hashlib.sha256(raw_generated).hexdigest(),
                   'canonical_lf_sha256': hashlib.sha256(canonical_generated).hexdigest(),
                   'verification_crlf_sha256': digest,
                   'line_ending_control': 'LF and CRLF content agree; generated verification copy uses historical CRLF',
                   'verified': result,
                   'corrupted_certificate_rejected': True,
                   'negative_exit': negative.returncode,
                   'negative_reason': 'Collision failure (unequal direct global images)',
                   'execution': 'Sequential scratch-directory run; original package untouched',
                   'runner_cpu_seconds_excluding_children': time.process_time() - start}
        if args.output:
            output = args.output.resolve()
            if output == here or here in output.parents:
                raise RuntimeError('Receipt path must be outside the supplied verification folder')
            if output.exists():
                raise RuntimeError('Refusing to overwrite an existing receipt')
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf8')
        print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
