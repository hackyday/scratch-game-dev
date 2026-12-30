# Extensions — Scratch, TurboWarp, PenguinMod

Extension opcodes are `<extId>_<opcode>`. The ID goes into the
`project.json.extensions` list (the builder detects it from prefixes; for IDs
with underscores call `p.use_extension(id)`). Compatibility: **vanilla Scratch
ignores unknown extensions** (blocks remain inert); TurboWarp and
PenguinMod load their own from gallery/URL when you open the project.

## Vanilla Scratch (built-in, safe everywhere)

| ID | Use in games |
|---|---|
| pen | minimaps, trails, free drawing, radar |
| music | melodies with MIDI notes without audio files |
| videoSensing | webcam games |
| text2speech | voices (Italian: `text2speech_setVoice` menu "Italian") |
| translate | localization |
| makeymakey | physical controls |

TurboWarp built-in extras: **`tw`** (last key pressed, mouse button down),
**`procedures_enable_return`** (custom block with return value).
TurboWarp core ALWAYS also has: `control_while`, `control_for_each`,
`looks_hideallsprites`, `operator_contains`, stage up to 1024x960, configurable
fps, compiler. The "Faster mode" monitor = `turbo`.

## TurboWarp gallery (extensions.turbowarp.org — loaded via URL at load)

| ID | Use in games |
|---|---|
| gamepad | joystick controls (gamepad_getAxis, _buttonIsDown) |
| pointerlock | FPS-style mouse (pointerlock_getMouseMovement) |
| box2d | full 2D physics |
| stretch | stretchable sprites (stretch_setStretch) |
| penplus | pen with advanced sprites/curves |
| runtime-options | runtime options from project (runtime-options_setInterpreter) |
| local-storage | persistent saves (`ls_setValue`/`ls_getValue`) |
| files | read/write user files |
| clipboard, navigator, cursor, iframe, fetch | web utilities |
| sound (TW) | mic/audio recording |
| utilities (TW) | extra operators |
| bitwise | bit operations (raspberry) |
| cloudlink | multiplayer via WebSocket |
| gamejolt, itchio, steamworks | store integrations |

## PenguinMod (penguinmod.com — built-in in their VM)

Exact IDs (from PenguinMod-Vm source `src/extensions/`). Most useful for games:

| ID | Use |
|---|---|
| gameutils | game utilities (device?) — suite for games |
| jg_runtime | runtime: static offset, render mode, FPS reporting |
| jg_timers | many parallel timers (jg_timers_startTimer...) |
| jg_tween | smooth animations (tween_moveTo...) |
| jg_pathfinding | A* pathfinding on grid |
| jg_clones | advanced clone info/management |
| jg_easySave | simple saves (easySave_setValue) |
| jg_json | full JSON (json_set, json_get) |
| jg_files | local file system |
| jg_animation | sprite animations |
| jg_audio | 3D/pitch audio |
| jg_3d / fr_3d | 3D |
| jg_javascript / sp_javascriptV2 | exec JS (careful) |
| pm_motionExpansion / pm_operatorsExpansion / pm_sensingExpansion / pm_eventsExpansion / pm_controlsExpansion | PM base block extensions |
| pm_camera | webcam/camera control |
| gsa_canvas / theshovel_canvasEffects | canvas effects |
| xeltalliv_clippingblending | clipping & blending (also TW) |
| gsa_tempVars / lily_tempVars2 / gsa_objectVars | temporary variables |
| jwArray / jwNum / jwColor / jwVector / jwLambda | math utilities |
| iyg_perlin_noise | perlin noise (terrain gen!) |
| jg_prism / jg_shaders | shader effects |
| jg_debugging / jg_dev | console |

Full live list: https://github.com/PenguinMod/PenguinMod-Vm/tree/develop/src/extensions  
PM block docs: https://docs.penguinmod.com

## Rules for AI code

1. **Default vanilla.** Switch to TurboWarp only if a recipe requires it
   (saves, while, return, large stage). PenguinMod only on explicit request.
2. Do not invent extension opcodes without verifying the ID in the catalog above
   or in the live gallery. A wrong opcode = dead block in the project.
3. For extensions with underscores in the ID (`jg_3d`, `pm_motionExpansion`,
   `runtime-options`) ALWAYS use `p.use_extension("jg_3d")` before the build.
4. Does the TurboWarp packager resolve gallery/PM extensions by itself? NO: it
   only resolves those from extensions.turbowarp.org; PM ones require opening in
   PenguinMod (or providing the extension URL).
5. Cloud variables (simple multiplayer): `p.variable("score", cloud=True)`
   on the Stage — they only work on hosted Scratch/TurboWarp, not in standalone HTML.
