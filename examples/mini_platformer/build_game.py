# -*- coding: utf-8 -*-
"""Platformer minimo: frecce + gravità + piattaforma. Vanilla."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
import sb3_builder as S
import assets as A

p = S.Project()
stage = p.stage
stage.costume(A.backdrop("#0f2d5c", "#1a4a8a", style="grid"), name="bg",
              rotation_center=(240, 180))

vy = p.variable("vy", 0)
on_ground = p.variable("on_ground", 0)
p.monitor("vy", x=5, y=5)

player = p.sprite("Player", x=0, y=0, rotationStyle="left-right")
player.costume(A.character("#44aaee"), name="p", rotation_center=(32, 32))
player.sound(A.sfx_jump(), name="jump")

ground = p.sprite("Ground", x=0, y=-140, rotationStyle="don't rotate")
ground.costume(A.platform("#66aa44"), name="g", rotation_center=(32, 32))
ground.script(S.when_flag(), S.blk("looks_setsizeto", SIZE=S.v(400)))

player.script(
    S.when_flag(),
    S.blk("data_setvariableto", fields={"VARIABLE": ["vy", vy]}, VALUE=S.v(0)),
    S.blk("motion_gotoxy", X=S.v(-100), Y=S.v(40)),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("control_if", CONDITION=S.key_pressed("left arrow"), SUBSTACK=S.seq(
            S.blk("motion_changexby", DX=S.v(-5)),
            S.blk("motion_pointindirection", DIRECTION=S.v(-90)),
        )),
        S.blk("control_if", CONDITION=S.key_pressed("right arrow"), SUBSTACK=S.seq(
            S.blk("motion_changexby", DX=S.v(5)),
            S.blk("motion_pointindirection", DIRECTION=S.v(90)),
        )),
        S.blk("data_changevariableby", fields={"VARIABLE": ["vy", vy]}, VALUE=S.v(-0.8)),
        S.blk("motion_changeyby", DY=p.var("vy")),
        S.blk("control_if", CONDITION=S.lt(S.blk("motion_yposition"), S.v(-100)), SUBSTACK=S.seq(
            S.blk("motion_sety", Y=S.v(-100)),
            S.blk("data_setvariableto", fields={"VARIABLE": ["vy", vy]}, VALUE=S.v(0)),
            S.blk("data_setvariableto", fields={"VARIABLE": ["on_ground", on_ground]}, VALUE=S.v(1)),
        )),
        S.blk("control_if", CONDITION=S.blk("operator_and",
            OPERAND1=S.key_pressed("up arrow"),
            OPERAND2=S.equals(p.var("on_ground"), S.v(1))), SUBSTACK=S.seq(
            S.blk("data_setvariableto", fields={"VARIABLE": ["vy", vy]}, VALUE=S.v(12)),
            S.blk("data_setvariableto", fields={"VARIABLE": ["on_ground", on_ground]}, VALUE=S.v(0)),
            S.play_sound("jump"),
        )),
    )),
)
p.build(os.path.join(os.path.dirname(__file__), "mini_platformer.sb3"))
print("ok: mini_platformer.sb3")
