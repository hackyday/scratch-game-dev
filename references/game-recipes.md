# Game recipes — structured patterns for the builder

All recipes are pseudocode using the `sb3_builder.py` DSL. Copy them,
adapt them, paste them into your `build_game.py`. Stage coordinates: x ∈ [-240, 240],
y ∈ [-180, 180].

## 1. Platformer (basic physics)

Global variables: `yvel` (vertical velocity). Player sprite with
`rotationStyle="don't rotate"`.

```python
p = S.Project()
stage = p.stage
stage.costume(A.backdrop("#1b2f4b", "#335f9e", style="gradient"), name="bg",
              rotation_center=(240, 180))
player = p.sprite("Player", rotationStyle="don't rotate")
player.costume(A.character("#44cc44"), name="player", rotation_center=(32, 32))
player.sound(A.sfx_jump(), name="jump")
yvel = p.variable("yvel", 0)

GROUND = "#8855ff"  # platform color

def play(name):  # helper: play a sound by name
    return S.blk("sound_play", SOUND_MENU=S.menu("sound_sounds_menu",
                                                 {"SOUND_MENU": name}))

# physics loop: gravity + jump + movement
player.script(
    S.when_flag(),
    S.blk("motion_gotoxy", X=S.v(-180), Y=S.v(100)),
    S.blk("data_setvariableto", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(0)),
    S.blk("control_forever", SUBSTACK=S.seq(
        # gravity
        S.blk("data_changevariableby", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(-1)),
        S.blk("motion_changeyby", DY=p.var("yvel")),
        # jump: only if on ground (touching ground color)
        S.blk("control_if", CONDITION=S.touching_color(GROUND), SUBSTACK=S.seq(
            S.blk("data_setvariableto", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(0)),
            S.blk("control_if", CONDITION=S.key_pressed("space"), SUBSTACK=S.seq(
                S.blk("data_setvariableto", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(14)),
                play("jump"),
            )),
        )),
        # horizontal movement
        S.blk("control_if", CONDITION=S.key_pressed("right arrow"), SUBSTACK=S.seq(
            S.blk("motion_changexby", DX=S.v(4)),
        )),
        S.blk("control_if", CONDITION=S.key_pressed("left arrow"), SUBSTACK=S.seq(
            S.blk("motion_changexby", DX=S.v(-4)),
        )),
    )),
)
```

Platforms: static square sprites; ground is handled either with
`S.touching_color("#hex")` on the platform color, or with position
(`motion_yposition < threshold`). For multiple platforms use clones.

Solid ground in 3 blocks (after movement): if touching ground color,
climb until you no longer touch it:

```python
S.blk("control_repeat_until", CONDITION=S.blk("operator_not", OPERAND=S.touching_color("#8855ff")), SUBSTACK=S.seq(
    S.blk("motion_changeyby", DY=S.v(1)),
))
```

## 2. Shooting with clones (shooter)

`Bullet` sprite, small costume (`A.bullet()`), hidden (`sprite.visible=False`,
initial `sprite.hide()`).

```python
bullet = p.sprite("Bullet", visible=False)
bullet.costume(A.bullet(), name="bullet", rotation_center=(16, 16))

player.script(S.when_key("space"), S.blk("control_create_clone_of",
              CLONE_OPTION=S.menu("control_create_clone_of_menu",
                                  {"CLONE_OPTION": "Bullet"})))

bullet.script(S.blk("control_start_as_clone"),      # hat: no flag click
              S.blk("motion_goto", GO_TO=S.menu("motion_goto_menu", {"TO": "Player"})),
              S.blk("motion_pointtowards", TOWARDS=S.menu("motion_pointtowards_menu", {"TOWARDS": "_mouse_"})),
              S.blk("looks_show"),
              S.blk("control_forever", SUBSTACK=S.seq(
                  S.blk("motion_movesteps", STEPS=S.v(12)),
                  S.blk("control_if", CONDITION=S.touching("_edge_"), SUBSTACK=S.seq(
                      S.blk("control_delete_this_clone"))),
              )))
```

Note: `control_start_as_clone` is a hat; do NOT put blocks above it.
Fire rate: instead of `when_key`, use a loop that shoots every 0.2s
(`control_wait DURATION S.v(0.2)` + create clone).

## 3. Enemies that chase / random spawn

```python
enemy.script(S.blk("control_start_as_clone"),
    S.blk("motion_gotoxy", X=S.random(-200, 200), Y=S.random(50, 150)),
    S.blk("looks_show"),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("motion_pointtowards", TOWARDS=S.menu("motion_pointtowards_menu", {"TOWARDS": "Player"})),
        S.blk("motion_movesteps", STEPS=S.v(2)),
        S.blk("control_if", CONDITION=S.touching("Player"), SUBSTACK=S.seq(
            p.broadcast_send("hit"),
            S.blk("control_delete_this_clone"),
        )),
    )))
```

Spawn from stage every N seconds:

```python
stage.script(S.when_flag(), S.blk("control_forever", SUBSTACK=S.seq(
    S.blk("control_wait", DURATION=S.v(2)),
    S.blk("control_create_clone_of", CLONE_OPTION=S.menu("control_create_clone_of_menu",
                                                        {"CLONE_OPTION": "Enemy"})),
)))
```

