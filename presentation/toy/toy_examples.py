#!/usr/bin/env python3
"""Hand-checkable toy versions of the two worked examples in the ANNABELL lecture.

The update rules are transcribed from src/ssm.cc so that the numbers shown on the
slides are exactly what the C++ neuron model would compute:

  nr::Activ   : A = B + sum_j w_j * o_j
  nr::Out     : o = 1 if A > 0 else 0              (Heaviside)
  nr::Hbbn    : w <- w + eta * (+1 - w)  if pre and post agree, else w + eta * (-1 - w)
  nr::AdjustB : B <- B + eta_B * (-A + EPS)  (EPS = 0.5, post neuron on)

Run:  python3 toy_examples.py      (prints Markdown tables used in slides/handout)
"""
import random

EPS = 0.5
H = lambda a: 1 if a > 0 else 0


# ---------------------------------------------------------------------------
# Example A, part 1 - gating: one "AND" neuron per copy path (fixed weights)
# ---------------------------------------------------------------------------
def gate_table():
    print("### A1. Gated copy CW -> WGCW (Annabell.cc: WGCW->SC(CW,1); FC(GetFlag,1); SB(-1.5))\n")
    print("| CW_j | GetFlag | A = CW_j + GetFlag - 1.5 | WGCW_j |")
    print("|---|---|---|---|")
    for cw in (0, 1):
        for g in (0, 1):
            a = cw + g - 1.5
            print(f"| {cw} | {g} | {a:+.1f} | {H(a)} |")
    print()


# ---------------------------------------------------------------------------
# Example A, part 2 - action neuron -> gatekeeper flags (fixed +-1 matrix, bias -0.5)
# ---------------------------------------------------------------------------
FLAGS = ["FlushWG", "WGFlag", "GetFlag", "RetrAs", "CurrPhIFlag", "NextPhIFlag",
         "CurrWGIFlag", "NextWGIFlag", "OutFlag"]
# rows copied (restricted to these flags) from el_act_matr in Annabell.cc
ACT2FLAG = {
    "NEXT_W":   [-1, -1, -1, -1, -1, +1, +1, -1, -1],
    "GET_W":    [-1, +1, +1, -1, +1, -1, -1, +1, -1],
    "FLUSH_WG": [+1, -1, -1, -1, +1, -1, -1, -1, -1],
    "RETR_AS":  [-1, -1, -1, +1, -1, -1, +1, -1, -1],
    "WG_OUT":   [-1, -1, -1, -1, +1, -1, -1, -1, +1],
}


def action_table():
    print("### A2. Action neuron -> gatekeeper neurons (ActFlags->SB(-0.5), weights +-1)\n")
    print("| action on | " + " | ".join(FLAGS) + " |")
    print("|---|" + "---|" * len(FLAGS))
    for act, row in ACT2FLAG.items():
        print(f"| {act} | " + " | ".join(str(H(w * 1 - 0.5)) for w in row) + " |")
    print()


# ---------------------------------------------------------------------------
# Example A, part 3 - one-shot DHL learning makes an exact-match detector
# ---------------------------------------------------------------------------
def dhl_demo():
    random.seed(1)
    x = [1, 0, 1, 0]  # pattern to store, e.g. a word code
    w = [round(random.uniform(-0.5, 0.5), 2) for _ in x]
    b = 0.0
    print("### A3. One-shot discrete Hebbian learning (nr::Hbbn + nr::AdjustB, eta = 1)\n")
    print(f"* stored pattern x = {x}, random initial weights w0 = {w}")
    # Hbbn with HWpar = 1: post neuron is the WTA winner (on)
    w = [1.0 if xi == 1 else -1.0 for xi in x]
    a = b + sum(wi * xi for wi, xi in zip(w, x))
    b = b + (-a + EPS)
    print(f"* after DHL: w = {w}; bias set so that A(x) = +0.5  ->  B = {b:+.1f}\n")
    print("| test input | A = B + w.x | fires? |")
    print("|---|---|---|")
    for t in ([1, 0, 1, 0], [1, 0, 0, 0], [1, 1, 1, 0], [0, 1, 0, 1]):
        a = b + sum(wi * ti for wi, ti in zip(w, t))
        print(f"| {t} | {a:+.1f} | {'yes' if H(a) else 'no'} |")
    print()


