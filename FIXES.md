# Fixes applied (2026-12-30)

## Problem
`scripts/validate_sb3.py` had an incomplete `KNOWN_OPCODES` set.
Smoke test rejected valid projects (including `coin_dash`) because of:

- missing: `looks_show`, `looks_setsizeto`, `looks_seteffectto`, `looks_say`, `looks_sayforsecs`, `operator_or`
- wrong spelling vs official scratch-vm: catalog had `control_ifelse`, runtime uses `control_if_else`

## Changes
1. `scripts/validate_sb3.py` — completed `KNOWN_OPCODES`
2. `references/opcode-catalog.md` — `control_ifelse` → `control_if_else` (scratch-vm official)

## Verified OK after fix
coin_dash, hello, mini_platformer, pen_sandbox, grainforge, raytracer

(countdown3d still needs font Poppins-Bold — expected / documented)
