# Public API — sb3_builder + assets

Source of truth for agents. Do not invent methods: use only what is documented here.

## Import

```python
import os, sys
SKILL = os.environ.get("SCRATCH_SKILL") or os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import sb3_builder as S
import assets as A
```

## Project

```python
p = S.Project()
p.stage                          # Target stage (already created)
sp = p.sprite("Name", x=0, y=0, size=100, direction=90,
              visible=True, rotationStyle="all around"|"left-right"|"don't rotate")
vid = p.variable("score", 0)     # global; returns id
lid = p.list("inv", [])          # global
p.monitor("score", x=5, y=5)     # global variable monitor
p.use_extension("pen")           # or music, jg_3d, ...
p.build("out.sb3")
```

### Value references (for inputs)

```python
S.v(10) S.pos(5) S.whole(3) S.integer(-1) S.angle(90) S.color("#ff0000") S.s("text")
p.var("score")                   # variable primitive [12, name, id]
p.listref("inv")                 # for fields LIST
```

### Broadcast

```python
p.broadcast_receive("start")     # hat
p.broadcast_send("start")        # or and_wait=True
```

### Block helpers

```python
S.when_flag()
S.when_key("space")
S.start_as_clone()
S.key_pressed("right arrow")
S.mouse_down()
S.touching("edge"|"mouse-pointer"|sprite_name)
S.touching_color("#ff0000")
S.random(1, 10)
S.gt(a, b)  S.lt(a, b)  S.equals(a, b)
S.stop("all"|"this script"|"other scripts in sprite")
S.play_sound("jump")
S.set_effect("ghost"|"brightness"|"color", value)
S.change_effect(effect, delta)
S.blk(opcode, INPUT=..., fields={...})
S.seq(block, block, ...)
S.menu(opcode_menu, {FIELD: value})
S.arg("HEIGHT")                  # custom block argument
```

## Target (stage or sprite)

```python
t.costume(data, name=None, rotation_center=(32,32)| (240,180), bitmap_resolution=1)
# data = SVG str | PNG bytes | file path
t.sound(data, name=None, rate=44100)   # WAV bytes or path
t.variable("local", 0)                 # sprite only
t.list("local_list", [])
t.script(hat, *blocks)                 # first block MUST be a hat
t.custom_block("jump %n", [("HEIGHT", 10)], returns=False, warp=True)
t.call(cb, HEIGHT=S.v(20))
```

## Custom block

```python
jump = sp.custom_block("jump %n", [("HEIGHT", 10)], warp=True)
sp.script(jump.hat,   # or jump.definition depending on version — use jump.hat
    S.blk("motion_changeyby", DY=S.arg("HEIGHT")),
)
sp.call(jump, HEIGHT=S.v(12))
```

`returns=True` only on TurboWarp (+ `procedures_enable_return` extension).

## assets (A.)

**Shapes (SVG 64×64, typical rotation_center 32,32):**  
`A.circle` `square` `triangle` `star` `heart` `ship` `rocket` `enemy` `character` `coin` `platform` `ball` `bullet`

**Backdrop 480×360 (center 240,180):**  
`A.backdrop(c1, c2, style="gradient"|"stars"|"grid"|"sky"|"night"|"plain")`

**SFX:**  
`A.sfx_jump` `coin` `hit` `explosion` `laser` `powerup` `gameover` `win` `blip` `menu_select`  
`A.tone(f1, f2, dur, "square"|"sine"|"saw"|"noise")` `A.melody([...])` `A.noise_burst()`

## Runtime

| Target | When |
|--------|------|
| Vanilla | default; core + pen/music only |
| TurboWarp | `control_while`, return, large stage, aggressive warp, gallery |
| PenguinMod | `pm_*` / `jg_*` extensions |

Rule: stay vanilla unless you need something else. Declare extensions with `p.use_extension("id")`.

## Typical errors

- script without hat → BuilderError
- sprite without costume → BuilderError
- cap block with blocks underneath → BuilderError
- same Block reused in two inputs → create two copies
- opcode `events_*` / `operators_*` (plural) → wrong; use singular
- variable: FIELD in `data_*`, `p.var()` in other inputs
