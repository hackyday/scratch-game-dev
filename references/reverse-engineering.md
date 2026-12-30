# Reverse engineering of .sb3 with `sb3_inspect.py`

Goal: understand, copy or modify an existing `.sb3` **without making the AI read
`project.json`** (a real project is 5k–100k+ tokens). The script reads the
ZIP, interprets the JSON and prints only what is needed. Pure Python stdlib, no
installation. Also accepts `.sprite3` (single sprite).

## Commands

| Command | What it prints | Typical cost |
|---|---|---|
| `info f.sb3` | targets, # scripts/blocks, variables (global/local), lists, messages, extensions, custom blocks, monitors, most used opcodes, token estimate, **HINT** on genre/mechanics (clones, collisions, platformer…) | ~20 lines |
| `tree f.sb3 [target]` | each numbered script `#N` with hat, # blocks and useful facts (sends/writes/calls/clones) | 1 line/script |
| `flow f.sb3` | global map: broadcasts (senders → receivers), variables (written by / read by), lists, custom blocks and who calls them, clones | ~1 line/item |
| `show f.sb3 [target] [-s 0,2,4-6] [--max-lines N]` | pseudocode of the selected scripts | proportional to scripts |
| `find f.sb3 "text" [--regex] [--limit N]` | blocks that contain opcode / text / variable name / message / proccode | 1 line/hit |
| `assets f.sb3 [-o dir]` | costumes and sounds (name, format, size, rotation center); with `-o` extracts them | 1 line/asset |
| `to-python f.sb3 -o rebuild.py [--build] [--keep-loose]` | generates an equivalent `sb3_builder` script + `rebuild_assets/` folder | ~1 line/block |
| `diff a.sb3 b.sb3 [--json] [--scripts]` | structural comparison; with `--scripts` shows pseudocode of differing scripts | ~10–80 lines |
| `import f.sb3 Sprite [-o out.py] [-s N] [--extract-assets]` | extracts a sprite as a ready-to-paste `sb3_builder` fragment | ~1 line/block |
| `explain f.sb3` | heuristic summary: scenes, controls, score/lives, win/lose (guess) | ~15 lines |

`target` accepts the exact name, case-insensitive, or a unique substring.

## Workflow

1. **Understand the game**: `info` → `tree` → `flow`. Often this is enough to explain
   the scenes (messages), the state (variables) and who does what.
2. **Go deeper**: `show <sprite> -s N` only on the relevant scripts; `find` to
   locate where a variable or block is used.
3. **Copy/modify**: `to-python ... --build`, then edit `rebuild.py`
   (same style as `examples/coin_dash/build_game.py`) and re-run it.
   `rebuild.py` imports `sb3_builder` with the absolute path of the `scripts/`
   folder used at generation time: if you move the skill, update the `sys.path.insert` line.
   After a change use `diff original.sb3 new.sb3` to verify that no
   sprites, costumes or variables disappeared.
4. **Learn**: rewrite the logic in your own scripts with `sb3_builder` instead of
   pasting entire sprites; reuse the patterns from `game-recipes.md`.

## Pseudocode syntax (`show`)

scratchblocks syntax, with **indentation instead of `end`**:

```
when green flag clicked
  set [score v] to [0]
  forever
    if <key [right arrow v] pressed?> then
      change x by (4)
    if <touching [edge v]?> then
      if on edge, bounce
```

Notes:
- `(score)` = variable reporter
- `(inventory :: list)` = list reporter
- `<(hp) > (2)>` = boolean
- `looks_foo X:(1) [mode v]` = opcode without template: "opcode INPUT:value [field v]"
Opcodes not present in the templates (extensions, rare blocks) appear in generic form
`opcode INPUT:value [FIELD v]`: for the exact signature see `opcode-catalog.md` or
the original project.

## What `to-python` does (and does not)

Regenerates: stage + sprites (position, size, direction, rotationStyle, visibility, layer),
costumes (SVG/PNG/other formats), sounds (with original rate/sampleCount), variables
(global and local), lists, messages, custom blocks (including warp and
return), all scripts with hats, declared extensions, global variable monitors.
With `--build` it executes the script, runs `validate_sb3` and compares for every target
opcodes, variables, lists, costumes and sounds with the original. If everything matches it prints OK.

What it does **not** regenerate perfectly:
- stacks of blocks **without a hat** (loose blocks in the editor): `--keep-loose` includes them;
- list monitors, local variable monitors and non-variable reporters;
- some advanced monitor options (slider min/max, etc.);
- comments attached to blocks.
