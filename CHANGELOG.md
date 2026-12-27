# Changelog

## 2026-12-27 — Token-efficient + fast install

- **SKILL.md** riscritto e snellito (~12 KB → ~5 KB). Description corta, progressive disclosure, path dinamici (`SCRATCH_SKILL` / relative).
- **.gitignore** aggiunto: `node_modules`, `__pycache__`, `.sb3` generati, lockfile.
- Path hardcodati `/home/catto/...` e `~/.agents/...` rimossi.
- Install packager: `npm install --omit=dev --no-fund --no-audit` solo quando serve l'HTML.
- Esempio `examples/coin_dash` già usava path relativi (invariato).

> Nota: se `scripts/node_modules` è ancora presente nel tree, rimuovilo con:
> `git rm -r --cached scripts/node_modules scripts/package-lock.json && git commit -m "chore: drop committed node_modules"`

## 2026-11-19

### validate_sb3.py
- **KNOWN_OPCODES**: tabella di ~170 opcode core/menu/procedures. Typo → ERROR + suggerimento.

### examples/coin_dash
- Fix opcode `looks_setsize` → `looks_setsizeto`. Path di import relativo.

### sb3_inspect.py
- Nuovi comandi: `diff`, `import`, `explain`, supporto `.sprite3`, template scratchblocks extra, HINT di genere in `info`.
