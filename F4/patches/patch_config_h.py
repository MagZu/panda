#!/usr/bin/env python3
"""Insert F4 platform config block into 0.11 panda's board/config.h.

0.11 panda's config.h has only <stdbool.h> — no MCU platform includes.
Sunnypilot's config.h adds a platform block that pulls in stm32f4_config.h,
which provides <stdint.h> types (uint8_t etc.) via CMSIS headers.
"""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/board/config.h"
c = open(p).read()

PLATFORM_BLOCK = """
// F4/H7 platform includes (added by F4/patches/patch_config_h.py)
#ifdef STM32H7
  #include "board/stm32h7/stm32h7_config.h"
#elif defined(STM32F4)
  #include "board/stm32f4/stm32f4_config.h"
#endif
"""

if 'stm32f4_config.h' in c:
    print("patch_config_h: already patched")
    sys.exit(0)

if '#include <stdbool.h>' not in c:
    print(f"patch_config_h: ERROR — expected #include <stdbool.h> not found in {p}")
    sys.exit(1)

c = c.replace('#include <stdbool.h>', '#include <stdbool.h>' + PLATFORM_BLOCK, 1)
open(p, 'w').write(c)
print("patch_config_h: F4 platform block inserted OK")
