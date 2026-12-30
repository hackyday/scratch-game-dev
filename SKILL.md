---
name: scratch-game-dev
description: Generate complete Scratch games (.sb3) via code (project.json + SVG/WAV assets). Use for "make a Scratch game", "create .sb3", platformer/shooter, reverse engineering of existing .sb3 files. TurboWarp and PenguinMod supported.
---

# Scratch Game Dev

A `.sb3` file is just a ZIP: `project.json` + assets (named by their md5). This skill generates everything via code, then validates and packages it. No editor required.

Stack: scratch-vm (format), TurboWarp (packager + extensions), PenguinMod (game extensions).

## Path setup (required)

```python
import os, sys
# SKILL_DIR = directory that contains this skill (where SKILL.md lives)
SKILL_DIR = os.environ.get("SCRATCH_SKILL") or os.path.dirname(os.path.abspath(__file__))
# if you are inside examples/... use: os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(SKILL_DIR, "scripts"))
import sb3_builder as S
import assets as A
```

For shell commands: `SCRIPTS=$SKILL_DIR/scripts` (or relative path to the cloned skill).

## Workflow (mandatory order)

1. **Short design** (max 10 lines): genre, scenes (menu/game/win), 3-8 sprites, mechanics, win/lose conditions. If the user is vague, choose yourself and proceed.

2. **Runtime**
   - Vanilla (default) → maximum compatibility (scratch.mit.edu)
   - TurboWarp → while, return, large stage, gallery
   - PenguinMod → 3D/pathfinding/tween extensions
   Rule: stay vanilla unless something else is needed.

3. **Write `build_game.py`** (do not invent the format by hand):

```python
p = S.Project()
stage = p.stage
stage.costume(A.backdrop("#0f2d5c", "#1a4a8a", style="stars"), name="bg",
              rotation_center=(240, 180))

player = p.sprite("Player", rotationStyle="left-right")
player.costume(A.ship("#ffcc00"), name="player", rotation_center=(32, 32))
player.sound(A.sfx_jump(), name="jump")

score = p.variable("score", 0)
p.monitor("score")

player.script(
    S.when_flag(),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("control_if", CONDITION=S.key_pressed("right arrow"), SUBSTACK=S.seq(
            S.blk("motion_changexby", DX=S.v(5)),
        )),
        S.blk("motion_movesteps", STEPS=S.v(4)),
    )),
)
p.build("game.sb3")
```

**Minimal lexicon**
- Block: `S.blk(opcode, INPUT=..., fields={...})`
- Values: `S.v(10)`, `S.s("hello")`, `S.angle(90)`, `S.color("#ff0000")`
- Substack: `SUBSTACK=S.seq(...)`, else: `SUBSTACK2=...`
- Helpers: `S.key_pressed`, `S.when_key`, `S.touching`, `S.random`, `S.gt/lt/equals`, `S.stop`
- Custom block: `jump = sprite.custom_block("jump %n", [("HEIGHT", 10)])` then `sprite.call(jump, HEIGHT=S.v(20))`
- Assets: `A.circle/square/.../ship/coin/platform/...`, `A.backdrop(...)`, `A.sfx_jump/coin/hit/...`, `A.tone(...)`
- Sprite costume 64×64 `rotation_center=(32,32)`; backdrop 480×360 `(240,180)`
- Stage MUST have at least 1 costume before `p.build()`

Hard rules: scripts always start with a hat; clones → `control_delete_this_clone`; repeat/forever must not be empty; core opcodes in singular form (`event_*`, `operator_*`).

4. **Validate**
```bash
python3 build_game.py
python3 $SCRIPTS/validate_sb3.py game.sb3
```
Fix every ERROR (warnings are non-blocking). Opcode signature catalog: `references/opcode-catalog.md` (open only if you need a signature).

5. **Playable HTML** (optional, only if requested)
```bash
# one-time setup:
cd $SCRIPTS && npm install --omit=dev --no-fund --no-audit
node $SCRIPTS/package_html.js game.sb3 game.html
```
Options: `--vanilla`, `--fps 60`, `--clones 300`, `--stage 960x720`.

6. **Deliver**: `game.sb3` + (if created) `game.html` + commands/mechanics.

Examples (start from the smallest):
- `examples/hello/build_game.py` — absolute minimum
- `examples/pen_sandbox/build_game.py` — pen + mouse
- `examples/mini_platformer/build_game.py` — gravity + jump
- `examples/coin_dash/build_game.py` — full arcade (reference style)

Smoke test: `python3 scripts/smoke_test.py`

## Reverse engineering .sb3 (never read project.json by hand)

```bash
S=$SCRIPTS
python3 $S/sb3_inspect.py info game.sb3
python3 $S/sb3_inspect.py tree game.sb3
python3 $S/sb3_inspect.py flow game.sb3
python3 $S/sb3_inspect.py show game.sb3 Player -s 1
python3 $S/sb3_inspect.py find game.sb3 "score"
python3 $S/sb3_inspect.py assets game.sb3 -o assets/
python3 $S/sb3_inspect.py to-python game.sb3 -o rebuild.py --build
python3 $S/sb3_inspect.py diff a.sb3 b.sb3 [--scripts]
python3 $S/sb3_inspect.py import game.sb3 Enemy -o enemy.py --extract-assets
python3 $S/sb3_inspect.py explain game.sb3
```

Economical order: `info` → `tree` → `flow` → `show` only on the needed scripts.

## References (load ONLY what you need)

| Need | File |
|------|------|
| Public builder/assets API | `references/api.md` |
| Core block signatures | `references/opcode-catalog.md` |
| Game patterns (platformer, clones, menu…) | `references/game-recipes.md` |
| TW/PM extensions | `references/extensions.md` |
| Internal sb3 format | `references/sb3-format.md` |
| How to read inspect output | `references/reverse-engineering.md` |

Do not load entire reference files. Open only the relevant section.

## Typical errors (memorize)

1. Sprite without costume → BuilderError
2. Script without hat → BuilderError
3. Cap block (`control_stop`, `delete_this_clone`) with blocks underneath
4. Same Block object reused in two inputs (create copies)
5. Plural prefixes `events_*` / `operators_*` → Unknown extension
6. FIELD vs menu shadow (see catalog)
7. Variable: FIELD in `data_*`, primitive `p.var()` elsewhere
8. Rotation: default "all around" → for platformers use `rotationStyle="left-right"` or `"don't rotate"`
9. Extensions: declare with `p.use_extension("id")` when needed
