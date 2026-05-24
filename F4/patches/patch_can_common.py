#!/usr/bin/env python3
"""Patch board/drivers/can_common.h with F4-safe CAN ring buffer sizes.

STM32F413 has 256KB RAM. The default CAN_RX_BUFFER_SIZE=4096 / CAN_TX_BUFFER_SIZE=416
causes ~288KB BSS which overflows. Use 256/64 for F4.
"""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/board/drivers/can_common.h"
c = open(p).read()

if 'STM32F4_CAN_BUFFERS' in c:
    print("patch_can_common: already patched")
    sys.exit(0)

old = '#define CAN_RX_BUFFER_SIZE 4096U\n#define CAN_TX_BUFFER_SIZE 416U'
new = (
    '#ifdef STM32F4\n'
    '/* F4 has 256KB RAM — compact buffers to fit */\n'
    '#define CAN_RX_BUFFER_SIZE 256U\n'
    '#define CAN_TX_BUFFER_SIZE 64U\n'
    '#define STM32F4_CAN_BUFFERS\n'
    '#else\n'
    '#define CAN_RX_BUFFER_SIZE 4096U\n'
    '#define CAN_TX_BUFFER_SIZE 416U\n'
    '#endif'
)
if old not in c:
    print(f"patch_can_common: ERROR — expected pattern not found in {p}")
    sys.exit(1)

open(p, 'w').write(c.replace(old, new, 1))
print("patch_can_common: OK")
