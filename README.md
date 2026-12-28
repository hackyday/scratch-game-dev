# scratch-game-dev

Skill per generare giochi Scratch (`.sb3`) interamente via codice — senza editor.

## Install veloce (agenti / Claude / Cursor)

```bash
git clone --depth 1 https://github.com/hackyday/scratch-game-dev.git
```

Niente `npm install` per generare/validare `.sb3`.  
Solo se serve HTML giocabile:

```bash
cd scratch-game-dev/scripts && npm install --omit=dev --no-fund --no-audit
```

## Uso rapido

```python
import sys, os
sys.path.insert(0, "scratch-game-dev/scripts")
import sb3_builder as S
import assets as A

p = S.Project()
p.stage.costume(A.backdrop("#0f2d5c", "#1a4a8a"), name="bg", rotation_center=(240, 180))
sp = p.sprite("Player")
sp.costume(A.ship("#ffcc00"), name="p", rotation_center=(32, 32))
sp.script(S.when_flag(), S.blk("control_forever", SUBSTACK=S.seq(
    S.blk("motion_movesteps", STEPS=S.v(4)),
    S.blk("motion_ifonedgebounce"),
)))
p.build("game.sb3")
```

API completa: [`references/api.md`](references/api.md)  
Istruzioni agente: [`SKILL.md`](SKILL.md)

## Esempi

| Cartella | Cosa |
|----------|------|
| `examples/hello` | Minimo (flag + bounce) |
| `examples/pen_sandbox` | Disegno col mouse (pen) |
| `examples/mini_platformer` | Gravità + jump |
| `examples/coin_dash` | Arcade completo |

```bash
python3 scripts/smoke_test.py   # build + validate di tutti gli esempi
```

## Struttura

```
SKILL.md
scripts/          sb3_builder, assets, validate, inspect, smoke_test
references/       api.md + cataloghi (carica solo se serve)
examples/
```
