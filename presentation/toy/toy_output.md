### A1. Gated copy CW -> WGCW (Annabell.cc: WGCW->SC(CW,1); FC(GetFlag,1); SB(-1.5))

| CW_j | GetFlag | A = CW_j + GetFlag - 1.5 | WGCW_j |
|---|---|---|---|
| 0 | 0 | -1.5 | 0 |
| 0 | 1 | -0.5 | 0 |
| 1 | 0 | -0.5 | 0 |
| 1 | 1 | +0.5 | 1 |

### A2. Action neuron -> gatekeeper neurons (ActFlags->SB(-0.5), weights +-1)

| action on | FlushWG | WGFlag | GetFlag | RetrAs | CurrPhIFlag | NextPhIFlag | CurrWGIFlag | NextWGIFlag | OutFlag |
|---|---|---|---|---|---|---|---|---|---|
| NEXT_W | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| GET_W | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| FLUSH_WG | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| RETR_AS | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| WG_OUT | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 |

### A3. One-shot discrete Hebbian learning (nr::Hbbn + nr::AdjustB, eta = 1)

* stored pattern x = [1, 0, 1, 0], random initial weights w0 = [-0.37, 0.35, 0.26, -0.24]
* after DHL: w = [1.0, -1.0, 1.0, -1.0]; bias set so that A(x) = +0.5  ->  B = -1.5

| test input | A = B + w.x | fires? |
|---|---|---|
| [1, 0, 1, 0] | +0.5 | yes |
| [1, 0, 0, 0] | -0.5 | no |
| [1, 1, 1, 0] | -0.5 | no |
| [0, 1, 0, 1] | -3.5 | no |

### B. Exploitation step: which action after retrieving 'the turtle is a reptile'?

Test state: WkPhB = *the turtle is a reptile*, PhI = 2, CW = *turtle*, WGB = *reptile*, comparison bit WkPh[5]==WG[1] on.

Activation of an ElActfSt neuron trained on state S_i (S4 Appendix, Eq. 13-14): y_i = 2*overlap_W(S_i, S) - U_test  =  U - d_W(S_i, S)

| neuron (copy of) | action it votes for | weighted overlap | d_W | y_i |
|---|---|---|---|---|
| t10 | W_FROM_WK | 6 | 10 | +1 |
| t11 | NEXT_W | 6 | 10 | +1 |
| t12 | NEXT_W | 6 | 10 | +1 |
| t13 | FLUSH_WG | 7 | 8 | +3 |
| t14 | GET_W | 4 | 11 | -3 |
| t15 | NEXT_W | 4 | 14 | -3 |

k-WTA with K = 5: winners = ['t13', 't13', 't13', 't13', 't13']  ->  votes {'FLUSH_WG': 5}  ->  ElAct WTA selects **FLUSH_WG**

(Contrast: one copy per state and K = 3 -> winners ['t13', 't10', 't11'], votes {'FLUSH_WG': 1, 'W_FROM_WK': 1, 'NEXT_W': 1}.)

