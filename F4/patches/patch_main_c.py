#!/usr/bin/env python3
"""Patch board/main.c for F4 compatibility.

0.11 main.c assumes H7: fdcan driver and board/sys/power_saving.h.
For F4 we guard both and add bxcan.h + board/power_saving.h instead.
Also stubs enter_stop_mode() which is H7-only deep sleep.
"""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/board/main.c"
c = open(p).read()
changed = False
insert = ""

fdcan_sym = '#include "board/drivers/fdcan.h"'
if fdcan_sym in c and '#include "board/drivers/bxcan.h"' not in c:
    c = c.replace(
        fdcan_sym,
        '#ifdef STM32H7\n' + fdcan_sym + '\n#else\n#include "board/drivers/bxcan.h"\n#endif',
        1,
    )
    changed = True

ps_sym = '#include "board/sys/power_saving.h"'
if ps_sym in c:
    c = c.replace(
        ps_sym,
        '#ifdef STM32H7\n' + ps_sym + '\n#else\n#include "board/power_saving.h"\n#endif',
        1,
    )
    changed = True

if "enter_stop_mode" in c and "#define enter_stop_mode" not in c:
    insert += "#define enter_stop_mode() do {} while(0)  // H7-only deep sleep\n"

if insert:
    open(p, "w").write(insert + c)
    changed = True
elif changed:
    open(p, "w").write(c)

print("patch_main_c:", "OK" if changed else "nothing to patch")
