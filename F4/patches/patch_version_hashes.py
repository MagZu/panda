#!/usr/bin/env python3
"""Inject the packet-version defines into the F4 SConscript.

Newer panda computes HEALTH_PACKET_VERSION and CAN_PACKET_VERSION_HASH at build
time (SHA256 of board/health.h and opendbc/safety/can.h, first 4 bytes LE) and
passes them as -D flags. The vendored f4_base SConscript predates that, but the
overlaid board/main_comms.h uses both, so add them here.

The hashes must match what python/constants.py:compute_version_hash produces, or
pandad's version check rejects the panda. board/health.h in the build dir is the
overlaid copy, so it hashes identically.
"""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/SConscript"
c = open(p).read()

if 'F4_PACKET_VERSIONS' in c:
    print("patch_version_hashes: already patched")
    sys.exit(0)

old = "common_flags = []\n"
new = """common_flags = []

# F4_PACKET_VERSIONS: match panda's build-time packet version defines
import hashlib as _hashlib

def _f4_version_hash(path):
  with open(path, "rb") as f:
    # Normalize line endings on Windows
    return int.from_bytes(_hashlib.sha256(f.read().replace(b'\\r', b'')).digest()[:4], 'little')

_f4_hh = _f4_version_hash("board/health.h")
_f4_ch = _f4_version_hash(os.path.join(opendbc.INCLUDE_PATH, "opendbc/safety/can.h"))
common_flags += [f"-DHEALTH_PACKET_VERSION=0x{_f4_hh:08X}U",
                 f"-DCAN_PACKET_VERSION_HASH=0x{_f4_ch:08X}U"]
if os.path.exists("board/jungle/jungle_health.h"):
  _f4_jh = _f4_version_hash("board/jungle/jungle_health.h")
  common_flags += [f"-DJUNGLE_HEALTH_PACKET_VERSION=0x{_f4_jh:08X}U"]
"""

if old not in c:
    print(f"patch_version_hashes: ERROR — expected pattern not found in {p}")
    sys.exit(1)

open(p, 'w').write(c.replace(old, new, 1))
print("patch_version_hashes: OK")
