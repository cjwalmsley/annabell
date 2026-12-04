# ANNABELL: a guide for computer scientists

**Handout for the lecture "ANNABELL: a neural cognitive architecture that learns language"**
Christopher Walmsley, School of Computing, University of Kent

> **How to use this handout.** The slides give the big picture. This handout fills in the details: the exact update rules, the wiring of the circuits used in the examples, the full real trace, the step-by-step computations for both worked examples, and pointers into the C++ source (`src/`, ANNABELL v2.0.9). Section numbers follow the order of the lecture. File links are relative to the `presentation/` folder of the repository.

---

## Contents

1. Cognitive architectures in brief
2. ANNABELL at a glance
3. Neural building blocks
4. Mental actions and gatekeeper neurons
5. Operating modes and neural finite-state machines
6. Worked example A: *"tell me a mammal"* → *"dog"*
7. Worked example B: how the central executive learns the procedure
8. A tour of the code
9. Results
10. Strengths, limitations and discussion questions
11. Later work
12. Reproducing everything
13. Glossary of subnetworks and actions
14. References

---

## 1. Cognitive architectures in brief

A **cognitive architecture** is a theory of the *fixed* machinery of a mind, written as a runnable system. That machinery is the set of memories, representations, and processing and learning mechanisms that stay the same across tasks. The *knowledge* the system acquires is what changes (Newell, 1990; Langley, Laird & Rogers, 2009). Think of it as the hardware and operating system of cognition: tasks are programs that the architecture learns or is given.

Three broad families are usually distinguished:

| | Symbolic | Emergent / connectionist | Hybrid |
|---|---|---|---|
| Examples | Soar, ACT-R | Leabra, Spaun (NEF), **ANNABELL** | CLARION, LIDA, ACT-R with subsymbolic parameters |
| Knowledge | production rules, chunks | weights, activation patterns | both |
| Control | rule matching and conflict resolution | network dynamics | mixed |
| Typical learning | chunking, utility learning | Hebbian, error-driven, reinforcement | both |

A long-standing difficulty for the *emergent* family is **structured, serial control**. A neural network can easily associate patterns. It is much harder for it to carry out an ordered sequence of operations on memory contents, such as "find the key word, use it to look something up, extract the answer, say it". ANNABELL's contribution is a concrete proposal for this: a *central executive* that learns to trigger **mental actions**, which open and close **neural gates** between memory buffers.

### 1.1 Baddeley's working-memory model

ANNABELL's global layout follows Baddeley's multi-component working-memory model (Baddeley, 2000):

* the **phonological loop**, a short-term store for verbal material;
* the **visuo-spatial sketchpad** (absent from ANNABELL, which has text input only);
* the **episodic buffer**, which binds information and links to long-term memory;
* the **central executive**, which controls attention and decides what to do with working-memory contents.

ANNABELL also borrows from **Cowan** (a *focus of attention* of about four chunks) and **Oberauer** (a region of direct access within working memory). In ANNABELL, the **word-group buffer** (at most four words) plays the role of the focus of attention.

### 1.2 Running comparison with LLMs

| | Transformer LLM | ANNABELL |
|---|---|---|
| Representation | dense distributed embeddings | sparse, **localist** (one neuron per word, per slot) |
| Learning | gradient descent, many epochs | **one-shot discrete Hebbian learning** triggered by reward |
| Training data | 10¹²–10¹³ tokens | about 1.6 × 10³ tutored sentences |
| Procedure | implicit in the weights | **explicit** sequence of mental actions that can be inspected |
| New knowledge | context window (transient) or fine-tuning (risk of forgetting) | written permanently into fresh neurons; old neurons are never overwritten |
| Generalisation | statistical interpolation | **nearest neighbour** over structural features of working memory |

The comparison is not about benchmark scores. ANNABELL is a *cognitive model*: a hypothesis about how language behaviour could arise from working memory plus executive control.

---

## 2. ANNABELL at a glance

ANNABELL ("Artificial Neural Network with Adaptive Behaviour Exploited for Language Learning") was introduced by Golosio, Cangelosi, Gamotina & Masala (2015). Key facts:

* **Tabula rasa** with respect to language: no grammar, lexicon, word classes or semantics are built in.
* **Interface**: text. Each word is converted into a binary pattern from its ASCII code (`interface::w2bin`) and presented one at a time.
* **Scale**: 2.1 million neurons and 33 billion *virtual* connections, of which only about 27 million are actually allocated after the full training (see §3.5).
* **Training**: like a child's. Declarative sentences are simply heard; questions are answered with tutor guidance (exploration plus reward).
* **Evaluation**: 1,587 input sentences (595 distinct words), 521 output sentences (312 distinct words), at about the level of a 4-year-old.

### 2.1 The four components

| Component | Role | Main subnetworks (code names) |
|---|---|---|
| **Verbal short-term memory (STM)**, which forms the *internal state* | holds the input phrase, the working phrase, the current word, the word group (focus of attention), the output phrase, a goal stack and a comparison structure | `InPhB`, `WkPhB`, `PhI`, `CW`, `WGB`, `WGI`, `OutPhB`, `GoalPh`, `GoalWG`, `InEqW…`, `WkEqWGW1…4`, … |
| **Verbal long-term memory (LTM)** | stores every phrase; stores associations from word groups to phrases | `MemPh`, `RemPh`, `RemPhfWG`, `StartPh` |
| **Central executive** | picks the next mental action from the current state | `ElActfSt` (state → action association), `ElAct`, `AcqAct`, `RwdAct` (action neurons), `ActFlags` (gatekeeper neurons) |
| **Reward system** | records state-action sequences and replays them after a reward | `StActI`, `StActMem` |

