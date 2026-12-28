# -*- coding: utf-8 -*-
"""Pen: disegna seguendo il mouse. Richiede estensione pen (ok anche su scratch.mit.edu)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
import sb3_builder as S
import assets as A

p = S.Project()
p.use_extension("pen")
stage = p.stage
stage.costume(A.backdrop("#111111", "#222222", style="plain"), name="bg",
              rotation_center=(240, 180))

pen = p.sprite("Pen", visible=False, rotationStyle="don't rotate")
pen.costume(A.circle("#ffffff", size=8), name="dot", rotation_center=(4, 4))

pen.script(
    S.when_flag(),
    S.blk("pen_clear"),
    S.blk("pen_setPenSizeTo", SIZE=S.v(4)),
    S.blk("pen_setPenColorToColor", COLOR=S.color("#66ccff")),
    S.blk("control_forever", SUBSTACK=S.seq(
        S.blk("control_if", CONDITION=S.mouse_down(), SUBSTACK=S.seq(
            S.blk("motion_gotoxy", X=S.blk("sensing_mousex"), Y=S.blk("sensing_mousey")),
            S.blk("pen_penDown"),
        )),
        S.blk("control_if", CONDITION=S.blk("operator_not", OPERAND=S.mouse_down()), SUBSTACK=S.seq(
            S.blk("pen_penUp"),
        )),
    )),
)
pen.script(S.when_key("c"), S.blk("pen_clear"))
p.build(os.path.join(os.path.dirname(__file__), "pen_sandbox.sb3"))
print("ok: pen_sandbox.sb3")
