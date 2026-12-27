# scratch-game-dev

Skill per generare giochi Scratch (`.sb3`) interamente via codice — senza editor.

## Install veloce (agenti / Claude / Cursor)

```bash
git clone --depth 1 https://github.com/hackyday/scratch-game-dev.git
# oppure copia solo la cartella skill
```

Niente `npm install` necessario per generare e validare `.sb3`.  
Solo se vuoi l’HTML giocabile:

```bash
cd scratch-game-dev/scripts
npm install --omit=dev --no-fund --no-audit
```

## Uso

Leggi `SKILL.md`. L’entry point è:

```python
import sys, os
sys.path.insert(0, "path/to/scratch-game-dev/scripts")
import sb3_builder as S
import assets as A
# ... vedi SKILL.md e examples/coin_dash/build_game.py
```

## Struttura

```
SKILL.md                 # istruzioni (caricate dall’agente)
scripts/
  sb3_builder.py         # builder del formato sb3
  assets.py              # generatori SVG + SFX WAV
  validate_sb3.py
  sb3_inspect.py         # reverse engineering senza aprire project.json
  package_html.js        # opzionale → HTML standalone
references/              # apri solo se serve (progressive disclosure)
examples/coin_dash/      # gioco completo di riferimento
```
