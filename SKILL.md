---
name: scratch-game-dev
description: Genera giochi Scratch (.sb3) completi via codice (project.json + asset SVG/WAV). Usa per "fai un gioco Scratch", "crea .sb3", platformer/shooter, reverse engineering di .sb3 esistenti. TurboWarp e PenguinMod supportati.
---

# Scratch Game Dev

Un `.sb3` è uno ZIP: `project.json` + asset (nome = md5). Questa skill genera tutto via codice, valida e impacchetta. Nessun editor.

Stack: scratch-vm (formato), TurboWarp (packager + ext), PenguinMod (ext game).

## Setup path (obbligatorio)

```python
import os, sys
# SKILL_DIR = directory che contiene questa skill (dove sta SKILL.md)
SKILL_DIR = os.environ.get("SCRATCH_SKILL") or os.path.dirname(os.path.abspath(__file__))
# se sei dentro examples/... usa: os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(SKILL_DIR, "scripts"))
import sb3_builder as S
import assets as A
```

Per i comandi shell: `SCRIPTS=$SKILL_DIR/scripts` (o path relativo alla skill clonato).

## Percorso di lavoro (ordine obbligatorio)

1. **Design breve** (max 10 righe): genere, scene (menu/game/win), 3-8 sprite, meccaniche, win/lose. Se l'utente è vago, scegli tu e vai.

2. **Runtime**
   - Vanilla (default) → massima compatibilità (scratch.mit.edu)
   - TurboWarp → while, return, stage grande, gallery
   - PenguinMod → estensioni 3D/pathfinding/tween
   Regola: resta vanilla se non serve altro.

3. **Scrivi `build_game.py`** (non inventare il formato a mano):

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

**Lessico minimo**
- Blocco: `S.blk(opcode, INPUT=..., fields={...})`
- Valori: `S.v(10)`, `S.s("ciao")`, `S.angle(90)`, `S.color("#ff0000")`
- Substack: `SUBSTACK=S.seq(...)`, else: `SUBSTACK2=...`
- Helper: `S.key_pressed`, `S.when_key`, `S.touching`, `S.random`, `S.gt/lt/equals`, `S.stop`
- Custom block: `jump = sprite.custom_block("jump %n", [("HEIGHT", 10)])` poi `sprite.call(jump, HEIGHT=S.v(20))`
- Asset: `A.circle/square/.../ship/coin/platform/...`, `A.backdrop(...)`, `A.sfx_jump/coin/hit/...`, `A.tone(...)`
- Costume sprite 64×64 `rotation_center=(32,32)`; backdrop 480×360 `(240,180)`
- Stage DEVE avere almeno 1 costume prima di `p.build()`

Regole hard: script sempre con hat; cloni → `control_delete_this_clone`; repeat/forever non vuoti; opcode core al singolare (`event_*`, `operator_*`).

4. **Valida**
```bash
python3 build_game.py
python3 $SCRIPTS/validate_sb3.py game.sb3
```
Fixa ogni ERROR (warn non bloccanti). Catalogo firme: `references/opcode-catalog.md` (aprilo solo se ti serve una firma).

5. **HTML giocabile** (opzionale, solo se richiesto)
```bash
# una tantum:
cd $SCRIPTS && npm install --omit=dev --no-fund --no-audit
node $SCRIPTS/package_html.js game.sb3 game.html
```
Opzioni: `--vanilla`, `--fps 60`, `--clones 300`, `--stage 960x720`.

6. **Consegna**: `game.sb3` + (se fatto) `game.html` + comandi/meccaniche.

Esempi (parti dal più piccolo):
- `examples/hello/build_game.py` — minimo assoluto
- `examples/pen_sandbox/build_game.py` — pen + mouse
- `examples/mini_platformer/build_game.py` — gravità + jump
- `examples/coin_dash/build_game.py` — arcade completo (stile di riferimento)

Smoke test: `python3 scripts/smoke_test.py`

## Reverse engineering .sb3 (non leggere mai project.json a mano)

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

Ordine economico: `info` → `tree` → `flow` → `show` solo sugli script necessari.

## References (carica SOLO quello che ti serve)

| Bisogno | File |
|---------|------|
| API pubblica builder/assets | `references/api.md` |
| Firme blocchi core | `references/opcode-catalog.md` |
| Pattern di gioco (platformer, cloni, menu…) | `references/game-recipes.md` |
| Estensioni TW/PM | `references/extensions.md` |
| Formato sb3 interno | `references/sb3-format.md` |
| Come leggere output di inspect | `references/reverse-engineering.md` |

Non caricare i reference interi. Apri la sezione rilevante.

## Errori tipici (memorizza)

1. Sprite senza costume → BuilderError
2. Script senza hat → BuilderError
3. Cap block (`control_stop`, `delete_this_clone`) con blocchi sotto
4. Stesso Block object riusato in due input (crea copie)
5. Prefissi plurali `events_*` / `operators_*` → Unknown extension
6. FIELD vs menu shadow (vedi catalogo)
7. Variabile: FIELD nei `data_*`, primitive `p.var()` altrove
8. Rotazione: default "all around" → per platformer usa `rotationStyle="left-right"` o `"don't rotate"`
9. Estensioni: dichiara con `p.use_extension("id")` se serve
