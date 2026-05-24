#!/usr/bin/env python3
"""Create a slim opendbc/safety/safety.h that includes only the modes listed in config.json.

The SConscript CPPPATH has Dir("./") (build root) first, so this file shadows the real
opendbc one. All non-configured car safety modes are stripped out — reduces code size and
avoids BSS overflow on the F4's 256KB RAM.
"""
import sys, re, json, os

build_dir, config_path = sys.argv[1], sys.argv[2]
cfg = json.load(open(config_path))
keep_modes = set(cfg.get("safety_modes", ["defaults", "elm327", "tesla", "tesla_legacy", "tesla_preap"]))

# Locate the real safety.h via PYTHONPATH (openpilot root is parent of panda's parent)
# Path: build_dir is a copy of panda/; openpilot root is two levels up from panda/F4/
# At runtime on C3: openpilot = /data/openpilot
openpilot_root = os.environ.get("PYTHONPATH", "").split(":")[0]
src = f"{openpilot_root}/opendbc_repo/opendbc/safety/safety.h"
if not os.path.exists(src):
    print(f"patch_safety: ERROR — {src} not found (PYTHONPATH={os.environ.get('PYTHONPATH')})")
    sys.exit(1)

content = open(src).read()

# Find all included mode files
all_includes = re.findall(r'#include "opendbc/safety/modes/(\S+\.h)"', content)
# Strip includes for modes not in keep_modes (match by filename without .h)
for fname in all_includes:
    mode_name = fname.replace('.h', '')
    if mode_name not in keep_modes:
        content = re.sub(
            r'#include "opendbc/safety/modes/' + re.escape(fname) + r'"\n', '', content
        )

# Strip hook registry entries for removed modes — keep nooutput, alloutput + configured modes
ALWAYS_KEEP = {"nooutput_hooks", "alloutput_hooks"}
keep_hooks = ALWAYS_KEEP | {f"{m}_hooks" for m in keep_modes}
all_hook_entries = re.findall(r'    \{[^}]+&(\w+_hooks)[^}]*\},?\n', content)
for hook in all_hook_entries:
    if hook not in keep_hooks:
        content = re.sub(r'    \{[^}]+&' + re.escape(hook) + r'[^}]*\},?\n', '', content)

dst_dir = f"{build_dir}/opendbc/safety"
os.makedirs(dst_dir, exist_ok=True)
dst = f"{dst_dir}/safety.h"
open(dst, 'w').write(content)

remaining_includes = re.findall(r'#include "opendbc/safety/modes/(\S+)"', content)
remaining_hooks = re.findall(r'&(\w+_hooks)', content)
print(f"patch_safety: modes={remaining_includes}")
print(f"patch_safety: hooks={remaining_hooks}")
print("patch_safety: OK")