# ---------------------------------------------------------------------------
# Example B - state-action association = weighted k-NN (S4 Appendix)
# ---------------------------------------------------------------------------
# Simplified STM state: a set of active units, each with the weight W_max of its
# sub-network.  Word-slot units weight 1, comparison ("equal-word") units weight 3
# (cf. WkEqWG_W = 3 in AnnabellParams).
W = {"wk": 1, "cw": 1, "phi": 1, "wg": 1, "eq": 3}


def state(wk, phi, cw, wg, eq):
    s = {("wk", f"{w}@{i+1}") for i, w in enumerate(wk.split())}
    s |= {("phi", str(phi)), ("cw", cw or "-"), ("wg", wg or "-")}
    s |= {("eq", e) for e in eq}
    return s


def weight(s):
    return sum(W[k] for k, _ in s)


def overlap(s1, s2):
    return sum(W[k] for k, _ in s1 & s2)


# rewarded sequence (after RETR_AS) for "tell me a mammal", from traces/reward_mammal.txt
TRAIN_PH = "the dog is a mammal"
EQ_TRAIN = ["WkPh[5]==WG[1]"]  # 'mammal' in working phrase equals word-group word 1
train = [
    ("t10", state(TRAIN_PH, 0, None, "mammal", EQ_TRAIN), "W_FROM_WK"),
    ("t11", state(TRAIN_PH, 0, None, "mammal", EQ_TRAIN), "NEXT_W"),
    ("t12", state(TRAIN_PH, 1, "the", "mammal", EQ_TRAIN), "NEXT_W"),
    ("t13", state(TRAIN_PH, 2, "dog", "mammal", EQ_TRAIN), "FLUSH_WG"),
    ("t14", state(TRAIN_PH, 2, "dog", None, []), "GET_W"),
    ("t15", state(TRAIN_PH, 2, "dog", "dog", ["WkPh[2]==WG[1]"]), "NEXT_W"),
]


def knn_demo(K=5, copies=5):
    test = state("the turtle is a reptile", 2, "turtle", "reptile", ["WkPh[5]==WG[1]"])
    print("### B. Exploitation step: which action after retrieving 'the turtle is a reptile'?\n")
    print("Test state: WkPhB = *the turtle is a reptile*, PhI = 2, CW = *turtle*, "
          "WGB = *reptile*, comparison bit WkPh[5]==WG[1] on.\n")
    print("Activation of an ElActfSt neuron trained on state S_i (S4 Appendix, Eq. 13-14): "
          "y_i = 2*overlap_W(S_i, S) - U_test  =  U - d_W(S_i, S)\n")
    print("| neuron (copy of) | action it votes for | weighted overlap | d_W | y_i |")
    print("|---|---|---|---|---|")
    rows = []
    U = weight(test)
    for name, s, act in train:
        ov = overlap(s, test)
        d = weight(s) + U - 2 * ov
        y = 2 * ov - U
        rows.append((y, name, act, ov, d))
        print(f"| {name} | {act} | {ov} | {d} | {y:+d} |")
    print()
    # reward phase replays the sequence K times -> 'copies' neurons per state
    pool = sorted([r for r in rows for _ in range(copies)], key=lambda r: -r[0])
    winners = pool[:K]
    votes = {}
    for _, name, act, _, _ in winners:
        votes[act] = votes.get(act, 0) + 1
    print(f"k-WTA with K = {K}: winners = {[w[1] for w in winners]}  ->  votes {votes}  ->  "
          f"ElAct WTA selects **{max(votes, key=votes.get)}**\n")
    # contrast: without the replay copies, plain 3-NN on single copies
    single = sorted(rows, key=lambda r: -r[0])[:3]
    v2 = {}
    for _, name, act, _, _ in single:
        v2[act] = v2.get(act, 0) + 1
    print(f"(Contrast: one copy per state and K = 3 -> winners {[w[1] for w in single]}, votes {v2}.)\n")


if __name__ == "__main__":
    gate_table()
    action_table()
    dhl_demo()
    knn_demo()
