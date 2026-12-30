# Changelog

## 2026-12-28 — API docs, minimal examples, smoke test, validator fixes

- `references/api.md` — public surface of `sb3_builder` + `assets` (source of truth for agents)
- New examples: `hello`, `mini_platformer`, `pen_sandbox`
- `scripts/smoke_test.py` — build + validate all examples
- `validate_sb3.py` — added missing opcodes (`looks_show`, `looks_setsizeto`, `looks_seteffectto`, `looks_say`…)
- SKILL.md / README updated

## 2026-12-27 — Token-efficient + fast install

- SKILL.md slimmed (~12 KB → ~5 KB), dynamic paths, progressive disclosure
- `.gitignore`: no `node_modules` / `__pycache__` / generated `.sb3`
- Removed `node_modules` and lockfile from the tree

## 2026-11-19

- validate: KNOWN_OPCODES ~170
- coin_dash opcode fix
- sb3_inspect: diff, import, explain, .sprite3
