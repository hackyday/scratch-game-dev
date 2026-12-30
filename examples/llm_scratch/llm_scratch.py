#!/usr/bin/env python3
"""LLM (architettura Llama) che gira SOLO con blocchi Scratch.

Uso (metti questo file dentro la cartella scratch-game-dev):
    pip install numpy huggingface_hub
    python llm_scratch.py                      # SmolLM2-135M-Instruct -> llm.sb3
Apri llm.sb3 con TurboWarp Desktop e premi la bandierina.
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for d in (os.path.join(HERE, "..", "..", "scripts"), os.path.join(HERE, "scripts"),
          os.path.join(HERE, "scratch-game-dev", "scripts"),
          os.environ.get("SCRATCH_SKILL", "") + "/scripts"):
    sys.path.append(d)
import sb3_builder as S

CHARS = ([chr(i) for i in range(32, 127)] +
         list("àèéìíòóùúÀÈÉÌÒÙçÇñÑäöüÄÖÜßâêîôûëï’‘“”–—…€°«»"))


def byte_decoder():
    """Mappa carattere -> byte usata dai tokenizer BPE stile GPT-2."""
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    out = {chr(b): b for b in bs}
    n = 0
    for b in range(256):
        if b not in bs:
            out[chr(256 + n)] = b
            n += 1
    return out


PACK = 6   # pesi int8 per ogni numero (48 bit, esatti nei double di Scratch)


def encode_rows(mat):
    """int8 con scala per riga; 6 pesi (valore+128) impacchettati in un numero."""
    mat = np.asarray(mat, np.float32)
    sc = np.maximum(np.abs(mat).max(axis=1), 1e-8) / 127.0
    q = (np.clip(np.rint(mat / sc[:, None]), -127, 127).astype(np.int16) + 128).astype(np.uint8)
    q = np.pad(q, ((0, 0), (0, -q.shape[1] % PACK)))      # riempimento = 0, non conta
    mul = np.uint64(256) ** np.arange(PACK, dtype=np.uint64)
    nums = q.reshape(len(q), -1, PACK).astype(np.uint64) @ mul
    return nums.tolist(), [float(f"{x:.6g}") for x in sc]


# ------------------------------------------------------------------ blocchi
def build(cfg, tensor, vocab, merges, ids, path, max_new=40, vocab_out=0):
    H, I, NL = cfg["H"], cfg["I"], cfg["layers"]
    NH, NKV, HD, CTX = cfg["heads"], cfg["kv_heads"], cfg["head_dim"], cfg["ctx"]
    V, KVW, QW = cfg["vocab"], cfg["kv_heads"] * cfg["head_dim"], cfg["heads"] * cfg["head_dim"]
    assert QW == H, "dimensioni non supportate"
    VO = min(vocab_out or V, V)              # token che il modello puo' generare

    W, WS, RO, NW = [], [], [], []

    def add(name):
        rows, sc = encode_rows(tensor(name))
        for r in rows:
            RO.append(len(W) + 1)
            W.extend(r)
        WS.extend(sc)

    print("pesi: embedding", flush=True)
    add("model.embed_tokens.weight")
    for l in range(NL):
        print(f"pesi: strato {l + 1}/{NL}", flush=True)
        pre = f"model.layers.{l}."
        for n in ("self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj",
                  "self_attn.o_proj", "mlp.gate_proj", "mlp.up_proj", "mlp.down_proj"):
            add(pre + n + ".weight")
        for n in ("input_layernorm", "post_attention_layernorm"):
            NW.extend(float(f"{x:.6g}") for x in tensor(pre + n + ".weight"))
    NW.extend(float(f"{x:.6g}") for x in tensor("model.norm.weight"))
    LR = H + KVW + KVW + H + I + I + H          # righe per strato
    head_row = 1
    if not cfg["tied"]:
        head_row = len(WS) + 1
        add("lm_head.weight")

    p = S.Project()
    st = p.stage
    blank = '<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"></svg>'
    st.costume('<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360">'
               '<rect width="480" height="360" fill="#101828"/></svg>',
               name="bg", rotation_center=(240, 180))
    sp = p.sprite("LLM", visible=False)
    sp.costume(blank, name="§sconosciuto", rotation_center=(1, 1))
    hexchars = ["x3f"]
    for c in CHARS:
        sp.costume(blank, name=c, rotation_center=(1, 1))
        hexchars.append("x" + c.encode().hex())

    def L(name, items=()):
        p.list(name, list(items))

    def Var(name, val=0):
        p.variable(name, val)

    L("W", W); L("WS", WS); L("RO", RO); L("NW", NW)
    L("VOC", ["x" + h for h in vocab]); L("MERGES", merges); L("HEXCHARS", hexchars)
    L("KC", [0] * (NL * CTX * KVW)); L("VC", [0] * (NL * CTX * KVW))
    L("IN", [0] * max(I, H)); L("OUT", [0] * max(V, I, H))
    for n, size in (("x", H), ("q", H), ("z", H), ("g", I), ("att", CTX),
                    ("tk", KVW), ("tv", KVW), ("cos", HD // 2), ("sin", HD // 2)):
        L(n, [0] * size)
    theta = cfg["theta"]
    L("FREQ", [float(np.degrees(theta ** (-2 * i / HD))) for i in range(HD // 2)])
    for n in ("PRE", "MID", "END"):
        L(n, ids[n])
    for n in ("prompt", "piece", "recent", "chat"):
        L(n)
    Var("temperatura", 0); Var("penalita", 1.2); Var("max_token", max_new)
    Var("stato", "pronto")

    # --- scorciatoie
    def V_(n):
        return p.var(n)

    def N(x):
        if isinstance(x, (int, float)):
            return S.v(x)
        if isinstance(x, str):
            return S.s(x)
        return x

    def lf(n):
        return {"LIST": p.listref(n)[1:]}

    def vf(n):
        return {"VARIABLE": p.var(n)[1:]}

    def op(code, a, b):
        return S.blk("operator_" + code, NUM1=N(a), NUM2=N(b))

    add_ = lambda a, b: op("add", a, b)
    sub = lambda a, b: op("subtract", a, b)
    mul = lambda a, b: op("multiply", a, b)
    div = lambda a, b: op("divide", a, b)
    join = lambda a, b: S.blk("operator_join", STRING1=N(a), STRING2=N(b))
    letter = lambda i, s: S.blk("operator_letter_of", LETTER=N(i), STRING=N(s))
    length = lambda s: S.blk("operator_length", STRING=N(s))
    mop = lambda f, a: S.blk("operator_mathop", NUM=N(a), fields={"OPERATOR": [f, None]})
    cmp = lambda c, a, b: S.blk("operator_" + c, OPERAND1=N(a), OPERAND2=N(b))
    gt = lambda a, b: cmp("gt", a, b)
    lt = lambda a, b: cmp("lt", a, b)
    eq = lambda a, b: cmp("equals", a, b)
    or_ = lambda a, b: S.blk("operator_or", OPERAND1=a, OPERAND2=b)
    and_ = lambda a, b: S.blk("operator_and", OPERAND1=a, OPERAND2=b)
    not_ = lambda a: S.blk("operator_not", OPERAND=a)
    item = lambda n, i: S.blk("data_itemoflist", INDEX=N(i), fields=lf(n))
    find = lambda n, x: S.blk("data_itemnumoflist", ITEM=N(x), fields=lf(n))
    size = lambda n: S.blk("data_lengthoflist", fields=lf(n))
    put = lambda n, i, x: S.blk("data_replaceitemoflist", INDEX=N(i), ITEM=N(x), fields=lf(n))
    push = lambda n, x: S.blk("data_addtolist", ITEM=N(x), fields=lf(n))
    drop = lambda n, i: S.blk("data_deleteoflist", INDEX=N(i), fields=lf(n))
    clear = lambda n: S.blk("data_deletealloflist", fields=lf(n))
    setv = lambda n, x: S.blk("data_setvariableto", VALUE=N(x), fields=vf(n))
    inc = lambda n, x=1: S.blk("data_changevariableby", VALUE=N(x), fields=vf(n))
    rep = lambda n, *b: S.blk("control_repeat", TIMES=N(n), SUBSTACK=S.seq(*b))
    until = lambda c, *b: S.blk("control_repeat_until", CONDITION=c, SUBSTACK=S.seq(*b))
    if_ = lambda c, *b: S.blk("control_if", CONDITION=c, SUBSTACK=S.seq(*b))
    ife = lambda c, a, b: S.blk("control_if_else", CONDITION=c,
                                SUBSTACK=S.seq(*a), SUBSTACK2=S.seq(*b))
    costume = lambda x: S.blk("looks_switchcostumeto",
                              COSTUME=x if isinstance(x, S.Block) else N(x))
    costume_num = lambda: S.blk("looks_costumenumbername", fields={"NUMBER_NAME": ["number", None]})
    costume_name = lambda: S.blk("looks_costumenumbername", fields={"NUMBER_NAME": ["name", None]})

    def define(name, *body):
        cb = sp.custom_block(name, warp=True)
        sp.script(cb.hat, *body)
        return lambda: sp.call(cb)

    def loop(var, n, *body):
        """var va da 0 a n-1."""
        return S.seq(setv(var, 0), rep(n, *body, inc(var)))

    def one(var):
        return add_(V_(var), 1)

    # --- prodotto matrice (righe di W da mrow) x vettore IN -> OUT
    def unpack(*use):
        """estrae i 6 pesi da n: per ognuno t = n mod 256, c += 1, usa t."""
        out = []
        for _ in range(PACK):
            out += [setv("t_", op("mod", V_("n_"), 256)), inc("c")]
            out += [u() for u in use]
            out += [setv("n_", div(sub(V_("n_"), V_("t_")), 256))]
        return out

    groups = lambda n: mop("ceiling", div(n, PACK))
    matvec = define(
        "matvec",
        setv("sumx", 0),
        loop("c", V_("mcols"), inc("sumx", item("IN", one("c")))),
        loop("r", V_("mrows"),
             setv("wp", item("RO", add_(V_("mrow"), V_("r")))),
             setv("acc", 0), setv("c", 0),
             rep(groups(V_("mcols")),
                 setv("n_", item("W", V_("wp"))), inc("wp"),
                 *unpack(lambda: inc("acc", mul(V_("t_"), item("IN", V_("c")))))),
             put("OUT", one("r"), mul(item("WS", add_(V_("mrow"), V_("r"))),
                                      sub(V_("acc"), mul(128, V_("sumx")))))))

    def mv(row, rows, cols):
        return S.seq(setv("mrow", row), setv("mrows", rows), setv("mcols", cols), matvec())

    # RMSNorm: x -> IN, pesi NW da noff
    norm = define(
        "norm",
        setv("acc", 0),
        loop("i", H, inc("acc", mul(item("x", one("i")), item("x", one("i"))))),
        setv("acc", div(1, mop("sqrt", add_(div(V_("acc"), H), cfg["eps"])))),
        loop("i", H, put("IN", one("i"), mul(mul(item("x", one("i")), V_("acc")),
                                              item("NW", add_(V_("noff"), one("i")))))))

    # RoPE stile HF (rotate_half) su q, tk
    def rope(name, width):
        ia = lambda: add_(V_("base"), one("i"))
        ib = lambda: add_(ia(), HD // 2)
        return loop("h", width // HD,
                    setv("base", mul(V_("h"), HD)),
                    loop("i", HD // 2,
                         setv("a", item(name, ia())), setv("b", item(name, ib())),
                         put(name, ia(), sub(mul(V_("a"), item("cos", one("i"))),
                                             mul(V_("b"), item("sin", one("i"))))),
                         put(name, ib(), add_(mul(V_("b"), item("cos", one("i"))),
                                              mul(V_("a"), item("sin", one("i")))))))

    def cache_index():   # inizio in KC/VC della testa kv, posizione j
        return add_(mul(add_(mul(V_("l"), CTX), V_("j")), KVW), mul(V_("kvh"), HD))

    repk = NH // NKV
    attention = define(
        "attention",
        loop("h", NH,
             setv("kvh", mop("floor", div(V_("h"), repk))),
             setv("base", mul(V_("h"), HD)),
             setv("max", -1e30),
             loop("j", add_(V_("pos"), 1),
                  setv("k", cache_index()), setv("acc", 0),
                  loop("i", HD, inc("acc", mul(item("q", add_(V_("base"), one("i"))),
                                               item("KC", add_(V_("k"), one("i")))))),
                  setv("acc", div(V_("acc"), float(np.sqrt(HD)))),
                  put("att", one("j"), V_("acc")),
                  if_(gt(V_("acc"), V_("max")), setv("max", V_("acc")))),
             setv("sum", 0),
             loop("j", add_(V_("pos"), 1),
                  setv("acc", mop("e ^", sub(item("att", one("j")), V_("max")))),
                  put("att", one("j"), V_("acc")), inc("sum", V_("acc"))),
             loop("i", HD, put("z", add_(V_("base"), one("i")), 0)),
             loop("j", add_(V_("pos"), 1),
                  setv("k", cache_index()),
                  setv("acc", div(item("att", one("j")), V_("sum"))),
                  loop("i", HD,
                       setv("t", add_(V_("base"), one("i"))),
                       put("z", V_("t"), add_(item("z", V_("t")),
                                              mul(V_("acc"), item("VC", add_(V_("k"), one("i"))))))))))

    lbase = lambda off: add_(V_("lrow"), off)
    copy = lambda dst, src, n: loop("i", n, put(dst, one("i"), item(src, one("i"))))
    residual = loop("i", H, put("x", one("i"), add_(item("x", one("i")), item("OUT", one("i")))))
    residual2 = loop("i", H, put("x", one("i"), add_(item("x", one("i")), item("OUT", one("i")))))

    def store(dst, src):
        return S.seq(setv("k", mul(add_(mul(V_("l"), CTX), V_("pos")), KVW)),
                     loop("i", KVW, put(dst, add_(V_("k"), one("i")), item(src, one("i")))))

    layer = define(
        "layer",
        setv("lrow", add_(V + 1, mul(V_("l"), LR))),
        setv("noff", mul(V_("l"), 2 * H)), norm(),
        mv(lbase(0), H, H), copy("q", "OUT", H), rope("q", H),
        mv(lbase(H), KVW, H), copy("tk", "OUT", KVW), rope("tk", KVW), store("KC", "tk"),
        mv(lbase(H + KVW), KVW, H), copy("tv", "OUT", KVW), store("VC", "tv"),
        attention(),
        copy("IN", "z", H),
        mv(lbase(H + 2 * KVW), H, H), residual,
        setv("noff", add_(mul(V_("l"), 2 * H), H)), norm(),
        mv(lbase(2 * H + 2 * KVW), I, H),
        loop("i", I, setv("a", item("OUT", one("i"))),
             put("g", one("i"), div(V_("a"), add_(1, mop("e ^", sub(0, V_("a"))))))),
        mv(lbase(2 * H + 2 * KVW + I), I, H),
        loop("i", I, put("IN", one("i"), mul(item("g", one("i")), item("OUT", one("i"))))),
        mv(lbase(2 * H + 2 * KVW + 2 * I), H, I), residual2)

    forward = define(
        "forward",
        setv("wp", item("RO", one("tok"))), setv("acc", item("WS", one("tok"))), setv("c", 0),
        rep(groups(H),
            setv("n_", item("W", V_("wp"))), inc("wp"),
            *unpack(lambda: put("x", V_("c"), mul(V_("acc"), sub(V_("t_"), 128))))),
        loop("i", HD // 2,
             setv("a", mul(V_("pos"), item("FREQ", one("i")))),
             put("cos", one("i"), mop("cos", V_("a"))),
             put("sin", one("i"), mop("sin", V_("a")))),
        loop("l", NL, setv("stato", join("strato ", one("l"))), layer()),
        if_(eq(V_("serve_logit"), 1),
            setv("noff", 2 * H * NL), norm(), mv(head_row, VO, H)))

    sample = define(
        "sample",
        loop("i", size("recent"),
             setv("k", add_(item("recent", one("i")), 1)),
             setv("a", item("OUT", V_("k"))),
             ife(gt(V_("a"), 0), [put("OUT", V_("k"), div(V_("a"), V_("penalita")))],
                 [put("OUT", V_("k"), mul(V_("a"), V_("penalita")))])),
        setv("max", -1e30), setv("tok", ids["eos"]),
        loop("i", VO,
             setv("a", item("OUT", one("i"))),
             if_(gt(V_("temperatura"), 0),
                 setv("a", sub(div(V_("a"), V_("temperatura")),
                               mop("ln", sub(0, mop("ln", S.blk(
                                   "operator_random", FROM=S.s("0.000001"),
                                   TO=S.s("0.999999")))))))),
             if_(gt(V_("a"), V_("max")), setv("max", V_("a")), setv("tok", V_("i")))),
        push("recent", V_("tok")),
        if_(gt(size("recent"), 32), drop("recent", 1)))

    # --- tokenizer: testo in IN_testo -> aggiunge id a "prompt"
    bpe = define(
        "bpe",
        setv("best", 1),
        until(eq(V_("best"), 0),
              setv("best", 0),
              loop("i", sub(size("piece"), 1),
                   setv("k", find("MERGES", join("x", join(item("piece", one("i")),
                                                           join(" ", item("piece", add_(V_("i"), 2))))))),
                   if_(and_(gt(V_("k"), 0), or_(eq(V_("best"), 0), lt(V_("k"), V_("best")))),
                       setv("best", V_("k")), setv("t", one("i")))),
              if_(gt(V_("best"), 0),
                  put("piece", V_("t"), join(item("piece", V_("t")), item("piece", add_(V_("t"), 1)))),
                  drop("piece", add_(V_("t"), 1)))),
        setv("i", 0),
        rep(size("piece"),
            inc("i"),
            setv("k", find("VOC", join("x", item("piece", V_("i"))))),
            if_(gt(V_("k"), 0), push("prompt", sub(V_("k"), 1)))),
        clear("piece"))

    letters = "abcdefghijklmnopqrstuvwxyzàèéìíòóùúçñäöüßâêîôûëï"
    encode = define(
        "encode",
        clear("piece"), setv("prima", -1), setv("n", 0),
        rep(length(V_("testo")),
            inc("n"),
            setv("ch", letter(V_("n"), V_("testo"))),
            setv("classe", 3),
            if_(eq(V_("ch"), " "), setv("classe", 0)),
            if_(S.blk("operator_contains", STRING1=N(letters), STRING2=V_("ch")), setv("classe", 1) ),
            if_(S.blk("operator_contains", STRING1=S.s("0123456789"), STRING2=V_("ch")), setv("classe", 2)),
            if_(eq(V_("ch"), " "), setv("classe", 0)),
            # nuovo pezzo se cambia tipo (lo spazio si attacca alla parola dopo)
            if_(and_(gt(size("piece"), 0),
                     or_(eq(V_("classe"), 2),
                         and_(not_(eq(V_("classe"), V_("prima"))), not_(eq(V_("prima"), 0))))),
                bpe()),
            setv("prima", V_("classe")),
            costume("§sconosciuto"), costume(V_("ch")),
            setv("hex", item("HEXCHARS", costume_num())),
            # da "x..." a byte singoli
            setv("p", 2),
            rep(div(sub(length(V_("hex")), 1), 2),
                push("piece", join(letter(V_("p"), V_("hex")), letter(add_(V_("p"), 1), V_("hex")))),
                inc("p", 2))),
        if_(gt(size("piece"), 0), bpe()))

    # byte del token -> testo (UTF-8 accumulato in "buf")
    decode = define(
        "decode",
        setv("hex", item("VOC", one("tok"))),
        setv("p", 2),
        rep(div(sub(length(V_("hex")), 1), 2),
            setv("ch", join(letter(V_("p"), V_("hex")), letter(add_(V_("p"), 1), V_("hex")))),
            inc("p", 2),
            if_(eq(length(V_("buf")), 0),
                setv("serve", 1),
                setv("a", join("0x", V_("ch"))),
                if_(gt(V_("a"), 191), setv("serve", 2)),
                if_(gt(V_("a"), 223), setv("serve", 3)),
                if_(gt(V_("a"), 239), setv("serve", 4))),
            setv("buf", join(V_("buf"), V_("ch"))),
            if_(not_(lt(length(V_("buf")), mul(V_("serve"), 2))),
                setv("k", find("HEXCHARS", join("x", V_("buf")))),
                ife(gt(V_("k"), 0),
                    [costume(V_("k")), setv("risposta", join(V_("risposta"), costume_name()))],
                    [ife(eq(join("x", V_("buf")), "x0a"),
                         [setv("risposta", join(V_("risposta"), " "))],
                         [setv("risposta", join(V_("risposta"), "?"))])]),
                setv("buf", ""))))

    def push_all(src):
        return loop("m", size(src), push("prompt", item(src, one("m"))))

    reset = [setv("pos", 0), clear("recent")]
    chat_line = lambda: put("chat", size("chat"), join("AI: ", V_("risposta")))

    sp.script(
        S.when_flag(),
        clear("chat"), *reset,
        push("chat", "Scrivi qui sotto (meglio in inglese)."),
        S.blk("control_forever", SUBSTACK=S.seq(
            setv("stato", "pronto"),
            S.blk("sensing_askandwait", QUESTION=S.s("Tu:")),
            setv("testo", S.blk("sensing_answer")),
            push("chat", join("Tu: ", V_("testo"))), push("chat", "AI: ..."),
            clear("prompt"),
            setv("risposta", ""), setv("buf", ""),
            if_(gt(V_("pos"), 0), push_all("END")),
            push_all("PRE"), encode(), push_all("MID"),
            if_(gt(add_(V_("pos"), add_(size("prompt"), V_("max_token"))), CTX),
                *[setv("pos", 0), clear("recent")],
                # memoria piena: ricomincia la conversazione
                clear("prompt"), push_all("PRE"), encode(), push_all("MID")),
            ife(gt(add_(size("prompt"), V_("max_token")), CTX),
                [setv("risposta", "(messaggio troppo lungo)"), chat_line()],
                [
                    setv("serve_logit", 0), setv("letti", 0),
                    rep(size("prompt"),
                        inc("letti"),
                        setv("tok", item("prompt", V_("letti"))),
                        if_(eq(V_("letti"), size("prompt")), setv("serve_logit", 1)),
                        forward(), inc("pos")),
                    setv("fine", 0), setv("fatti", 0),
                    until(or_(eq(V_("fine"), 1), not_(lt(V_("fatti"), V_("max_token")))),
                          sample(), inc("fatti"),
                          ife(eq(V_("tok"), ids["eos"]),
                              [setv("fine", 1)],
                              [decode(), chat_line(), forward(), inc("pos")])),
                ]),
        )))

    p.monitors.append({"id": p.listref("chat")[2], "mode": "list",
                       "opcode": "data_listcontents", "params": {"LIST": "chat"},
                       "spriteName": None, "value": [], "width": 470, "height": 310,
                       "x": 5, "y": 5, "visible": True})
    p.monitor("stato", x=5, y=325)
    print("scrivo", path, flush=True)
    import warnings
    warnings.filterwarnings("ignore", message="Duplicate name")
    p.build(path)


# ------------------------------------------------------------------ modello HF
def load_hf(name):
    d = name
    if not os.path.isdir(d):
        from huggingface_hub import snapshot_download
        d = snapshot_download(name, allow_patterns=["*.json", "*.safetensors"])
    c = json.load(open(os.path.join(d, "config.json")))
    heads = c["num_attention_heads"]
    cfg = dict(
        H=c["hidden_size"], I=c["intermediate_size"], layers=c["num_hidden_layers"],
        heads=heads, kv_heads=c.get("num_key_value_heads", heads),
        head_dim=c.get("head_dim") or c["hidden_size"] // heads,
        vocab=c["vocab_size"], eps=c.get("rms_norm_eps", 1e-5),
        theta=c.get("rope_theta") or (c.get("rope_parameters") or {}).get("rope_theta", 10000),
        tied=c.get("tie_word_embeddings", False))

    index = {}
    for f in sorted(os.listdir(d)):
        if f.endswith(".safetensors"):
            fp = os.path.join(d, f)
            with open(fp, "rb") as fh:
                n = int.from_bytes(fh.read(8), "little")
                head = json.loads(fh.read(n))
            for k, m in head.items():
                if k != "__metadata__":
                    index[k] = (fp, 8 + n + m["data_offsets"][0], m["dtype"], m["shape"])

    def tensor(k):
        fp, off, dtype, shape = index[k]
        t = {"F32": "<f4", "F16": "<f2", "BF16": "<u2"}[dtype]
        a = np.fromfile(fp, t, count=int(np.prod(shape)), offset=off)
        if dtype == "BF16":
            a = (a.astype(np.uint32) << 16).view(np.float32)
        return a.astype(np.float32).reshape(shape)

    tk = json.load(open(os.path.join(d, "tokenizer.json"), encoding="utf-8"))
    if tk["model"]["type"] != "BPE":
        sys.exit("serve un tokenizer BPE stile GPT-2 (es. SmolLM2)")
    dec = byte_decoder()
    hx = lambda s: bytes(dec[ch] for ch in s).hex()
    vocab = [""] * cfg["vocab"]
    for tok, i in tk["model"]["vocab"].items():
        if all(ch in dec for ch in tok):
            vocab[i] = hx(tok)
    specials = {a["content"]: a["id"] for a in tk["added_tokens"]}
    for i in specials.values():
        if i < len(vocab):
            vocab[i] = ""
    merges = []
    for m in tk["model"]["merges"]:
        a, b = m.split(" ") if isinstance(m, str) else m
        merges.append(f"x{hx(a)} {hx(b)}")
    if "<|im_start|>" not in specials:
        sys.exit("serve un modello chat con template ChatML (<|im_start|>)")
    s, e = specials["<|im_start|>"], specials["<|im_end|>"]
    by_hex = {h: i for i, h in enumerate(vocab) if h}
    rank = {m: r for r, m in enumerate(merges)}

    def enc(text):   # solo per i pezzi fissi del template
        out = []
        for part in text.split("\n"):
            sym = [f"{b:02x}" for b in part.encode()]
            while len(sym) > 1:
                r, i = min((rank.get(f"x{sym[i]} {sym[i+1]}", 10**9), i) for i in range(len(sym) - 1))
                if r == 10**9:
                    break
                sym[i:i + 2] = [sym[i] + sym[i + 1]]
            out += [by_hex[x] for x in sym] + [by_hex["0a"]]
        return out[:-1]

    ids = dict(PRE=[s] + enc("user\n"), MID=[e] + enc("\n") + [s] + enc("assistant\n"),
               END=[e] + enc("\n"), eos=e)
    return cfg, tensor, vocab, merges, ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="HuggingFaceTB/SmolLM2-135M-Instruct")
    ap.add_argument("--ctx", type=int, default=128, help="memoria in token")
    ap.add_argument("--max-new", type=int, default=40)
    ap.add_argument("--vocab-out", type=int, default=0,
                    help="genera solo tra i primi N token (es. 16000): piu' veloce")
    ap.add_argument("-o", "--out", default="llm.sb3")
    a = ap.parse_args()
    cfg, tensor, vocab, merges, ids = load_hf(a.model)
    cfg["ctx"] = a.ctx
    build(cfg, tensor, vocab, merges, ids, a.out, a.max_new, a.vocab_out)
    print(f"fatto: {a.out} ({os.path.getsize(a.out) / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
