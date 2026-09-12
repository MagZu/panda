#!/usr/bin/env python3
"""Add ignition_can_1hz_tick() to the vendored can_common.h.

The overlaid board/main.c calls ignition_can_1hz_tick() once per second. Newer
panda gets it from opendbc/safety/ignition.h, but the F4 build uses the vendored
f4_base CAN layer (which carries the Tesla pre-AP 0x368 DI_state hook), so the
function has to be provided here.

Semantics are the ones the old main.c had inline: clear ignition_can after ~2s
without a qualifying CAN message, then advance the counter.
"""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/board/drivers/can_common.h"
c = open(p).read()

if 'F4_IGNITION_TICK' in c:
    print("patch_ignition_tick: already patched")
    sys.exit(0)

old = "void ignition_can_hook(CANPacket_t *msg) {"
new = """// F4_IGNITION_TICK: newer main.c calls this; opendbc's ignition.h only feeds the H7 build
void ignition_can_1hz_tick(void) {
  // set ignition_can to false after 2s of no CAN seen
  if (ignition_can_cnt > 2U) {
    ignition_can = false;
  }
  ignition_can_cnt += 1U;
}

void ignition_can_hook(CANPacket_t *msg) {"""

if old not in c:
    print(f"patch_ignition_tick: ERROR — expected pattern not found in {p}")
    sys.exit(1)

open(p, 'w').write(c.replace(old, new, 1))
print("patch_ignition_tick: OK")
