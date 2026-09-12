#!/usr/bin/env python3
"""Fix sign.py shebang to use the venv python where pycryptodome is installed."""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/crypto/sign.py"
lines = open(p).readlines()
if lines and lines[0].startswith('#!') and '/usr/local/venv/bin/python3' not in lines[0]:
    lines[0] = '#!/usr/local/venv/bin/python3\n'
    open(p, 'w').writelines(lines)
    print("patch_sign: shebang updated")
else:
    print("patch_sign: shebang already correct or not found")
