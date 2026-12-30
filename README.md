# scratch-game-dev

Skill to generate complete Scratch games (`.sb3`) entirely via code — no editor required.

## Quick install (agents / Claude / Cursor)

```bash
git clone --depth 1 https://github.com/hackyday/scratch-game-dev.git
```

No `npm install` needed to generate/validate `.sb3` files.  
Only required if you need playable HTML:

```bash
cd scratch-game-dev/scripts && npm install --omit=dev --no-fund --no-audit
```

## Quick usage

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

Full API: [`references/api.md`](references/api.md)  
Agent instructions: [`SKILL.md`](SKILL.md)

## Examples

| Folder | Description |
|--------|-------------|
| `examples/hello` | Minimal (flag + bounce) |
| `examples/pen_sandbox` | Mouse drawing (pen) |
| `examples/mini_platformer` | Gravity + jump |
| `examples/coin_dash` | Complete arcade |
| `examples/grainforge` | Falling-sand & chemistry simulator |
| `examples/raytracer` | 3D ray tracer with shadows & reflections (pen) |
| `examples/countdown3d` | 3D holiday countdown (requires `fonttools` + Poppins Bold font) |
| `examples/la_conta` | First-person horror maze (requires `numpy`, `pillow`, DejaVu fonts) |
| `examples/la_veglia` | Raymarched horror game + test bot (requires `numpy`, `pillow`, `scipy`, DejaVu fonts; see `LEGGIMI.txt`) |
| `examples/llm_scratch` | Llama-architecture LLM in Scratch blocks (requires `numpy`, `huggingface_hub`) |

```bash
python3 scripts/smoke_test.py   # build + validate all examples
```

## Showcase

### Raytracer (`examples/raytracer`)
3D ray tracer running in Scratch (pen extension) with reflections, checkered floor, and soft shadows.

![Raytracer showcase](examples/raytracer/preview.webp)

### Countdown 3D (`examples/countdown3d`)
Extruded 3D holiday countdown with procedural themes generated from Python + `fonttools`.

![Countdown 3D showcase](examples/countdown3d/preview.webp)

### La Veglia (`examples/la_veglia`)
Raymarched horror game with procedural audio, custom HUD, and an automated `scratch-vm` test bot.

![La Veglia screens](examples/la_veglia/preview.webp)

<details>
<summary>All 15 raymarched scenes (mild horror imagery)</summary>

![La Veglia raymarched scenes](examples/la_veglia/renders.webp)

</details>

## Structure

```
SKILL.md
scripts/          sb3_builder, assets, validate, inspect, smoke_test
references/       api.md + catalogs (load only when needed)
examples/
```

## License

[MIT](LICENSE) © 2026 hackyday
