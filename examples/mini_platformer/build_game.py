"""Minimal platformer: arrows + gravity + platform. Vanilla."""
import os, sys
SKILL = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import sb3_builder as S
import assets as A

p = S.Project()
stage = p.stage
stage.costume(A.backdrop("#1b2f4b", "#335f9e", style="gradient"), name="bg",
              rotation_center=(240, 180))

player = p.sprite("Player", rotationStyle="don't rotate")
player.costume(A.character("#44cc44"), name="player", rotation_center=(32, 32))
player.sound(A.sfx_jump(), name="jump")
yvel = p.variable("yvel", 0)

GROUND = "#8855ff"

def play(name):
    return S.blk("sound_play", SOUND_MENU=S.menu("sound_sounds_menu",
                                                 {"SOUND_MENU": name}))

player.script(
    S.when_flag(),
    S.blk("motion_gotoxy", X=S.v(-180), Y=S.v(100)),
    S.blk("data_setvariableto", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(0)),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("data_changevariableby", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(-1)),
        S.blk("motion_changeyby", DY=p.var("yvel")),
        S.blk("control_if", CONDITION=S.touching_color(GROUND), SUBSTACK=S.seq(
            S.blk("data_setvariableto", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(0)),
            S.blk("control_if", CONDITION=S.key_pressed("space"), SUBSTACK=S.seq(
                S.blk("data_setvariableto", fields={"VARIABLE": ["yvel", yvel]}, VALUE=S.v(14)),
                play("jump"),
            )),
        )),
        S.blk("control_if", CONDITION=S.key_pressed("right arrow"), SUBSTACK=S.seq(
            S.blk("motion_changexby", DX=S.v(4)),
        )),
        S.blk("control_if", CONDITION=S.key_pressed("left arrow"), SUBSTACK=S.seq(
            S.blk("motion_changexby", DX=S.v(-4)),
        )),
    )),
)

# platform
plat = p.sprite("Platform", x=0, y=-80)
plat.costume(A.platform("#8855ff"), name="plat", rotation_center=(64, 16))

p.build("mini_platformer.sb3")
print("built mini_platformer.sb3")