Figures 4 and 5 of the 2015 paper ([paper_fig4_components.png](figures/paper_fig4_components.png), [paper_fig5_architecture.png](figures/paper_fig5_architecture.png)) show these blocks and their connections.

![Main components (Golosio et al. 2015, Fig. 4)](figures/paper_fig4_components.png)

The control loop of the central executive, as used in this handout:

![Central executive loop](figures/control_loop.png)

### 2.2 The tutor protocol

The human talks to ANNABELL through sentences and a small set of commands. These are the ones used in the lecture (full list in `doc/annabell-2.0.9-manual.pdf`):

| Command | Meaning |
|---|---|
| *any sentence* | acquire the sentence, memorise it, and associate all of its word groups (≤4 contiguous words) with it |
| `.wg w1 w2 …` | **target word group**: explore until the word-group buffer holds exactly these words |
| `.ph phrase` | **target phrase**: explore until the working phrase is this phrase |
| `.rw` | send the word group to the output and **reward** the state-action sequence that led here |
| `.prw` | partial output and reward (multi-part answers) |
| `.x` / `.xr` | **exploitation**: answer by yourself (`.xr` uses a random ordering for the WTA rule; `.xm` also memorises the output phrase) |
| `.f file` | read commands from a file |
| `.monitor …`, `.logfile …` | display internal buffers and log them to a file |

The tutor never tells the system *which actions* to perform. It only supplies intermediate **targets**. Finding a sequence of actions that reaches each target is the system's own job, and it does so by random exploration.

---

## 3. Neural building blocks

### 3.1 The neuron

Every unit in ANNABELL is an instance of the class `nr` ([ssm.h](../src/ssm.h)). Its state is an activation `A`, a bias `B`, an output `O` and a list of weighted input links `L`:

$$y_i = b_i + \sum_{j\in S_i} w_{ij}\,o_j \qquad o_i = f(y_i)$$

