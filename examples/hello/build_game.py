# -*- coding: utf-8 -*-
"""Minimal: flag → muovi e rimbalza. Vanilla Scratch."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
import sb3_builder as S
import assets as A

p = S.Project()
stage = p.stage
stage.costume(A.backdrop("#1a1a2e", "#16213e", style="stars"), name="bg",
              rotation_center=(240, 180))

ball = p.sprite("Ball", rotationStyle="all around")
ball.costume(A.ball("#ffcc00"), name="ball", rotation_center=(32, 32))
ball.script(
    S.when_flag(),
    S.blk("motion_gotoxy", X=S.v(0), Y=S.v(0)),
    S.blk("motion_pointindirection", DIRECTION=S.v(45)),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("motion_movesteps", STEPS=S.v(6)),
        S.blk("motion_ifonedgebounce"),
    )),
)
p.build(os.path.join(os.path.dirname(__file__), "hello.sb3"))
print("ok: hello.sb3")
