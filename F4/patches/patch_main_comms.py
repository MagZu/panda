#!/usr/bin/env python3
"""Patch board/main_comms.h with F4 compatibility shims.

0.11 main_comms.h references symbols from H7-only subsystems:
- spi_error_count: from SPI driver (F4 uses USB not SPI)
- sound_output_level: H7-only audio feature
- power_save_enabled: bool from H7 power_saving.h; F4 uses power_save_status int
- stop_mode_requested: H7-only deep sleep flag
"""
import sys

build_dir = sys.argv[1]
p = f"{build_dir}/board/main_comms.h"
c = open(p).read()
insert = ""

if "spi_error_count" in c and "uint16_t spi_error_count" not in c:
    insert += "static uint16_t spi_error_count = 0;  // F4 uses USB, not SPI\n"
if "sound_output_level" in c and "uint16_t sound_output_level" not in c:
    insert += "static uint16_t sound_output_level = 0;  // H7-only feature\n"
if "power_save_enabled" in c and "#define power_save_enabled" not in c:
    insert += "#define power_save_enabled (power_save_status != POWER_SAVE_STATUS_DISABLED)\n"
if "stop_mode_requested" in c and "bool stop_mode_requested" not in c:
    insert += "static volatile bool stop_mode_requested = false;  // H7-only deep sleep\n"

if insert:
    open(p, "w").write(insert + c)
    print("patch_main_comms: OK — shims added")
else:
    print("patch_main_comms: nothing to add")
