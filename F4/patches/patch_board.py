#!/usr/bin/env python3
"""Patch board/boards/board_declarations.h and board/boards/dos.h to add has_fan.

0.11 replaced fan_max_rpm with a single bool has_fan in the board struct.
Sunnypilot's dos.h still uses fan_max_rpm; add has_fan before it.
"""
import sys

build_dir = sys.argv[1]
decl_path = f"{build_dir}/board/boards/board_declarations.h"
dos_path = f"{build_dir}/board/boards/dos.h"

c = open(decl_path).read()
if "has_fan" not in c:
    c = c.replace(
        "  const uint16_t fan_max_rpm;",
        "  const bool has_fan;\n  const uint16_t fan_max_rpm;",
        1,
    )
    open(decl_path, "w").write(c)
    print("patch_board: board_declarations.h — has_fan added")
else:
    print("patch_board: board_declarations.h — has_fan already present")

d = open(dos_path).read()
if "has_fan" not in d:
    d = d.replace(".fan_max_rpm", ".has_fan = true,\n  .fan_max_rpm", 1)
    open(dos_path, "w").write(d)
    print("patch_board: dos.h — has_fan = true added")
else:
    print("patch_board: dos.h — has_fan already present")