* `nr::Activ` ([ssm.cc L36](../src/ssm.cc#L36)) computes $y_i$.
* `nr::Out` ([ssm.cc L69](../src/ssm.cc#L69)) applies a **Heaviside** step (output 1 if $y_i>0$). A tabulated **logistic** function is available for some learnable maps.

There are no spikes, no time constants and no continuous dynamics. The model favours computational efficiency so that a large network can be trained and can interact in real time.

### 3.2 Sparse signal maps (SSMs)

An SSM is a group of neurons in which only a few are active at any time (class `vssm` and its descendants). ANNABELL uses:

* **1-D SSMs**: a *word* is a one-hot vector over `WMSize = 1000` neurons; an *index* (`PhI`, `WGI`, `StActI`, `GoalI`) is a one-hot position.
* **2-D SSMs**: a *phrase buffer* is a grid of `PhSize = 10` slots × 1,000 words. Neuron (i, j) is on if word j is in slot i.
* **Default neurons** (`UseDefault`): an extra neuron that is on when the map is empty. It represents "no word" explicitly. This keeps the number of active neurons in each map constant, which the k-NN proof in §7.3 relies on.
* **Complementary maps** (`…C`, e.g. `WkEqWGW1C`): for comparison bits, "equal" and "not equal" each get their own neuron, again to keep activity constant.

Connection patterns are created with helpers on `vssm` ([ssm.cc L275–L442](../src/ssm.cc#L275)): **FC** (full), **SC** (one-to-one), **SCRows/SCColumns** (a 1-D map connected one-to-one to every row or column of a 2-D map), and **SCtoRows/SCtoColumns** (the reverse).

### 3.3 Three kinds of weights

1. **Fixed** weights, set by hand when the network is built (most of the architecture).
2. **Learnable** weights, changed by discrete Hebbian learning (associative maps).
3. **Forcing** weights, very large (±`BIGWG` = 10²⁰, [Annabell.h L132](../src/Annabell.h#L132)). They override all other inputs: *flush* signals clear a buffer, and associative *recall* writes a stored pattern into a buffer.

### 3.4 Discrete Hebbian learning (DHL)

`nr::Hbbn` ([ssm.cc L151](../src/ssm.cc#L151)):

```cpp
if ((O-0.5)*(L[i].Nr->O-0.5) > 0) DW = HWpar*( 1.-L[i].Wg);   // pre and post agree
else                              DW = HWpar*(-1.-L[i].Wg);   // they disagree
L[i].Wg += DW;
```

With learning rate `HWpar = 1`, a single update **saturates** each weight to +1 (input on) or −1 (input off). `nr::AdjustB` ([ssm.cc L164](../src/ssm.cc#L164)) then moves the bias so that the stored pattern gives $y = +0.5$ (`EPS = 0.5`).

**Worked numbers** (from [toy/toy_examples.py](toy/toy_examples.py)). We store x = [1, 0, 1, 0] in a fresh neuron with random initial weights [−0.37, 0.35, 0.26, −0.24]:

* after DHL: w = [+1, −1, +1, −1]; $y(x) = 2 + b$, and AdjustB sets $b = -1.5$
* tests:

| input | y = b + w·x | output |
|---|---|---|
| [1,0,1,0] (the stored pattern) | +0.5 | 1 |
| [1,0,0,0] (one bit missing) | −0.5 | 0 |
| [1,1,1,0] (one extra bit) | −0.5 | 0 |
| [0,1,0,1] (the complement) | −3.5 | 0 |

A single exposure is enough to create an **exact-match detector**. This is how ANNABELL memorises a phrase on first hearing, and how each rewarded state-action pair is stored.

In the large sparse maps (`SparseLkFlag`, used by `ElActfSt` and `RemPhfWG`) the same idea is implemented with *virtual* links. An unallocated link has the default weight $-W_{max,m}$. Allocating it sets it to $+W_{max,m}$ (`nr::SparseCreateActiveLks`, [ssm.cc L1584](../src/ssm.cc#L1584)). The activation is computed incrementally (`ssm::SparseActiv`, [ssm.cc L492](../src/ssm.cc#L492)): every neuron starts from "all inputs unconnected", and a correction is added only for the links that exist.

### 3.5 Why "virtual" connections matter

Weights change only between **active** presynaptic neurons and the **winning** postsynaptic neuron. With sparse activity, almost every learnable link keeps its default value, so it does not need to be stored or summed. The paper reports a gain of more than three orders of magnitude in execution time: 33 billion potential links, but only 27 million allocated.

### 3.6 Competition: WTA, New-WTA and k-WTA

| Rule | Code | Behaviour | Where it is used |
|---|---|---|---|
| WTA | `ssm::Wnn` / `ssm::WTA` ([L659](../src/ssm.cc#L659), [L1625](../src/ssm.cc#L1625)) | the first *used* neuron that fires wins; if none fires, the most active *unused* neuron is recruited and trained with DHL | input word map `IW`: a new word gets a new neuron, a known word is recognised |
| New-WTA | `ssm::NewWnn` / `NewWTA` ([L774](../src/ssm.cc#L774), [L1638](../src/ssm.cc#L1638)) | always recruit the next unused neuron and train it | storing associations: `RemPhfWG` (word group → phrase), `ElActfSt` (state → action) |
| Random winner | `ssm::RndWnn` ([L826](../src/ssm.cc#L826)) | among the used neurons that fire, pick one at random | recall in `RemPhfWG` (`RETR_AS`) |
| k-WTA with dynamic bias | `ssm_as::KWTA`, `SetDynamicBias` ([L1462](../src/ssm.cc#L1462), [L1525](../src/ssm.cc#L1525)) | add a common bias **DB** so that exactly K used neurons are above threshold; each winner adds its output to the action map | `ElActfSt` at decision time, K = 5 |

**Associative maps** (`ssm_as`) have two controlling inputs, `BuildFlag` and `RetrFlag` (`ssm_as::AsOut`, [L1368](../src/ssm.cc#L1368)). When Build is on, the map recruits a winner and applies DHL to its input and output links. When Retrieve is on, the map matches its input, and the winners drive (or force) their output targets.

---

## 4. Mental actions and gatekeeper neurons

### 4.1 Gating with threshold neurons

A **gatekeeper neuron** is an ordinary neuron fully connected to a map, so that it effectively shifts the bias of the whole map. The basic pattern is the **AND gate**:

$$\text{out}_j = H(\text{data}_j + \text{gate} - 1.5)$$

Example ([Annabell.cc L368–L370](../src/Annabell.cc#L368)):

```cpp
WGCW->SC(CW, 1);        // one-to-one from the current word
WGCW->FC(GetFlag, 1);   // gatekeeper to every neuron
WGCW->SB(-1.5);         // bias: AND
```

| CW_j | GetFlag | y | WGCW_j |
|---|---|---|---|
| 0 | 0 | −1.5 | 0 |
| 0 | 1 | −0.5 | 0 |
| 1 | 0 | −0.5 | 0 |
| 1 | 1 | +0.5 | **1** |

Other patterns used throughout the architecture:

* **hold** (memory): self-connection of weight 1 and bias −0.5, so an active neuron stays on;
* **flush**: a forcing link of −10²⁰ from a flush flag clears the buffer;
* **select a slot**: a 2-D map with bias −1.5 fed by a word (rows) and an index (columns) is a grid of AND gates, so only the (slot, word) neuron fires;
* **read a slot**: `WkWfI` = AND(`WkPhB`, `PhI`), then `CW` collects the selected row ([Annabell.cc L249–L255](../src/Annabell.cc#L249));
* **increment a counter**: `NextPhI_i` = AND(`PhI_i`, `NextPhIFlag`), and `PhI_{i+1}` ← `NextPhI_i` through a link shifted by one position ([Annabell.cc L406–L422](../src/Annabell.cc#L406)).

### 4.2 Action neurons → gatekeeper neurons

The action neurons (`ElAct`, `AcqAct`, `RwdAct`) are fully connected to the gatekeeper map `ActFlags`. The connections are fixed: +1 or −1 weights from the table `el_act_matr` ([Annabell.cc around L510](../src/Annabell.cc#L510)), with an `ActFlags` bias of −0.5 ([L649](../src/Annabell.cc#L649)). When exactly one action neuron is on, each flag is on if and only if its weight is +1. The relevant part of the table (computed in `toy_examples.py`):

| action | FlushWG | WGFlag | GetFlag | RetrAs | CurrPhIFlag | NextPhIFlag | CurrWGIFlag | NextWGIFlag | OutFlag |
|---|---|---|---|---|---|---|---|---|---|
| `NEXT_W` | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| `GET_W` | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| `FLUSH_WG` | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `RETR_AS` | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| `WG_OUT` | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 |

Reading the rows: `NEXT_W` advances the phrase index and holds the word-group index. `GET_W` copies the current word into the next word-group slot, holding the phrase index and advancing the word-group index. Each row also switches on several "hold" flags for other indices, not shown here.

### 4.3 The instruction set

**Elaboration actions** (used in exploration and exploitation):
`NULL_ACT`, `FLUSH_WG`, `W_FROM_WK` (reset the phrase index), `W_FROM_IN` (copy the input phrase to the working phrase and reset the index), `NEXT_W`, `GET_W`, `RETR_AS` (retrieve a phrase using the word group as cue), `FLUSH_OUT`, `WG_OUT`, `GET_NEXT_PH`, `GET_START_PH` (navigate a context), `CONTINUE`, `DONE` (mark the end of a partial or complete answer), `PUSH_GL`, `DROP_GL`, `GET_GL_PH` (goal stack), `SNT_OUT`.

**Acquisition actions**: `FLUSH`, `ACQ_W`, `NEXT_AS_W`, `BUILD_AS`, `MEM_PH`, `SET_START_PH`.

**Reward actions**: `STORE_ST_A`, `START_ST_A`, `RETR_ST_A`, `RWD_ST_A`, `CHANGE_ST_A`, `GET_ST_A`, `RETR_EL_A`, `STORE_SAI`, `RETR_SAI`, `RETR_ST`.

The central idea of the paper: **reward modifies only the links from the state to these actions**, never links to particular words. The system therefore learns *procedures* ("extract the word after *a*, use it as a cue, take the second word of the result"), and these transfer to new words.

---

## 5. Operating modes and neural finite-state machines

| Mode | Triggered by | What happens |
|---|---|---|
| Acquisition | a sentence | `FLUSH`, then `ACQ_W` until the blank end-of-phrase word arrives, storing words into `InPhB` |
| Association | (automatic) | memorise the phrase (`MEM_PH`, or `SET_START_PH` at the start of a context); for every start position and every group of up to 4 contiguous words, `BUILD_AS` links the group to the phrase |
| Exploration | `.wg` / `.ph` | random N1 (words to skip) and N2 (words to take): `W_FROM_WK`, `NEXT_W`×N1, `FLUSH_WG`, (`GET_W`, `NEXT_W`)×N2, then `RETR_AS` or context navigation; repeat until the target is reached |
| Reward | `.rw` | store the final actions (`FLUSH_OUT`, `WG_OUT`, `DONE`); replay the recorded sequence `n_iter` times (default **K = 5**), each step `RWD_ST_A` |
| Exploitation | `.x` / `.xr` | at each step use `ElActfSt` to select the action; for `RETR_AS`, try many retrievals and keep the best (§7.5) |

Each mode is controlled by a **hand-designed finite-state machine implemented with neurons** (architecture note, §19). The design was done in four steps: high-level pseudocode → numbered low-level pseudocode → block diagram → neurons. Each instruction becomes one neuron. Consecutive instructions are linked. Instruction neurons excite their action neurons. A conditional jump uses two intermediate neurons (figure [arch_fig36_condjump.png](figures/arch_fig36_condjump.png)):

* `A_goto_B` = H(A + flag − 1.5) → AND
* `A_goto_C` = H(A − flag − 0.5) → A AND NOT flag

The implementation is in [modes.cc](../src/modes.cc) (`AcquireArch`, `AssociateArch`, `ExploreArch`, `RewardArch`, `ExploitArch` and the matching `…Update` functions).

> **Important for discussion:** this control layer (the modes, the exploration strategy and the action set) is designed, not learned. What is learned is (a) the lexicon and phrases in LTM, (b) the word-group → phrase associations, and (c) the state → action policy in `ElActfSt`.

---

## 6. Worked example A: *"tell me a mammal"* → *"dog"*

### 6.1 The session

The input is [simple_examples/example1.txt](../simple_examples/example1.txt) with monitor commands added ([traces/example1_trace.txt](traces/example1_trace.txt)), run with the Docker image:

```bash
cd presentation/traces
echo ".f example1_trace.txt" | docker run --rm -i --user "$(id -u):$(id -g)" -v "$PWD:/work" annabell > console.txt
```

The raw log is [traces/log.txt](traces/log.txt) (27,203 lines). [traces/condense_trace.py](traces/condense_trace.py) turns it into one line per update:

| File | Content |
|---|---|
| [acquire_associate_question.txt](traces/acquire_associate_question.txt) | acquisition and association of *tell me a mammal*: all word groups being linked |
| [explore_mammal.txt](traces/explore_mammal.txt) | about 1,950 updates of random exploration towards the targets `.wg mammal`, `.ph the dog is a mammal`, `.wg dog` |
| [reward_mammal.txt](traces/reward_mammal.txt) | the reward phase: the successful 19-step sequence replayed 5 times |
| [exploit_reptile.txt](traces/exploit_reptile.txt) | exploitation for *tell me a reptile* → *turtle* |

Console result: `tell me a reptile → turtle`, `tell me a bird → eagle`, `tell me a fish → shark`.

### 6.2 The rewarded sequence

Taken from `reward_mammal.txt`. The table shows the state *before* each action:

| StActI | WkPhB | WGB | OutPhB | action |
|---|---|---|---|---|
| 0 | tell me a mammal | – | – | `W_FROM_IN` |
| 1 | tell me a mammal | – | – | `W_FROM_WK` |
| 2–5 | tell me a mammal | – | – | `NEXT_W` (×4: PhI 1→4, CW = *mammal*) |
| 6 | tell me a mammal | – | – | `FLUSH_WG` |
| 7 | tell me a mammal | – | – | `GET_W` |
| 8 | tell me a mammal | mammal | – | `NEXT_W` |
| 9 | tell me a mammal | mammal | – | **`RETR_AS`** |
| 10 | the dog is a mammal | mammal | – | `W_FROM_WK` |
| 11–12 | the dog is a mammal | mammal | – | `NEXT_W` (×2: CW = *dog*) |
| 13 | the dog is a mammal | mammal | – | `FLUSH_WG` |
| 14 | the dog is a mammal | – | – | `GET_W` |
| 15 | the dog is a mammal | dog | – | `NEXT_W` |
| 16 | the dog is a mammal | dog | – | `FLUSH_OUT` |
| 17 | the dog is a mammal | dog | – | `WG_OUT` |
| 18 | the dog is a mammal | dog | dog | `DONE` |

The system used the single word *mammal* as the retrieval cue. Appendix S3 of the paper describes the cue *a mammal*; both work, because association linked every group of up to four words to the phrase.

### 6.3 One step at neuron level: `GET_W` (state 14 → 15)

Starting point: `CW` holds *dog* (neuron j_dog on), `WGI` points to slot 1, `WGB` is empty, and the action neuron `GET_W` is on. The circuit is drawn in [gating_chain.png](figures/gating_chain.png) and in architecture-note Fig. 5 ([arch_fig5_wordgroup.png](figures/arch_fig5_wordgroup.png)).

1. **Action → flags** (`ActFlags`, bias −0.5): GetFlag gets +1 → y = +0.5 → **on**. WGFlag, CurrPhIFlag and NextWGIFlag also come on; NextPhIFlag gets −1 → y = −1.5 → off.
2. **Gate the word** (`WGCW`, bias −1.5): for j_dog, y = CW_dog + GetFlag − 1.5 = +0.5 → on. Every other word neuron has y ≤ −0.5 → off.
3. **Gate the index** (`WGIFL` = AND(`WGI`, `WGFlag`)): slot 1 is on.
4. **Select the cell** (`WGFL`, a 2-D map with bias −1.5): cell (slot 1, dog) gets 1 + 1 − 1.5 = +0.5 → on. Cells in the dog column but another slot get −0.5 → off.
5. **Store** (`WGB`, bias −0.5, self-loop weight 1): cell (slot 1, dog) gets +0.5 → on. On later steps the self-loop keeps it on (1 − 0.5 = +0.5) until `FlushWG` sends −10²⁰.
6. **Bookkeeping**: CurrPhIFlag holds the phrase index (`CurrPhI` → `PhI`). NextWGIFlag advances `WGI` to slot 2, so the next `GET_W` would fill the next slot.

![GET_W at neuron level](figures/gating_chain.png)

The next action, `NEXT_W`, turns on NextPhIFlag. `NextPhI_i` = AND(`PhI_i`, flag), and the shifted link sets `PhI_{i+1}`. The read circuit `WkWfI` → `CW` then delivers the next word of the working phrase.

### 6.4 `RETR_AS`: recall from long-term memory

**During association.** For each phrase, `MEM_PH` turns on `NewMemPhFlag`. The memorised-phrase index `MemPh` advances, `RemPh` takes this index, and DHL writes **forcing** output links from that `RemPh` neuron to `WkPhB` (architecture note §7). For every group of ≤4 contiguous words, `BUILD_AS` makes `RemPhfWG` recruit a fresh neuron (New-WTA). Its input links from `WGB` and its output links to `RemPh` are set by DHL (§8).

**During recall.** `RETR_AS` turns on `RetrAs`. `WGB` feeds `RemPhfWG`, and the neurons whose stored group matches exactly fire. If several fire, `RndWnn` picks one **at random**. The winner activates its `RemPh` neuron, whose forcing links write the stored phrase into `WkPhB`. `CW` is cleared at the same time (`CW->FC(RetrAs, -BIGWG)`).

After `example1`, the cue *reptile* matches three stored groups: the one from *the turtle is a reptile*, the one from *reptile -s have cold blood*, and the one from *tell me a reptile* (questions are memorised too). A single `RETR_AS` is therefore a random draw. §7.5 shows how exploitation copes with this.

---

## 7. Worked example B: how the central executive learns the procedure

### 7.1 Recording an episode

During exploration and exploitation the reward system stores each step: `STORE_ST_A` writes (state, action) into `StActMem` at position `StActI` and advances the index (architecture note §17; up to 300 steps). The *state* is the concatenation of about 90 STM maps that feed `ElActfSt` ([Annabell.cc L712–L828](../src/Annabell.cc#L712)): current word, phrase index, input, working, previous and output phrase buffers, word-group buffer and index, all the equal-word comparison maps and their complements, the goal stack, and the action flags.

### 7.2 Reward = replay + one-shot storage

On `.rw` ([Command.cc L270](../src/Command.cc#L270)), `n_iter` defaults to `ElActfSt->K` = 5. The reward FSM (architecture note §19.4) first appends the output steps (`FLUSH_OUT`, `WG_OUT`, `DONE`). Then it replays the episode `n_iter` times: `START_ST_A` resets the index, and for each step `RETR_ST_A` (or `RWD_ST_A`) forces the stored state back into STM and turns on `BuildElActfSt`. In `ElActfSt` this triggers **New-WTA**: an unused neuron *i* is recruited, and DHL sets

$$w_{imj} = W_{max,m}\,(2 s^{\alpha}_{tmj} - 1) \quad\text{(inputs)}\qquad w_{li} = \begin{cases}+1 & l = a^{\alpha}_t\\ -1 & \text{otherwise}\end{cases} \quad\text{(outputs to ElAct)}$$

$W_{max,m}$ is a per-sub-network weight. Most maps use 1. The free parameters set larger values for some: `InPhB_W = 3`, `WkEqWG_W = 3`, `WkEqGoalWG_W = 5` ([AnnabellParams.cc](../src/AnnabellParams.cc); printed at start-up in [console.txt](traces/console.txt)).

![Reward learning](figures/reward_learning.png)

Consequences:

* each rewarded (state, action) pair is stored in **K = 5 identical neurons**;
* nothing is overwritten (new neurons only), so there is **no catastrophic forgetting**; memory grows linearly with experience (pool of `ElActfStSize` = 120,000 neurons, [sizes.h](../src/sizes.h)).

### 7.3 Exploitation = weighted k-nearest neighbours (S4 Appendix)

At test time the state is S (binary, $s_{mj}\in\{0,1\}$). The input to a trained neuron *i* is

$$y_i=\sum_{m}\sum_{j} w_{imj}\,s_{mj} = 2\sum_m W_m\sum_j s^{\alpha}_{tmj}s_{mj} - \sum_m W_m\sum_j s_{mj}.$$

If every sub-network has a fixed number of active neurons (ensured by default neurons and complementary maps), the last sum is a constant $U$. With the weighted Hamming distance

$$d_W(S_1,S_2)=\sum_m W_m\sum_j (s_{1mj}-s_{2mj})^2 = 2U - 2\sum_m W_m\sum_j s_{1mj}s_{2mj}$$

we get $y_i = U - d_W(S^{\alpha}_t, S)$. The k-WTA selects the K neurons with the largest $y_i$, that is, the **K nearest stored states**. Each winner sends +1 to its own action and −1 to all others, so the 1-WTA on `ElAct` selects the **majority action**. The central executive is therefore exactly a **weighted k-NN classifier** on STM states. For large training sets this guarantees an asymptotic error of at most twice the Bayes error (Cover & Hart, 1967).

In the code, `ssm::SparseActiv` computes $y_i$ incrementally. `ssm_as::SetDynamicBias` builds a histogram of activations and finds the smallest common bias **DB** that puts at least K used neurons above threshold. `KWTA` then lets those neurons vote into `ElAct`, and `ActivWnn` picks the action with the most votes.

**DB as a confidence measure.** When the nearest stored states are close (large $y_i$), only a small bias is needed, so DB is low. When they are far away, DB is high. Exploitation uses this signal (§7.5).

### 7.4 Toy computation: the step after recall in *"tell me a reptile"*

Computed by [toy/toy_examples.py](toy/toy_examples.py), output in [toy/toy_output.md](toy/toy_output.md). The STM is simplified to a few feature units: words in working-phrase slots, PhI, CW, WGB (weight 1 each) and one comparison bit "WkPh[5] = WG[1]" (weight 3).

The stored neurons come from the rewarded *mammal* sequence, states t10–t15 (each stored 5 times). The test state is: WkPhB = *the turtle is a reptile*, PhI = 2, CW = *turtle*, WGB = *reptile*, comparison bit on.

| stored state | action | weighted overlap | $d_W$ | $y_i$ |
|---|---|---|---|---|
| t10 (PhI = 0) | `W_FROM_WK` | 6 | 10 | +1 |
| t11 (PhI = 0, after reset) | `NEXT_W` | 6 | 10 | +1 |
| t12 (PhI = 1, CW = *the*) | `NEXT_W` | 6 | 10 | +1 |
| **t13 (PhI = 2, CW = *dog*)** | **`FLUSH_WG`** | **7** | **8** | **+3** |
| t14 (WGB empty) | `GET_W` | 4 | 11 | −3 |
| t15 (WGB = *dog*) | `NEXT_W` | 4 | 14 | −3 |

* Shared with t13: *the*@1, *is*@3, *a*@4 (3), PhI = 2 (1) and the comparison bit (3), giving overlap 7.
* Different: *dog*/*turtle*, *mammal*/*reptile*, CW, WGB. These are localist units, so they contribute distance only.
* k-WTA (K = 5) picks the five copies of t13, all of which vote `FLUSH_WG`, so the correct action is chosen.
* With one copy per state and K = 3 the vote would be a three-way tie between `FLUSH_WG`, `W_FROM_WK` and `NEXT_W`. Replaying K times makes the decision behave like a robust 1-NN when the state is close to a single training state, while keeping k-NN voting when several training episodes are similar.

**The lesson:** generalisation comes from features that do **not** depend on the particular nouns: word positions, function words, indices and especially the **comparison structure**, which carries the larger weight. The comparison bits encode the *role* a word plays ("the word I am holding appears at position 5"), not its identity.

### 7.5 Choosing among candidate memories

`RETR_AS` with the cue *reptile* picks one of three phrases at random. The exploitation FSM (architecture note §19.5; `ExploitArch` in [modes.cc](../src/modes.cc)) therefore, at a step whose best action is `RETR_AS`:

1. repeats `RETR_AS` up to `MaxNRetr` (100) times; the real trace shows **101** `RETR_AS` actions ([exploit_reptile.txt](traces/exploit_reptile.txt));
2. after each retrieval runs `RETR_EL_A` and reads the **dynamic bias DB** of `ElActfSt`;
3. if DB is lower than the best so far (`UpdateBestDBFlag`), stores this state as the best (`CHANGE_ST_A`);
4. finally restores the best state (`GET_ST_A`) and continues.

*the turtle is a reptile* resembles the training state *the dog is a mammal* far more closely than *reptile -s have cold blood* does, so it has the lowest DB and is kept. The answer is *turtle*. The same DB criterion picks the best complete answer when several are produced (`Exploitation` in [Command.cc L1183](../src/Command.cc#L1183)).

---

## 8. A tour of the code

| File | Lines | Role |
|---|---|---|
| [annabell_main.cc](../src/annabell_main.cc) | 163 | `main`, command-line parsing, `Interface` loop |
| [CommandFactory.cc](../src/CommandFactory.cc), [Command.cc](../src/Command.cc) | 2,115 | parsing of commands and sentences; drivers for each mode: `GetInputPhrase` (L1121), `Exploitation` (L1183), `BuildAs` (L1288), `TargetExploration` (L1312), `Reward` (L1465) |
| [Annabell.h](../src/Annabell.h), [Annabell.cc](../src/Annabell.cc) | 680 + 1,561 | declares and wires all SSMs (`Init`); per-step updates `PhUpdate` (L1205), `ElActfStUpdate` (L1379), `Update` (L1517), `StActRwdUpdate` (L1529) |
| [modes.cc](../src/modes.cc) | 1,758 | the five neural FSMs: `…Arch()` builds them, `…Update()` steps them |
| [ssm.h](../src/ssm.h), [ssm.cc](../src/ssm.cc) | 350 + 1,655 | neuron, link and map classes; activation, WTA variants, DHL |
| [fssm.cc](../src/fssm.cc), [ssm_file.cc](../src/ssm_file.cc) | | fast/sparse maps, save and load |
| [ssm_omp.cc](../src/ssm_omp.cc), [ssm_cuda.cu](../src/ssm_cuda.cu) | | OpenMP and CUDA versions of the sparse activation of `ElActfSt` (the hot loop) |
| [Monitor.cc](../src/Monitor.cc) | 869 | `.monitor` display, used to produce our traces |
| [sizes.h](../src/sizes.h), [AnnabellParams.cc](../src/AnnabellParams.cc) | | sizes (10-word phrases, 1,000-word lexicon, 120 k state-action neurons) and free parameters |

**Class hierarchy** (`ssm.h`): `nr` (neuron) and `lk` (link) → `vssm` (abstract map: wiring helpers, `Activ`, `Out`, WTA family) → `ssm` (1-D map), `ssm2d` (2-D map) → `ssm_io` (map with output links) → `ssm_as` (associative map: Build/Retrieve flags, `K`, `KWTA`, dynamic bias).

**One time step.** A mode driver in `Command.cc` calls, in order: the FSM update for the current mode (e.g. `ExploitUpdate`), the action maps' `ActivOut`, `StActRwdUpdate` (reward system, then `ElActfSt` decision or storage, then `ElAct`), and finally `Annabell::Update`. The last runs `ActUpdate` (gatekeeper flags and indices) and `PhUpdate`, which steps about 25 "levels" of maps in a fixed order chosen so that each buffer is read before it is overwritten (see the comments `//level 10`… in `PhUpdate`).

---

## 9. Results (Golosio et al., 2015)

* Five incremental training sessions: people, parts of the body, categorisation, communicative interactions, and navigation in a text-based virtual house. In total: 745 declarative sentences, 142 training questions, 700 test questions.
* **Four-round cross-validation.** Questions with similar structure were grouped; training questions were drawn from each group and the rest were used for testing. Test questions involve **different nouns, adjectives or verbs** from the training ones.

| Dataset | Average correct |
|---|---|
| People | 82.4 % |
| Parts of the body | 85.3 % |
| Categorisation | 95.3 % |
| Virtual environment (tasks) | 83.0–100 % depending on the number of training examples |

* **Conversation** modelled on the Warren-Leubecker corpus (CHILDES): type/token ratio 0.68 for ANNABELL vs 0.64 for the child.
* Answers about counting, age comparison, mapping *your friend* to a name, and pronouns, with **no** dedicated modules.
* Average answer time 9.5 s on an NVIDIA GK104 GPU.

---

## 10. Strengths, limitations and discussion questions

**Strengths**

* A complete language-processing loop in which every operation is carried out by threshold neurons and gates.
* Serial, compositional processing **emerges from learned control** of a small action set, which addresses a classic criticism of connectionism.
* One-shot, cumulative learning without forgetting; every decision can be traced back to stored episodes.
* Grounded in established psychology (Baddeley, Cowan, Oberauer) and with an analysable learning rule (k-NN).

**Limitations, mostly acknowledged by the authors**

* **Localist words** cannot express similarity (*dog* ~ *puppy*) and make the system sensitive to word position.
* **No grounding**: meaning is purely verbal (addressed by the later robotic work).
* Fixed sizes: 10-word phrases, ≤4-word focus, 1,000-word lexicon.

**Discussion questions for the seminar**

1. *How "tabula rasa" is it?* The operating-mode FSMs, the action set, the gate wiring, the exploration strategy and the feature weights (`WkEqWG_W = 3` …) are designed. Is this different in kind from an inductive bias in deep learning?
2. *Supervision.* The tutor supplies intermediate targets (`.wg`, `.ph`). How much of the "procedure" is in the tutor's head? Could the targets be discovered, for example by curiosity or by reinforcement learning with sparse reward?
3. *Search.* Exploration is blind random search (about 1,950 updates for one question). What would a smarter planner, or a model-based search over mental actions, look like?
4. *Memory growth.* Every rewarded step recruits K new neurons. What happens over a lifetime? Would consolidation or pruning keep the k-NN guarantee?
5. *Localist vs distributed.* What would change in the k-NN analysis if words were sparse distributed codes (e.g. from embeddings)?
6. *LLMs.* ANNABELL stores new facts permanently after one exposure, while an LLM keeps them only in context. Which properties of each could be combined (cf. the 2026 follow-up)?

---

## 11. Later work

| Year | Paper | Contribution |
|---|---|---|
| 2021 | Giorgi, Cangelosi & Masala, *Learning actions from natural language instructions using an ON-world embodied cognitive architecture*, Frontiers in Neurorobotics 15:626380 | First robotic instantiation (NAO humanoid). Spoken instructions are linked to percepts and motor representations; abstract words are learned incrementally at run time |
| 2023 | Giorgi, Golosio, Esposito, Cangelosi & Masala, *Conceptual development from the perspective of a brain-inspired robotic architecture*, Cognitive Systems Research 82:101151 | Implements the Concept Attainment Model: the robot learns, categorises and abstracts concepts from tutor cues, including multilingual labels |
| 2026 | Walmsley, Giorgi & Masala, *Continuous inference-time zero-shot learning in a cognitive architecture* (forthcoming) | Textbook-derived datasets (reading age 10–12). Supervised training accuracy 99.4 % vs 4.6–17.7 % for LoRA-fine-tuned LLMs; zero-shot accuracy 52.2 % vs 17.8 %. Knowledge persists beyond the context window |

---

## 12. Reproducing everything

```bash
# build and test the system
docker build -t annabell .
docker run --rm annabell test

# record the monitor trace used in the lecture
cd presentation/traces
echo ".f example1_trace.txt" | docker run --rm -i --user "$(id -u):$(id -g)" -v "$PWD:/work" annabell > console.txt
python3 condense_trace.py log.txt 17916 18750 > reward_mammal.txt   # line ranges: grep -n "Operating mode" log.txt
python3 condense_trace.py log.txt 19162 21567 > exploit_reptile.txt

# toy numbers and all slides/handout
cd .. && ./build.sh
```

The random seed is fixed (`seed: 12345` in the free parameters), so the trace can be reproduced exactly with the same build.

**Exercises**

1. Add *the cow is a mammal* to `example1` and ask *tell me a mammal* with `.x`. Which animal comes out, and why? (Think about `RndWnn` and DB.)
2. Teach *what is the turtle?* → *a reptile* (use `.wg turtle`, `.ph the turtle is a reptile`, `.wg a reptile`, `.rw`) and test *what is the eagle?*
3. Line up `reward_mammal.txt` (steps 0–18) against `exploit_reptile.txt` and find the step where a `RETR_AS` retrieval was rejected.
4. Change `WkEqWG_W` in a parameter file (`-pf`) to 1 and repeat exercise 2. Does generalisation degrade?

---

## 13. Glossary

**Subnetworks**

| Name | Meaning |
|---|---|
| `W`, `IW` | input word bits; input-word map (one neuron per known word) |
| `PhI`, `CurrPhI`, `NextPhI` | phrase index (reading head) and its hold/increment helpers |
| `InPhB`, `InPhFL` | input-phrase buffer and its front layer |
| `WkPhB`, `WkPhFL`, `CurrWkPh` | working-phrase buffer (phonological store) and helpers |
| `WkWfI` | working word from index (AND of `WkPhB` and `PhI`) |
| `CW` | current word |
| `WGB`, `WGFL`, `WGCW`, `WGI`, `WGIFL` | word-group buffer (focus of attention), front layer, gated current word, word-group index |
| `OutPhB` | output-phrase buffer |
| `PrevWkPh`, `PrevWG` | previous working phrase / word group (kept as part of the state) |
| `InEqW`, `WkEqW`, `WGEqW`, `OutEqW` | equal-word vectors: which slots contain the current word |
| `InEqWGWk`, `WkEqWGWk` | which slots contain word k (1–4) of the word group |
| `GoalPh`, `GoalWG`, `GoalI`, `GoalMem` | goal stack (phrase, word group, index, memory) |
| `MemPh`, `RemPh` | memorised-phrase index; remembered phrase (forcing links to `WkPhB`) |
| `RemPhfWG` | remembered phrase from word group (associative map) |
| `StartPh`, `StartWkPh` | first phrase of the current context |
| `StActI`, `StActMem` | state-action index and memory (reward system) |
| `ElActfSt` | elaboration action from state: the learned state → action map (central executive) |
| `ElAct`, `AcqAct`, `RwdAct` | elaboration, acquisition and reward action neurons |
| `ActFlags` | gatekeeper neurons (`GetFlag`, `WGFlag`, `RetrAs`, `FlushWG`, `NextPhIFlag`, …) |

**Terms**

| Term | Meaning |
|---|---|
| SSM | sparse signal map: a group of neurons with few active at a time |
| DHL | discrete Hebbian learning: weights saturated to ±W in one step |
| WTA / New-WTA / k-WTA | winner-take-all / always recruit an unused neuron / K winners |
| DB | dynamic bias of `ElActfSt`: the smaller it is, the closer the nearest stored states |
| Gatekeeper neuron | neuron whose output gates the flow of signal into a map |
| Mental action | elementary operation on working memory, triggered by one action neuron |

---

## 14. References

* Baddeley, A. (2000). The episodic buffer: a new component of working memory? *Trends in Cognitive Sciences*, 4(11), 417–423.
* Cover, T. M., & Hart, P. E. (1967). Nearest neighbor pattern classification. *IEEE Transactions on Information Theory*, 13(1), 21–27.
* Cowan, N. (2001). The magical number 4 in short-term memory. *Behavioral and Brain Sciences*, 24(1), 87–114.
* Giorgi, I., Cangelosi, A., & Masala, G. L. (2021). Learning actions from natural language instructions using an ON-world embodied cognitive architecture. *Frontiers in Neurorobotics*, 15, 626380.
* Giorgi, I., Golosio, B., Esposito, M., Cangelosi, A., & Masala, G. L. (2023). Conceptual development from the perspective of a brain-inspired robotic architecture. *Cognitive Systems Research*, 82, 101151.
* Golosio, B., Cangelosi, A., Gamotina, O., & Masala, G. L. (2015). A cognitive neural architecture able to learn and communicate through natural language. *PLoS ONE*, 10(11), e0140866. Supplementary appendices S1–S5 (S3: activation patterns; S4: k-NN proof; S5: architecture).
* Golosio, B. et al. (2015). *The ANNABELL system architecture*, v2.0.9 (`doc/annabell-2.0.9-architecture.pdf`) and *ANNABELL manual* (`doc/annabell-2.0.9-manual.pdf`).
* Langley, P., Laird, J. E., & Rogers, S. (2009). Cognitive architectures: research issues and challenges. *Cognitive Systems Research*, 10(2), 141–160.
* Newell, A. (1990). *Unified Theories of Cognition*. Harvard University Press.
* Oberauer, K. (2002). Access to information in working memory. *JEP: Learning, Memory, and Cognition*, 28(3), 411–421.
* Walmsley, C., Giorgi, I., & Masala, G. (forthcoming). Continuous inference-time zero-shot learning in a cognitive architecture.
