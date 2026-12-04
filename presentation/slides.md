---
marp: true
theme: default
paginate: true
size: 16:9
math: katex
title: "ANNABELL: a neural cognitive architecture that learns language"
author: Christopher Walmsley
style: |
  section {
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 26px;
    padding: 50px 64px 40px 64px;
    color: #1d2733;
  }
  h1 { color: #05345c; font-size: 1.55em; margin-bottom: 0.3em; }
  h2 { color: #05345c; font-size: 1.15em; }
  strong { color: #b5121b; }
  code { font-size: 0.85em; background: #eef2f6; }
  table { font-size: 0.72em; }
  th { background: #05345c; color: white; }
  th strong { color: #ffd2d2; }
  section.tight { font-size: 22px; }
  section.tight table { font-size: 0.8em; }
  blockquote { border-left: 6px solid #05345c; color: #333; font-size: 0.9em; }
  section.lead { background: #05345c; color: white; }
  section.lead h1, section.lead h2, section.lead strong { color: white; }
  section.section { background: #eef2f6; }
  section.section h1 { font-size: 2em; }
  .small { font-size: 0.7em; }
  .cite { position: absolute; bottom: 18px; left: 64px; font-size: 0.5em; color: #667; }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
  .cols3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }
  img[alt~="center"] { display: block; margin: 0 auto; }
---

<!-- _class: lead -->
<!-- _paginate: false -->

# ANNABELL
## A neural cognitive architecture that learns language by learning *what to do* with words

Christopher Walmsley · School of Computing, University of Kent

<span class="small">Based on Golosio, Cangelosi, Gamotina & Masala (2015), *PLoS ONE* 10(11): e0140866, and the ANNABELL v2.0.9 source code</span>

<!--
Speaker notes: ~1 min. ANNABELL = Artificial Neural Network with Adaptive Behaviour Exploited for Language Learning.
The goal of the hour: by the end you should be able to read the source code and the paper and know which neurons do what.
-->

---

# Why look at ANNABELL in the age of LLMs?

<div class="cols">
<div>

**The question it asks**
- How can a *neural* system learn to answer *"tell me a mammal"*?
  - with **no** built-in grammar, lexicon or word classes
  - from **~1,600** sentences of tutoring, not 10¹² tokens
- Its answer: language skill is mostly **procedural knowledge**: learned *sequences of mental operations* on working memory

</div>
<div>

**What makes it interesting for CS**
- A whole system built from **one kind of unit** (a threshold neuron)
- Control flow, memory and learning **all at neuron level**
- The decision maker is provably a **k-nearest-neighbour classifier**
- Learns **one-shot** and keeps learning: no gradient descent, no catastrophic forgetting

</div>
</div>

<!--
Frame: we will not compare benchmark scores with LLMs. ANNABELL is a cognitive model: a hypothesis about how verbal working memory plus executive control could produce language.
-->

---

# Roadmap

1. **Cognitive architectures in 8 minutes**: vocabulary and the working-memory blueprint
2. **ANNABELL at a glance**: memories, the central executive and the tutor protocol
3. **Neural building blocks**: SSMs, discrete Hebbian learning, WTA, gatekeeper neurons
4. **Control**: mental actions, the five operating modes, FSMs built from neurons
5. **Worked example A**: *"tell me a mammal"* → *"dog"*, from mental actions down to neurons
6. **Worked example B**: how the central executive learns the procedure (reward → k-NN)
7. Code tour · results · limitations · later work

---

<!-- _class: section -->

# Part 1
## Cognitive architectures: a primer

---

# What is a cognitive architecture?

> "A cognitive architecture specifies the **fixed infrastructure** of an intelligent system: the memories, representations and processing mechanisms that stay constant across tasks, while **knowledge** (content) varies."
> (after Newell, 1990; Langley, Laird & Rogers, 2009)

- **Architecture = the "hardware + OS" of a mind**; knowledge = the programs it acquires
- Ambitions:
  - **Generality**: one system, many tasks (vs. one model per task)
  - **Cognitive plausibility**: same constraints and errors as humans (limited working memory, serial control…)
  - **Integration**: perception, memory, decisions, learning and action in one loop
- Evaluated by **behaviour** (does it do the task like humans or children?) as well as accuracy

---

# Three families

| | **Symbolic** | **Emergent / connectionist** | **Hybrid** |
|---|---|---|---|
| Examples | Soar, ACT-R (production rules) | Leabra, Spaun / NEF, **ANNABELL** | CLARION, LIDA, ACT-R + subsymbolic layer |
| Knowledge | rules + chunks, hand-readable | weights and activation patterns | both |
| Control | rule matching & conflict resolution | dynamics of the network | mixed |
| Learning | chunking, utility learning | Hebbian, error-driven, reinforcement | both |
| Strength | complex reasoning, transparent | graded, robust, brain-like | best of both? |
| Weakness | symbol grounding, brittleness | hard to get *structured* control | complexity |

**ANNABELL's niche:** fully *neural* at the bottom, yet able to do *serial, structured* processing. It gets there by learning to drive **mental actions** through **neural gating**.

---

<!-- _class: tight -->

# The blueprint: Baddeley's multi-component working memory

<div class="cols">
<div>

![w:460](figures/paper_fig1_baddeley.png)

</div>
<div>

- **Phonological loop**: holds verbal material
- **Episodic buffer**: binds content and talks to LTM
- **Central executive**: attention and control; decides *what to do* with WM contents
- Plus ideas from **Cowan** (a focus of attention of about 4 items) and **Oberauer**

**ANNABELL's mapping**
phonological loop → *phrase buffers*
focus of attention → *word-group buffer (≤4 words)*
central executive → *learned state→action network*

</div>
</div>

<div class="cite">Fig. 1 of Golosio et al. (2015), after Baddeley (2000)</div>

---

# A thread for today: ANNABELL vs. an LLM

| | Transformer LLM | ANNABELL |
|---|---|---|
| Unit of computation | dense layers, attention | binary threshold neurons, sparse maps |
| Representation | distributed embeddings | **localist** one-hot words, positional slots |
| Learning | gradient descent on next-token loss | **one-shot discrete Hebbian** + reward |
| Data | ~10¹²–10¹³ tokens | ~1.6 × 10³ sentences, tutored |
| Procedure | implicit in weights | **explicit**: sequence of mental actions |
| New facts after training | context window or fine-tuning | **stored permanently at once**; no forgetting |
| Generalisation | statistical, broad | nearest-neighbour over *structural* features |

Keep this table in mind; we will come back to it at the end.

---

<!-- _class: section -->

# Part 2
## ANNABELL at a glance

---

# Key facts

<div class="cols">
<div>

- **Tabula rasa**: no grammar, no lexicon, no word classes
- **Text interface** only: words arrive one by one as ASCII bit patterns
- **2.1 M neurons**, **33 billion *virtual*** connections, only **27 M** allocated after training (sparse links: >1000× speed-up)
- Trained like a child: **declarative sentences** + **tutored question answering**
- Validated on **1,587 input sentences** (595 words) → **521 output sentences** at about **4-year-old** level

</div>
<div>

![w:560](figures/paper_fig4_components.png)

</div>
</div>

<div class="cite">Numbers and figure: Golosio et al. (2015), Fig. 4</div>

<!--
Four main components: verbal STM, verbal LTM, central executive, reward system.
Stress: the STM *is* the internal state that the executive looks at.
-->

---

# The four components

| Component | What it holds or does | Main subnetworks (code names) |
|---|---|---|
| **Short-term memory** (the *internal state*) | input phrase, working phrase, current word, **word group** (focus of attention), output, goal stack, **comparison bits** | `InPhB`, `WkPhB`, `PhI`, `CW`, `WGB`, `OutPhB`, `GoalPh`, `*EqW*` |
| **Long-term memory** | every phrase ever heard; links word group → phrase | `MemPh`/`RemPh`, `RemPhfWG` |
| **Central executive** | picks the next **mental action** from the current state | `ElActfSt` → `ElAct` → `ActFlags` |
| **Reward system** | records state-action sequences and replays them when rewarded | `StActI`, `StActMem` |

The **comparison structure** (e.g. *"word 5 of the working phrase = word 1 of the word group"*) is crucial for generalisation: we'll see why in Example B.

---

# The verbal STM and LTM in more detail

![h:520 center](figures/paper_fig5_architecture.png)

<div class="cite">Golosio et al. (2015), Fig. 5</div>

<!--
Walk the arrows: Interface → input word → input phrase → working phrase; phrase index selects a word → current word → word group. Word group → retrieval structure → memorised phrase overwrites working phrase. Word group → output phrase.
Phrase buffers are 10 word slots × 1000-word lexicon (2-D SSMs).
-->

---

# How a tutor talks to ANNABELL (`simple_examples/example1.txt`)

<div class="cols">
<div>

```text
the turtle is a reptile        # declarative:
the eagle is a bird            #  acquire + memorise
the dog is a mammal
the shark is a fish
...
tell me a mammal               # question
.wg mammal                     # tutor: "focus on 'mammal'"
.ph the dog is a mammal        # tutor: "recall this phrase"
.wg dog                        # tutor: "focus on 'dog'"
.rw                            # tutor: "output it; reward"
tell me a reptile
.xr                            # "now answer by yourself"
```

</div>
<div>

**Real output** (ANNABELL v2.0.9, Docker):

```text
tell me a reptile
.xr
 -> turtle
tell me a bird
.xr
 -> eagle
tell me a fish
.xr
 -> shark
```

The tutor gives **targets** (`.wg`, `.ph`), **not** actions. The system has to **find** a sequence of mental actions that reaches each target.

</div>
</div>

---

<!-- _class: section -->

# Part 3
## Neural building blocks

---

<!-- _class: tight -->

# Neurons and sparse signal maps (SSMs)

<div class="cols">
<div>

**One neuron model everywhere** (`nr` in `ssm.h`)

$$y_i = \sum_j w_{ij}\,o_j + b_i,\qquad o_i = \begin{cases}1 & y_i>0\\ 0 & \text{otherwise}\end{cases}$$

(Heaviside for fixed-weight paths; logistic in a few learnable maps)

**Sparse signal map** = a group of neurons with only a few active at a time
- words: **one-hot** over 1,000 neurons (`WMSize`)
- phrase buffers: **2-D** maps, *slot × word* (10 × 1,000)
- indices (`PhI`, `WGI`, `StActI`): one-hot positions
- a **default neuron** is on when the map is empty (the "null word")

</div>
<div>

**Connection types** (`vssm::FC`, `SC`, …)
- **FC**: full; **SC**: one-to-one
- **SCRows / SCCols**: connect a 1-D map to the rows or columns of a 2-D map

**Weight types**
- **fixed** (wiring designed by hand)
- **learnable** (discrete Hebbian)
- **forcing** (±10²⁰, `BIGWG`): overwrite or clear a map, used for *flush* and *recall*

**Virtual links**: a learnable link exists only once it has changed. With sparse activity, almost all stay virtual.

</div>
</div>

---

# Discrete Hebbian learning (DHL): one-shot memory

Rule (`nr::Hbbn` with η = 1, then `nr::AdjustB`): when a neuron is the **winner**, saturate each input weight
$$w_j \leftarrow \begin{cases}+W_{max} & \text{if input } j \text{ is on}\\ -W_{max} & \text{otherwise}\end{cases}\qquad b \leftarrow b + (0.5 - y)$$

<div class="cols">
<div>

Store pattern **x = [1, 0, 1, 0]** in one fresh neuron:
- random w₀ = [−0.37, 0.35, 0.26, −0.24]
- after DHL: **w = [+1, −1, +1, −1]**, **b = −1.5**

</div>
<div>

| test input | y = b + w·x | fires? |
|---|---|---|
| [1,0,1,0] | **+0.5** | **yes** |
| [1,0,0,0] | −0.5 | no |
| [1,1,1,0] | −0.5 | no |
| [0,1,0,1] | −3.5 | no |

</div>
</div>

→ A single update turns a neuron into an **exact-match detector** (a "grandmother cell"). One sentence = stored for good.

<div class="cite">Numbers computed by presentation/toy/toy_examples.py using the rules transcribed from src/ssm.cc</div>

---

# Competition: WTA, "new-WTA" and k-WTA

Learnable maps model lateral inhibition with **winner-take-all** variants (`ssm.cc`):

| Rule | What happens | Used for |
|---|---|---|
| **WTA** (`Wnn`) | most active neuron → 1, others → 0; if nothing matches, recruit an unused neuron | input words `IW`: a new word gets a new neuron |
| **New-WTA** (`NewWnn`) | always recruit the **next unused** neuron, then apply DHL | storing associations: `RemPhfWG`, `ElActfSt` (training) |
| **k-WTA** (`ssm_as::KWTA`) | the **K most active** neurons → 1 (via a *dynamic bias*) | `ElActfSt` at decision time, **K = 5** |

Associative maps (`ssm_as`) have two **gatekeeper inputs**: **Build** (store with New-WTA + DHL) and **Retrieve** (match; winners drive their outputs). Same weights, two modes.

---

# Gatekeeper neurons: control flow as AND gates

<div class="cols">
<div>

![w:420](figures/paper_fig3_gating.png)

A gatekeeper neuron acts like a **bias shift** on a whole map: signal passes only when it is on.

</div>
<div>

Example (`Annabell.cc`): copy current word → word group
`WGCW->SC(CW,1); WGCW->FC(GetFlag,1); WGCW->SB(-1.5);`

| CW_j | GetFlag | y = CW_j + GetFlag − 1.5 | WGCW_j |
|---|---|---|---|
| 0 | 0 | −1.5 | 0 |
| 0 | 1 | −0.5 | 0 |
| 1 | 0 | −0.5 | 0 |
| **1** | **1** | **+0.5** | **1** |

Bias −1.5 with two +1 inputs = **AND**. Bias −0.5 = **OR / hold**.

</div>
</div>

<div class="cite">Left: Golosio et al. (2015), Fig. 3</div>

---

# Mental actions open sets of gates

Each **action neuron** drives the gatekeeper neurons through a **fixed ±1 matrix** (`el_act_matr`, bias −0.5):

| action on | FlushWG | WGFlag | GetFlag | RetrAs | CurrPhI | NextPhI | CurrWGI | NextWGI | OutFlag |
|---|---|---|---|---|---|---|---|---|---|
| `NEXT_W` | | | | | | **1** | **1** | | |
| `GET_W` | | **1** | **1** | | **1** | | | **1** | |
| `FLUSH_WG` | **1** | | | | **1** | | | | |
| `RETR_AS` | | | | **1** | | | **1** | | |
| `WG_OUT` | | | | | **1** | | | | **1** |

About 16 **elaboration actions**: `W_FROM_IN`, `W_FROM_WK`, `NEXT_W`, `GET_W`, `FLUSH_WG`, `RETR_AS`, `WG_OUT`, `FLUSH_OUT`, `GET_NEXT_PH`, `GET_START_PH`, `PUSH_GL`, `DROP_GL`, `GET_GL_PH`, `SNT_OUT`, `CONTINUE`, `DONE`
→ the **"instruction set"** of verbal working memory.

---

<!-- _class: section -->

# Part 4
## Control: the central executive and operating modes

---

# The central executive loop

![w:1100 center](figures/control_loop.png)

- Every step: **state → (learned) → one action → (fixed) → gates → new state**
- Reward modifies only the **state→action** links, **never** the links to words
  → the system learns *procedures* that work for any word, not word-specific answers

---

# Five operating modes

![w:1050 center](figures/modes.png)

1. **Acquisition**: store the incoming words in `InPhB`
2. **Association**: memorise the phrase; link **every group of ≤4 contiguous words** to it
3. **Exploration**: *partly random* action sequences until the tutor's target appears
4. **Reward**: replay the successful sequence; store state→action pairs
5. **Exploitation**: the learned network chooses every action itself

---

<!-- _class: tight -->

# The modes themselves are finite-state machines built from neurons

<div class="cols">
<div>

Acquisition, low-level pseudocode (architecture note §19.1):

```text
10 FLUSH;
20 ACQ_W;
30 if (!BlankWFlag) goto 20;
40 W_FROM_WK;
50 FLUSH_WG;
60 FLUSH_WG;
```

- one **neuron per instruction**; consecutive instructions linked
- the instruction neuron drives its action neuron
- `goto` = a link; `if` = two intermediate neurons

</div>
<div>

![w:460](figures/arch_fig36_condjump.png)

A_goto_B = AND(A, flag) (bias −1.5)
A_goto_C = A AND NOT flag (weight −1, bias −0.5)

</div>
</div>

> These mode controllers are **designed by hand**, not learned. Keep this in mind for the "tabula rasa" discussion.

<div class="cite">Right: ANNABELL architecture note v2.0.9, Fig. 36</div>

---

<!-- _class: section -->

# Part 5
## Worked example A
### *"tell me a mammal"* → *"dog"*, from mental actions down to neurons

---

# A1 · The rewarded action sequence (real trace)

![w:1000 center](figures/trace_mammal.png)

From `presentation/traces/reward_mammal.txt`, recorded with the ANNABELL monitor on `example1`. 19 actions, `StActI` = 0…18.

<!--
Note the real system chose the single word "mammal" as the cue (appendix 3 of the paper describes "a mammal"; both work because association stored every ≤4-word group).
-->

---

# A2 · What the monitor shows (condensed)

| StActI | WkPhB (working phrase) | WGB (focus) | OutPhB | next action |
|---|---|---|---|---|
| 0 | tell me a mammal | – | – | `W_FROM_IN` |
| 1–5 | tell me a mammal | – | – | `W_FROM_WK`, `NEXT_W` ×4 |
| 6–8 | tell me a mammal | – → **mammal** | – | `FLUSH_WG`, `GET_W`, `NEXT_W` |
| 9 | tell me a mammal | mammal | – | **`RETR_AS`** |
| 10 | **the dog is a mammal** | mammal | – | `W_FROM_WK` |
| 11–13 | the dog is a mammal | mammal | – | `NEXT_W` ×2, `FLUSH_WG` |
| 14–15 | the dog is a mammal | – → **dog** | – | `GET_W`, `NEXT_W` |
| 16–18 | the dog is a mammal | dog | – → **dog** | `FLUSH_OUT`, `WG_OUT`, `DONE` |

**Exploration** needed about 1,950 updates of random trial and error (`traces/explore_mammal.txt`) to find this sequence. The tutor only said which **word group** and **phrase** to aim for.

---

# A3 · Zoom: what `GET_W` does at neuron level

![w:1080 center](figures/gating_chain.png)

One action neuron → 4 gatekeepers → AND gates let **exactly one word** into **exactly one slot** of the word-group buffer. The self-loop **holds** it until `FlushWG`.

---

# A4 · The numbers for one `GET_W` step (state 14 → 15)

Before: `CW` = *dog* (neuron j_dog on), `WGI` = slot 1, `GET_W` on.

| Layer | Neuron | Inputs | y | out |
|---|---|---|---|---|
| ActFlags (bias −0.5) | GetFlag | +1·GET_W | +0.5 | **1** |
| | NextPhIFlag | −1·GET_W | −1.5 | 0 |
| WGCW (bias −1.5) | j_dog | CW_dog + GetFlag = 2 | +0.5 | **1** |
| | j_cat | 0 + 1 | −0.5 | 0 |
| WGFL 2-D (bias −1.5) | (slot 1, dog) | WGCW_dog + WGIFL_1 = 2 | +0.5 | **1** |
| | (slot 2, dog) | 1 + 0 | −0.5 | 0 |
| WGB (bias −0.5, self w = 1) | (slot 1, dog) | WGFL = 1 | +0.5 | **1**, then held by self-loop |

**Moving the reading head** (`NEXT_W`): `NextPhI_i` = AND(`PhI_i`, `NextPhIFlag`); `PhI_{i+1}` ← `NextPhI_i` via a *shifted* one-to-one link. **A counter built from neurons.**

---

# A5 · `RETR_AS`: content-addressable recall from LTM

<div class="cols">
<div>

**Stored during Association** (for each phrase *and each* ≤4-word group in it):
1. `RemPh` neuron *p* ↔ the phrase, via forcing links to `WkPhB` (DHL)
2. `RemPhfWG`: New-WTA neuron *g*; inputs ← word group (DHL), output → *p*

**Recall** (`RetrAs` gate on):
- `WGB` = {mammal} → neurons whose stored group **exactly matches** fire
- if several fire: **pick one at random** (`RndWnn`)
- winner → `RemPh` → **forces** `WkPhB` = *the dog is a mammal*

</div>
<div>

Phrases containing the group *reptile* after training:
- *the turtle is a reptile*
- *reptile -s have cold blood*
- *tell me a reptile* (questions are memorised too!)

→ `RETR_AS` with cue *reptile* is a **random draw** among three phrases. How does the system pick the right one? **Example B.**

</div>
</div>

---

<!-- _class: section -->

# Part 6
## Worked example B
### How the central executive learns and applies the procedure

---

# B1 · Learning from one rewarded episode

![w:1100 center](figures/reward_learning.png)

- `.rw` replays the episode **K = 5 times** (`n_iter = ElActfSt->K`): each (state, action) pair gets **5 fresh neurons**
- Every neuron learns **one-shot** (DHL) and is **never overwritten** → no catastrophic forgetting

---

# B2 · Why the decision is a nearest-neighbour vote

Neuron *i* learned training state $S^{\alpha}_t$ with weights $w_{imj} = W_m(2s^{\alpha}_{tmj}-1)$, where $W_m$ is the weight of sub-network *m*. For a new state $S$:

$$y_i=\sum_{m,j} w_{imj}\,s_{mj} = 2\sum_{m}W_m\sum_j s^{\alpha}_{tmj}s_{mj} - U \;=\; U - d_W\!\left(S^{\alpha}_t, S\right)$$

$$d_W(S_1,S_2)=\sum_m W_m\sum_j (s_{1mj}-s_{2mj})^2 \quad\text{(weighted Hamming distance)}$$

- **k-WTA** keeps the K largest $y_i$ = the **K nearest stored states**
- Each winner sends +1 to its action and −1 to all others → **ElAct WTA = majority vote**
- ⇒ the central executive **is a weighted k-NN classifier** over STM states (S4 Appendix), with the Cover–Hart guarantee (error ≤ 2 × Bayes)

---

# B3 · Toy numbers: *"tell me a reptile"*, just after recall

State: WkPhB = *the turtle is a reptile*, PhI = 2, CW = *turtle*, WGB = *reptile*, **comparison bit** "WkPh[5] = WG[1]" on.
Weights: word, index and buffer units **1**; comparison units **3** (cf. `WkEqWG_W = 3`)

| stored neuron (×5 copies) | votes for | weighted overlap | $d_W$ | $y_i$ |
|---|---|---|---|---|
| t10 (PhI = 0) | `W_FROM_WK` | 6 | 10 | +1 |
| t11 (PhI = 0, after reset) | `NEXT_W` | 6 | 10 | +1 |
| t12 (PhI = 1, CW = *the*) | `NEXT_W` | 6 | 10 | +1 |
| **t13 (PhI = 2, CW = *dog*)** | **`FLUSH_WG`** | **7** | **8** | **+3** |
| t14 (WGB empty) | `GET_W` | 4 | 11 | −3 |
| t15 (WGB = *dog*) | `NEXT_W` | 4 | 14 | −3 |

k-WTA (K = 5) → 5 × t13 → **`FLUSH_WG`** ✔. Without the 5 replay copies, 3-NN would be a 3-way tie.

<div class="cite">Simplified feature set; computed by presentation/toy/toy_examples.py</div>

---

# B4 · Why it generalises, and how it picks the right memory

<div class="cols">
<div>

**Generalisation = structure beats content**
- *dog* vs *turtle*, *mammal* vs *reptile*: **different** localist units → they add distance
- positions, **comparison bits**, index, previous action: **identical** → they dominate
- comparison units carry **3×** weight, so the **role** of a word matters more than its identity
- ⇒ the same action sequence applies to new nouns

</div>
<div>

**Choosing among recalled phrases** (the real `tell me a reptile` trace)
- the exploitation controller repeats `RETR_AS` up to `MaxNRetr` times (**101** in the trace)
- for each candidate it asks ElActfSt for an action and records the **dynamic bias DB** (how far away the nearest neighbours are)
- keeps the candidate with the **lowest DB**: *the turtle is a reptile* (matches the training state best), not *reptile -s have cold blood*
- → output **turtle**

</div>
</div>

---

<!-- _class: section -->

# Part 7
## Code, results, critique

---

<!-- _class: tight -->

# Code map (`src/`, ~14 k lines C++)

<div class="cols">
<div>

![h:520](figures/code_map.png)

</div>
<div>

```cpp
class nr  { float A, B, O; bool Used;
            std::vector<lk> L;        // input links
            int Activ(); int Out(); int Hbbn(float); };
class vssm { std::vector<nr*> Nr; ... // a map
            FC(), SC(), SCRows() ...  // wiring
            WTA(), NewWTA(), ... };
class ssm_as : ssm_io, vssm_as {      // associative map
            nr *BuildFlag, *RetrFlag; int K;
            AsOut(); KWTA(); SetDynamicBias(); };
```

One step = `Annabell::Update()`: about 25 **levels**, each map's `ActivOut()` in a fixed order (`Annabell.cc`). `StActRwdUpdate()` runs the executive and the reward system.

</div>
</div>

---

# Results (PLoS ONE 2015)

<div class="cols">
<div>

**Four-round cross-validation**: train on some questions, test on held-out questions with *different nouns, adjectives or verbs*

| Dataset | correct answers |
|---|---|
| People | **82.4 %** |
| Parts of the body | **85.3 %** |
| Categorisation | **95.3 %** |
| Virtual-house navigation | 83–100 % |

745 declarative sentences, 142 training questions, 700 test questions

</div>
<div>

- A conversation modelled on CHILDES (Warren-Leubecker corpus): type/token ratio **0.68** vs **0.64** for the child
- Counting, comparing ages, mapping *your friend* to a name, pronouns: **no specialised modules**, only the same ~16 mental actions
- Average answer time **9.5 s** on a 2012 GPU (GK104)

</div>
</div>

<div class="cite">Golosio et al. (2015), Tables 3–5</div>

---

<!-- _class: tight -->

# Strengths, limitations and open questions

<div class="cols">
<div>

**Strengths**
- End-to-end **neural** yet **serial and compositional**
- One-shot, cumulative learning; **no forgetting**
- Transparent: every decision traces back to a *stored episode* (k-NN)
- Psychologically grounded (Baddeley, Cowan); a concrete, runnable model

</div>
<div>

**Discuss**
- **"Tabula rasa"?** Mode FSMs, the action set and the gate wiring are **hand-designed**. What exactly is learned?
- **Supervision**: the tutor supplies the word-group and phrase targets (`.wg`, `.ph`)
- **Localist words** (no similarity between *dog* and *puppy*), 10-word phrases, ≤4-word focus
- **Exploration** is blind random search (~1,950 updates for one question)
- **Memory grows** with every episode (New-WTA, 120 k-neuron pool)
- Evaluation is small and tutor-built; **no grounding** in perception

</div>
</div>

---

# Later work: the architecture keeps growing

| Year | Work | What was added |
|---|---|---|
| 2021 | Giorgi, Cangelosi & Masala, *Frontiers in Neurorobotics* | **Embodiment**: ANNABELL on a humanoid (NAO) robot; learns actions and abstract words from spoken instructions ("ON-world") |
| 2023 | Giorgi, Golosio, Esposito, Cangelosi & Masala, *Cognitive Systems Research* | **Concept attainment**: robot learns, categorises and abstracts concepts guided by language, including multilingual labels |
| 2026 | Walmsley, Giorgi & Masala (forthcoming) | **Continuous, inference-time zero-shot learning** on textbook-level data (reading age 10–12): 99.4 % training accuracy vs ≤17.7 % for LoRA-fine-tuned LLMs; 52.2 % vs 17.8 % zero-shot |

The **one-shot, persistent** memory we saw in Example B is exactly what the latest work builds on.

---

# Try it yourself

```bash
git clone https://github.com/cjwalmsley/annabell && cd annabell   # fork of golosio/annabell with Docker support
docker build -t annabell .
docker run --rm -it -v "$PWD:/work" annabell
Enter command: .f simple_examples/example1.txt          # train + test
Enter command: .f presentation/traces/example1_trace.txt # with monitor logging
```

**Suggested exercises**
1. Add *"the cow is a mammal"*. Which answer do you get now, and why? (Hint: `RndWnn`, DB)
2. Teach *"what is the turtle?"* → *"a reptile"* and test it on the eagle.
3. Compare `traces/reward_mammal.txt` with `traces/exploit_reptile.txt` step by step.

**Key reading:** Golosio et al. 2015 (main text + S3 *activation patterns* + S4 *k-NN proof*); `doc/annabell-2.0.9-architecture.pdf`

---

<!-- _class: lead -->

# Take-aways

1. ANNABELL = **Baddeley working memory built from threshold neurons**
2. **Gatekeeper neurons** (AND gates) turn neural maps into a machine with an **instruction set** of mental actions
3. The **central executive** learns state → action in **one shot** (discrete Hebbian) from **rewarded episodes**, and decides as a **weighted k-NN**
4. **Generalisation** comes from *structural* features (positions, comparisons), not word identity
5. Open questions: how much is designed vs. learned, scaling up, grounding

**Questions?**
