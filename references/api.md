# Public API — sb3_builder + assets

Fonte di verità per gli agenti. Non inventare metodi: usa solo ciò che è qui.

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
p.stage                          # Target stage (già creato)
sp = p.sprite("Name", x=0, y=0, size=100, direction=90,
              visible=True, rotationStyle="all around"|"left-right"|"don't rotate")
vid = p.variable("score", 0)     # globale; ritorna id
lid = p.list("inv", [])          # globale
p.monitor("score", x=5, y=5)     # monitor variabile globale
p.use_extension("pen")           # o music, jg_3d, ...
p.build("out.sb3")
```

### Riferimenti valore (per input)

```python
S.v(10) S.pos(5) S.whole(3) S.integer(-1) S.angle(90) S.color("#ff0000") S.s("text")
p.var("score")                   # primitive variabile [12, name, id]
p.listref("inv")                 # per fields LIST
```

### Broadcast

```python
p.broadcast_receive("start")     # hat
p.broadcast_send("start")        # oppure and_wait=True
```

### Helper blocchi

```python
S.when_flag()
S.when_key("space")
S.start_as_clone()
S.key_pressed("right arrow")
S.mouse_down()
S.touching("edge"|"mouse-pointer"|nome_sprite)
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
S.arg("HEIGHT")                  # argomento custom block
```

## Target (stage o sprite)

```python
t.costume(data, name=None, rotation_center=(32,32)| (240,180), bitmap_resolution=1)
# data = SVG str | PNG bytes | path file
t.sound(data, name=None, rate=44100)   # WAV bytes o path
t.variable("local", 0)                 # solo sprite
t.list("local_list", [])
t.script(hat, *blocks)                 # primo blocco DEVE essere hat
t.custom_block("jump %n", [("HEIGHT", 10)], returns=False, warp=True)
t.call(cb, HEIGHT=S.v(20))
```

## Custom block

```python
jump = sp.custom_block("jump %n", [("HEIGHT", 10)], warp=True)
sp.script(jump.hat,   # o jump.definition a seconda versione — usa jump.hat
    S.blk("motion_changeyby", DY=S.arg("HEIGHT")),
)
sp.call(jump, HEIGHT=S.v(12))
```

`returns=True` solo TurboWarp (+ estensione `procedures_enable_return`).

## assets (A.)

**Forme (SVG 64×64, rotation_center tipico 32,32):**  
`A.circle` `square` `triangle` `star` `heart` `ship` `rocket` `enemy` `character` `coin` `platform` `ball` `bullet`

**Backdrop 480×360 (center 240,180):**  
`A.backdrop(c1, c2, style="gradient"|"stars"|"grid"|"sky"|"night"|"plain")`

**SFX:**  
`A.sfx_jump` `coin` `hit` `explosion` `laser` `powerup` `gameover` `win` `blip` `menu_select`  
`A.tone(f1, f2, dur, "square"|"sine"|"saw"|"noise")` `A.melody([...])` `A.noise_burst()`

## Runtime

| Target | Quando |
|--------|--------|
| Vanilla | default; solo core + pen/music |
| TurboWarp | `control_while`, return, stage grande, warp aggressivo, gallery |
| PenguinMod | estensioni `pm_*` / `jg_*` |

Regola: resta vanilla se non ti serve altro. Dichiara le estensioni con `p.use_extension("id")`.

## Errori tipici

- script senza hat → BuilderError
- sprite senza costume → BuilderError
- cap block con blocchi sotto → BuilderError
- stesso Block riusato in due input → crea due copie
- opcode `events_*` / `operators_*` (plurale) → sbagliato; usa singolare
- variabile: FIELD nei `data_*`, `p.var()` negli altri input