## 4. Collectibles (coins)

```python
coin = p.sprite("Coin", visible=False)
coin.costume(A.coin(), name="coin", rotation_center=(32, 32))
coin.sound(A.sfx_coin(), name="coin")

score = p.variable("score", 0)
p.monitor("score")

# spawn coins at start
stage.script(S.when_flag(),
    S.blk("data_setvariableto", fields={"VARIABLE": ["score", score]}, VALUE=S.v(0)),
    *[S.blk("control_create_clone_of", CLONE_OPTION=S.menu("control_create_clone_of_menu",
                                                          {"CLONE_OPTION": "Coin"})) for _ in range(8)]
)

coin.script(S.blk("control_start_as_clone"),
    S.blk("motion_gotoxy", X=S.random(-200, 200), Y=S.random(-100, 100)),
    S.blk("looks_show"),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("control_if", CONDITION=S.touching("Player"), SUBSTACK=S.seq(
            S.blk("data_changevariableby", fields={"VARIABLE": ["score", score]}, VALUE=S.v(1)),
            S.blk("sound_play", SOUND_MENU=S.menu("sound_sounds_menu", {"SOUND_MENU": "coin"})),
            S.blk("control_delete_this_clone"),
        )),
    )))
```

## 5. Menu / game over / win

Use broadcasts + backdrop changes:

```python
stage.script(p.broadcast_receive("game over"),
    S.blk("looks_switchbackdropto", BACKDROP=S.menu("looks_backdrops", {"BACKDROP": "gameover"})),
    S.blk("sound_play", SOUND_MENU=S.menu("sound_sounds_menu", {"SOUND_MENU": "gameover"})),
    S.blk("control_stop", fields={"STOP_OPTION": "all"}),
)

stage.script(p.broadcast_receive("win"),
    S.blk("looks_switchbackdropto", BACKDROP=S.menu("looks_backdrops", {"BACKDROP": "win"})),
    S.blk("sound_play", SOUND_MENU=S.menu("sound_sounds_menu", {"SOUND_MENU": "win"})),
    S.blk("control_stop", fields={"STOP_OPTION": "all"}),
)
```

Or a dedicated Menu sprite with `when this sprite clicked` that sends `"start"`.

## 6. Visual effects (ghost, flash)

```python
S.blk("looks_seteffectto", fields={"EFFECT": ["GHOST", None]}, VALUE=S.v(50)),
S.blk("control_wait", DURATION=S.v(0.3)),
S.blk("looks_seteffectto", fields={"EFFECT": ["GHOST", None]}, VALUE=S.v(0)),
```

At the end of the game always `looks_cleargraphiceffects`.

## 7. Scrolling (camera follows player)

Global variable `scrollx`. Every scene sprite:
`motion_setx X = (my_x) - scrollx`. Player stays centered? No: player moves
and `scrollx` grows:

```python
player.script(S.when_flag(), S.blk("control_forever", SUBSTACK=S.seq(
    S.blk("control_if", CONDITION=S.key_pressed("right arrow"), SUBSTACK=S.seq(
        S.blk("data_changevariableby", fields={"VARIABLE": ["scrollx", scrollx]}, VALUE=S.v(4)),
    )),
)))
# background objects:
S.blk("motion_setx", X=S.blk("operator_add",
       OPERAND1=object_world_x, OPERAND2=S.blk("operator_subtract",
       OPERAND1=S.v(0), OPERAND2=p.var("scrollx"))))
```

## 8. Saving (TurboWarp) — local-storage extension

```python
p.use_extension("local-storage")
# save: ls_setValue VALUE=(string with join operator of values) KEY=S.s("save1")
S.blk("ls_setValue", KEY=S.s("save1"), VALUE=S.blk("operator_join",
    STRING1=p.var("score"), STRING2=S.s("|")))
# load:
S.blk("ls_getValue", KEY=S.s("save1"))   # reporter, KEY input
```

Vanilla: list `data_addtolist` + manual encoding — avoid it, prefer TurboWarp.

## 9. Cooldown / game timer

Built-in timer: `sensing_timer` + `sensing_resettimer`. Countdown:

```python
p.variable("timeleft", 60)
stage.script(S.when_flag(), S.blk("sensing_resettimer"),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("control_wait_until", CONDITION=S.gt(S.blk("sensing_timer"), S.v(1))),
        S.blk("sensing_resettimer"),
        S.blk("data_changevariableby", fields={"VARIABLE": ["timeleft", timeleft]}, VALUE=S.v(-1)),
        S.blk("control_if", CONDITION=S.lt(p.var("timeleft"), S.v(1)), SUBSTACK=S.seq(
            p.broadcast_send("game over")),
        ),
    )))
```

## 10. Final quality checklist (before delivery)

- [ ] Every sprite has costume + (where needed) sound, appropriate `rotationStyle`
- [ ] On start: reset variables, positions, effects, visibility (reset script on flag)
- [ ] Clones are deleted (edge/enemy/bullet) — no infinite clones
- [ ] Both win AND lose implemented (backdrop + sound + stop)
- [ ] Score monitored (`p.monitor`)
- [ ] Game is playable with max 3 keys (flag + arrows + space)
- [ ] validate_sb3.py: 0 errors; package_html.js: starts without exceptions
