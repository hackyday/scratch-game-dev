# Changelog

## 2026-12-28 — API docs, esempi minimi, smoke test, fix validator

- `references/api.md` — superficie pubblica di `sb3_builder` + `assets` (fonte di verità per gli agenti)
- Esempi nuovi: `hello`, `mini_platformer`, `pen_sandbox`
- `scripts/smoke_test.py` — build + validate di tutti gli esempi
- `validate_sb3.py` — aggiunti opcode mancanti (`looks_show`, `looks_setsizeto`, `looks_seteffectto`, `looks_say`…)
- SKILL.md / README aggiornati

## 2026-12-27 — Token-efficient + fast install

- SKILL.md snellito (~12 KB → ~5 KB), path dinamici, progressive disclosure
- `.gitignore`: niente `node_modules` / `__pycache__` / `.sb3` generati
- Rimossi `node_modules` e lockfile dal tree

## 2026-11-19

- validate: KNOWN_OPCODES ~170
- coin_dash fix opcode
- sb3_inspect: diff, import, explain, .sprite3
