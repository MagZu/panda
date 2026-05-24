#!/usr/bin/env python3
"""Replace board/can.h with a version that includes opendbc/safety/can.h and defines PANDA_BUS_CNT."""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/board/can.h"
content = (
    "#pragma once\n\n"
    "#define PANDA_CAN_CNT 3U\n"
    "#define PANDA_BUS_CNT 3U\n\n"
    '#include "opendbc/safety/can.h"\n'
)
open(p, "w").write(content)
print("patch_can_h: OK")
