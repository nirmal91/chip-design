# Chip Design Complete Study Guide (Atoms -> Transistors -> Gates -> Verilog)

A complete, jargon-free study guide from pure silicon atoms to transistors, logic gates, Verilog, and Yosys synthesis, paired with standalone HTML animations in [`visuals/`](visuals/).

---

## Table of Contents

1. [The Big Picture: How Chip Design Works & What CAD Means](#1-the-big-picture-how-chip-design-works--what-cad-means)
2. [Your First Verilog Chip: Pins vs. LEDs vs. Logic Gates](#2-your-first-verilog-chip-pins-vs-leds-vs-logic-gates)
3. [How Code (`a + b`) Becomes Logic Gates](#3-how-code-a--b-becomes-logic-gates)
4. [Atoms & Materials: Pure Silicon, Phosphorus & Boron](#4-atoms--materials-pure-silicon-phosphorus--boron)
5. [Electrons vs. Holes (Why Not Positrons?)](#5-electrons-vs-holes-why-not-positrons)
6. [The Border Wall (`Phos | Boron`) & Battery Push/Pull](#6-the-border-wall-phos--boron--battery-pushpull)
7. [Inside NMOS (`Phos | Boron | Phos`) & PMOS (`Boron | Phos | Boron`)](#7-inside-nmos-phos--boron--phos--pmos-boron--phos--boron)
8. [The 3 Legs (`G`, `S`, `D`) & The "Open vs. Closed" Word Trap](#8-the-3-legs-g-s-d--the-open-vs-closed-word-trap)
9. [Why PMOS Always Lives on Top (`3.3V`) & NMOS Always Lives on Bottom (`0V`)](#9-why-pmos-always-lives-on-top-33v--nmos-always-lives-on-bottom-0v)
10. [The Floating Wire Problem & Why CMOS Uses 2 Transistors Per Inverter](#10-the-floating-wire-problem--why-cmos-uses-2-transistors-per-inverter)
11. [The Forbidden Middle Zone & Why Modern CPUs Get Hot](#11-the-forbidden-middle-zone--why-modern-cpus-get-hot)
12. [Why `AND` Needs 6 Transistors Instead of 4 (All Logic Gate Counts)](#12-why-and-needs-6-transistors-instead-of-4-all-logic-gate-counts)
13. [Getting a Physical Chip Delivered & Visuals Index](#13-getting-a-physical-chip-delivered--visuals-index)
14. [Reading Verilog: Syntax, Special Characters, MUX Gates & Parallel Hardware](#14-reading-verilog-syntax-special-characters-mux-gates--parallel-hardware)
15. [From Verilog to Physical Silicon: FPGA vs. ASIC & Yosys](#15-from-verilog-to-physical-silicon-fpga-vs-asic--yosys)
16. [How to Run & Visually See Your Chip in Simulation](#16-how-to-run--visually-see-your-chip-in-simulation)

---

## 1. The Big Picture: How Chip Design Works & What CAD Means

### How does chip design work from scratch?
Modern chips are built in 5 layers:
1. **Transistors:** Microscopic electronically-controlled ON/OFF switches.
2. **Logic Gates:** 2–12 transistors wired together (`NOT`, `NAND`, `NOR`, `AND`, `OR`, `XOR`).
3. **HDL (Verilog):** Code describing your circuit. **Key mental shift:** Verilog does *not* run line-by-line like Python — it is a blueprint of physical wires and gates that all exist simultaneously.
4. **Simulation:** Running a virtual testbench (`iverilog`) to flip virtual pins and verify outputs before touching hardware.
5. **Synthesis & Physical Hardware:** Compiling Verilog into gates and loading them onto a reconfigurable **FPGA** chip or fabricating custom silicon (**ASIC**).

### What is CAD and why does everyone bring it up around chips?
**CAD (Computer-Aided Design)** shows up at **three different hardware layers**:
- **Chip CAD / EDA (Electronic Design Automation):** Software that turns your Verilog code into microscopic logic gates, places them on a silicon grid, and routes billions of nanoscale wires without short circuits (e.g., **Yosys / OpenLane / nextpnr**, **Cadence**, **Synopsys**). Outputs an FPGA **bitstream** or a silicon-fab **GDSII** file.
- **PCB CAD:** Designs the physical fiberglass circuit board + copper traces connecting the chip to USB-C, power, buttons, and LEDs (e.g., **KiCad**, **Altium**, **EasyEDA**).
- **3D / Mechanical CAD:** Designs physical cases, mounts, and enclosures (`.STEP` files in **Onshape**, **Fusion 360**, **SolidWorks**).

---

## 2. Your First Verilog Chip: Pins vs. LEDs vs. Logic Gates

### Q: Looking at `my_first_chip.v` (`a[3:0]`, `b[3:0]`, `op[1:0]`, `result[3:0]`, `carry`), does `4 + 4 + 2 + 5 = 15` mean 15 LEDs or 15 logic gates?
**Neither — `15` is the exact number of external PINS (metal legs on the outside of the chip):**
- **10 Input pins (switches):** `a[3:0]` (4) + `b[3:0]` (4) + `op[1:0]` (2)
- **5 Output pins (LEDs):** `result[3:0]` (4) + `carry` (1) -> you only need **5 LEDs** to read the output.

**Inside the chip, there are way more than 15 gates!** Running real Chip CAD (`yosys`) on [`src/my_first_chip.v`](src/my_first_chip.v) produces:
- **67 logic gates** (`30 AND`, `20 OR`, `9 XOR`, `7 NOT`, `1 MUX`) ≈ **~300–400 real CMOS transistors**.
- On a **Lattice iCE40 FPGA** (like the Alchitry Cu V2 with 7,680 LUT4 blocks): **21 LUT4 + 8 Carry cells** — only **0.27%** of the FPGA!
- *Key takeaway:* **Pins (outside) ≠ Gates (inside).** A smartphone chip has ~1,500 external pins, yet **20+ billion transistors** inside.
- Interactive visual: `visuals/chip_playground.html`

---

## 3. How Code (`a + b`) Becomes Logic Gates

### Q: How did writing `a + b` in Verilog turn into `AND`, `OR`, and `XOR` logic gates?
Start with adding **two 1-bit numbers** (`A + B`):
- `0 + 0 = 00` (`Carry = 0, Sum = 0`)
- `0 + 1 = 01` (`Carry = 0, Sum = 1`)
- `1 + 0 = 01` (`Carry = 0, Sum = 1`)
- `1 + 1 = 10` (`Carry = 1, Sum = 0`)

Look at the pattern:
- **`Sum`** is `1` only when `A` and `B` are **different** -> literally **1 `XOR` gate** (`A ^ B`).
- **`Carry`** is `1` only when **both** `A` and `B` are `1` -> literally **1 `AND` gate** (`A & B`).

Those 2 gates form a **Half Adder** (`visuals/half_adder_explorer.html`). When you write 4-bit `a + b`, `a - b`, `a & b`, `a ^ b`, and `case (op)` in Verilog, CAD (`yosys`) automatically chains 4 bit-adders, builds a subtractor, places parallel `AND`/`XOR` gates, wires a gate-based switchboard (multiplexer), and simplifies redundant gates with Boolean algebra -> **67 gates**.

### Q: What is the difference between a transistor and a logic gate?
- **Transistor** = **1** microscopic electrically-controlled switch.
- **Logic Gate** (`NOT`, `NAND`, `AND`, `OR`, `XOR`) = **2 to 12 transistors** wired together in series/parallel (`visuals/transistor_to_gate.html`).

---

## 4. Atoms & Materials: Pure Silicon, Phosphorus & Boron

### Q: What happens when Boron and Phosphorus are NOT involved (Pure Silicon)?
- **Silicon (`Si`, atomic #14, electron shells `2, 8, 4`)** has **4** outer-shell electrons.
- Every interior Silicon atom shares 1 electron with each of its **4 nearest Silicon neighbors** (`4 + 4 = 8` full outer shell).
- Every outer electron is locked tightly inside a covalent bond -> **0 free charge carriers** -> **pure Silicon does not conduct electricity.**

### Q: Is a big Silicon wafer made up of separate Silicon–Silicon pairs? Does the atom count have to be a multiple of 4?
- **No — not separate pairs!** A 12-inch Silicon wafer is grown as **one single, giant, unbroken 3D diamond-like crystal lattice** (`~10²⁴` atoms all linked to 4 neighbors in 3D). (`visuals/silicon_crystal_3d.html`)
- **No — not a multiple of 4!** Atoms share neighbors (e.g., 1 center `Si` + its 4 neighbors = **5** atoms; a `3 × 3` grid = **9** atoms), and the wafer is sliced into a circle, cutting across trillions of outer surface atoms.

### Q: Why is it called *Silicon* Valley (and not Germanium Valley)?
- The very first 1947 transistor used Germanium, **but** Germanium's oxide (`GeO₂`) dissolves in water.
- Heating **Silicon** in oxygen grows a flawless, waterproof, mirror-smooth layer of **Quartz Glass (`SiO₂`)** directly on its own surface — even just a few atoms thick! That glass is the exact **Oxide** insulator underneath every transistor's Gate (`G`).

### Q: How do Phosphorus and Boron change Silicon? (Exact atomic numbers)

| Element | Atomic # | Shells (Inner -> Outer) | Outer Electrons | Result in Silicon Crystal | Type & Naming Trap! |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Silicon (`Si`)** | **14** | `2, 8, 4` | **4** | All 4 bonded -> **0 free carriers** | Pure (Insulator) |
| **Phosphorus (`P`)** | **15** | `2, 8, 5` | **5** | 4 bond with `Si`; **5th electron breaks free** (`−1`) | **`N`-type** *(Negative — trap: `P`hosphorus starts with P, yet makes `N`-type!)* |
| **Boron (`B`)** | **5** | `2, 3` | **3** | Only 3 bonds -> **1 missing electron (`+1` hole)** | **`P`-type** *(Positive)* |

- Visuals: `visuals/doping_atoms_movie.html`, `visuals/nmos_pmos_chemistry.html`

---

## 5. Electrons vs. Holes (Why Not Positrons?)

### Q: Why are moving charges electrons in NMOS and positrons in PMOS?
- They are **NOT positrons** *(positrons are antimatter and would annihilate on contact with electrons!)*. They are called **holes** — literally **empty seats where an electron is missing**.
- **Physical truth:** Protons are bolted inside atomic nuclei and **never** move. In **both** NMOS and PMOS, **only electrons ever physically move!**
  - In **NMOS (Phosphorus):** Tracking 1 loose free electron zipping across an open highway (`− -> +`) is simple.
  - In **PMOS (Boron):** Picture a packed row of 1,000 movie seats with 1 empty seat. Neighboring electrons hop **Left** one by one into the empty seat -> making the **1 empty seat** zip smoothly to the **Right** (`+ -> −`), just like a rising air bubble in water! Removing a `−1` electron leaves a net **`+1`** charge at that spot, so the moving empty seat behaves identically to a `+1` charge.
- **Bonus consequence:** Because holes move via tightly-bonded electrons awkwardly hopping seat-to-seat (while NMOS electrons fly freely), **PMOS is ~2x slower than NMOS** (so chip designers draw PMOS ~2x wider!).

---

## 6. The Border Wall (`Phos | Boron`) & Battery Push/Pull

### Q: What happens when Phosphorus (`−`) touches Boron (`+`) with NO battery attached?
- Right at the meeting border, a few loose `−` electrons from the Phos side hop across and fill nearby empty `+` holes on the Boron side.
- That border strip now has **0 extra electrons and 0 empty holes** — it becomes an emptied-out **blocking wall** (Depletion Zone, ~`0.7V` tall in Silicon).
- Once that tiny wall settles, **everything stops completely -> 0 flow.**

### Q: When a battery is connected to `Phos | Boron`, how is the `+` and `−` impact determined?
One simple rule: **Same signs PUSH apart; opposite signs PULL together.**
- **Case 1 — Battery `(−)` on Phos, `(+)` on Boron -> FLOWS (Forward Bias):**
  - Battery `(−)` pushes Phos's `(−)` electrons inward; battery `(+)` pushes Boron's `(+)` holes inward.
  - The dead middle wall is crushed -> **continuous current loops around the circuit!**
  - Visual: `visuals/pb_forward_loop.html`
- **Case 2 — Battery `(+)` on Phos, `(−)` on Boron -> BLOCKED (Reverse Bias):**
  - Battery `(+)` pulls Phos's `(−)` electrons outward to the far edge; battery `(−)` pulls Boron's `(+)` holes outward to the far edge.
  - Both sides move *away* from the border -> **the empty middle wall stretches huge -> 0 flow!**
  - Visual: `visuals/pb_reverse_loop.html`

So a single `Phos | Boron` junction is a **one-way valve** (a **Diode** / LED), NOT a full OFF switch.

---

## 7. Inside NMOS (`Phos | Boron | Phos`) & PMOS (`Boron | Phos | Boron`)

### Why 3 pieces (`Phos | Boron | Phos`) instead of 2 (`Phos | Boron`)?
Because 2 pieces only block 1 direction! Putting **two opposite one-way walls back-to-back** guarantees that whichever way you hook up a battery, **one of the two walls ALWAYS faces backward and blocks all flow** (`visuals/why_npn_blocks.html`).

### NMOS = `Phos (S) | Boron (Middle) | Phos (D)` — ON at `+3.3V`, OFF at `0V`
- **Stage 0 — Bare silicon (no battery, no gate):** Two small, equal, calm border walls settle and stop. Nothing moves; neither wall grows (`visuals/nmos_bare_loop.html`).
- **Stage 1 — Add battery (`−` on Left `S`, `+` on Right `D`), `Gate = 0V` (OFF):** Right `Phos (D)` gets `(+)` -> pulls its `(−)` electrons far right -> **Right Wall stretches wide -> 0 flow** (`visuals/nmos_off_loop.html`).
- **Stage 2 — Apply `Gate = +3.3V` (ON!):** `+3.3V` on the Metal Gate pushes Boron's `(+)` holes **down** through the glass (`SiO₂`) and pulls a **`(−)` electron carpet** **up** right under the glass -> connects `Phos (S)` straight to `Phos (D)` -> **`(−)` electrons flow `S -> D`!** (`visuals/nmos_on_loop.html`)

### PMOS = `Boron (S) | Phos (Middle) | Boron (D)` — OFF at `+3.3V`, ON at `0V`
- **Stage 0 — Bare silicon (no battery, no gate):** Exact mirror — two small, equal, calm border walls settle and stop (`visuals/pmos_bare_loop.html`).
- **Stage 1 — Add battery (`+` on Left `S`, `−` on Right `D`), `Gate = +3.3V` (OFF):** Gate matches `S (+3.3V)` (zero pull for `+` holes), and Right `Boron (D)` gets `(−)` -> **Right Wall stretches wide -> 0 flow** (`visuals/pmos_off_loop.html`).
- **Stage 2 — Apply `Gate = 0V` (ON!):** `0V` is **`−3.3V` lower than `S (+3.3V)`** -> pushes Phos's `(−)` electrons **down** and pulls a **`(+)` hole carpet** **up** right under the glass -> connects `Boron (S)` straight to `Boron (D)` -> **`(+)` holes flow `S -> D`!** (`visuals/pmos_on_loop.html`)

### Q: Why is the battery flipped (`S = −, D = +` in NMOS vs. `S = +, D = −` in PMOS)?
Because **`S` (Source)** is always where the moving charges **start**!
- NMOS carries **`(−)` electrons** -> so `S` gets **`(−)` (`0V`)** to push them out toward `D (+)`.
- PMOS carries **`(+)` holes** -> so `S` gets **`(+)` (`+3.3V`)** to push them out toward `D (−)`.

---

## 8. The 3 Legs (`G`, `S`, `D`) & The "Open vs. Closed" Word Trap

### What do `G`, `S`, `D` stand for? (And why `G` is NOT "Ground"!)
- **`G` = Gate** *(NOT Ground!)* — **The Input** (metal plate over glass insulator; receives `0V` or `3.3V`).
- **`S` = Source** — **The Baseline / Starting Point** where moving charges enter (`0V` Ground for NMOS; `3.3V` Power for PMOS).
- **`D` = Drain** — **The Output** where moving charges exit.
- **Q: Why is Left Phos called `S` and Right Phos called `D`?** Physically, the two pockets are **100% identical twins**! They only get the names `S` and `D` based on which direction the moving charges flow once wired up.
- Visual: `visuals/gds_magnet_movie.html`

### Full Forms of NMOS, PMOS & CMOS
- **NMOS** = **N**-type **M**etal-**O**xide-**S**emiconductor *(N-channel MOSFET)*
- **PMOS** = **P**-type **M**etal-**O**xide-**S**emiconductor *(P-channel MOSFET)*
- **CMOS** = **C**omplementary **M**etal-**O**xide-**S**emiconductor *(both paired together)*
- **`M-O-S`** literally describes the 3-layer vertical sandwich: **Metal** (`G`) -> **Oxide** (`SiO₂` glass) -> **Semiconductor** (Silicon).

### The "Open vs. Closed" Word Trap
- **Everyday English:** "open door" = flow; "closed door" = blocked.
- **Electronics (opposite!):** **Closed switch** = connected (**FLOWING**); **Open circuit** = gap (**BLOCKED**); **Short circuit** = bad direct connection from `3.3V` straight to `0V` Ground!

| Transistor | **`S`** (Baseline) | **`G`** (Input) | Electricity Flow (`S` <-> `D`) | Electrical Term | **`D`** (Output) |
| :--- | :---: | :---: | :--- | :--- | :---: |
| **PMOS** | `3.3V` | **`0`** (`0V`) | **FLOWING** | **Closed switch** *(connected)* | **`1`** (`3.3V`) |
| **PMOS** | `3.3V` | **`1`** (`3.3V`) | **BLOCKED** | **Open circuit** *(disconnected)* | *(OFF)* |
| **NMOS** | `0V` | **`1`** (`3.3V`) | **FLOWING** | **Closed switch** *(connected)* | **`0`** (`0V`) |
| **NMOS** | `0V` | **`0`** (`0V`) | **BLOCKED** | **Open circuit** *(disconnected)* | *(OFF)* |

---

## 9. Why PMOS Always Lives on Top (`3.3V`) & NMOS Always Lives on Bottom (`0V`)

### Q: Is NMOS always on bottom and PMOS always on top? Why can't we swap them?
**Yes — in standard CMOS gates, PMOS is ALWAYS on top (`3.3V`) and NMOS is ALWAYS on bottom (`0V`):**
- **P = Pour (`3.3V`):** PMOS fills a wire cleanly to **100% (`3.3V` = strong `1`)**, but chokes off early at **~22% (`0.7V` = weak `0`)** if asked to empty it.
- **N = Nothing (`0V`):** NMOS drains a wire cleanly to **0% (`0.0V` = strong `0`)**, but chokes off early at **~78% (`2.6V` = weak `1`)** if asked to fill it.
- **Why?** A transistor needs a `~0.7V` difference between `G` and `S` to stay ON. When you try to fill with NMOS (or drain with PMOS), the rising/falling output wire pushes back against the Gate and shuts the transistor off `0.7V` before the finish line!
- Visuals: `visuals/pmos_nmos_cups_movie.html`, `visuals/cmos_on_one_wafer.html`

---

## 10. The Floating Wire Problem & Why CMOS Uses 2 Transistors Per Inverter

### Q: Why can't a `NOT` gate (Inverter) use just 1 transistor? What is the floating wire problem?
Think of a sealed water pipe with no drain:
- **Example 1 (The Haunted Button):** Connect a physical button between `3.3V` and an FPGA input pin with no pull-down resistor. Press it -> solid `1`. Release it -> pin is connected to **nothing (floating)**. It acts like a tiny radio antenna picking up static from your hand and 60Hz room hum -> the LED flickers randomly when you wave your hand nearby! *(Fixed on boards using a pull-down or pull-up resistor.)*
- **Example 2 (Inside a Chip):** With only 1 switch, opening it leaves trapped voltage on the output wire (capacitance) with nowhere to drain — or adding a resistor leaks constant current & heat whenever ON.
- **The CMOS Fix (2 Transistors: 1 PMOS top + 1 NMOS bottom):**
  - **Input = `0` (`0V`):** Top PMOS FLOWING, bottom NMOS BLOCKED -> **Output = `1` (`3.3V`)**, zero leak.
  - **Input = `1` (`3.3V`):** Top PMOS BLOCKED, bottom NMOS FLOWING -> **Output = `0` (`0V`)**, zero leak.
- Visuals: `visuals/floating_wire_demo.html`, `visuals/cmos_water_pipe_diagram.html`, `visuals/cmos_shared_io_valves.html`, `visuals/cmos_flow_movie.html`

### Q: When Input is `3.3V`, why do particles flow FROM the Output wire DOWN into Ground? Shouldn't things always flow TO the Output wire?
**No — and this is a super important realization!** Think of the Output wire as a **tiny glass cup** (electrical capacitance). The **water level (voltage)** inside the cup is the bit (`3.3V` = full = `1`, `0.0V` = empty = `0`):
- **Switching Output `0 -> 1` (Input = `0V`, PMOS ON):** To fill an empty cup, water **must flow INTO** the Output wire (`3.3V Supply -> PMOS -> Output`). Once full at `3.3V`, flow stops.
- **Switching Output `1 -> 0` (Input = `3.3V`, NMOS ON):** To empty a full cup back to `0V`, the charge trapped inside the Output wire **must flow OUT of** the Output wire and down the drain (`Output -> NMOS -> 0V Ground`)! Once empty at `0V`, flow stops.
- **Key takeaway:** Logic wires don't carry a constant river of electricity from left to right. They just **fill up** (charge flows IN) and **drain out** (charge flows OUT) like tiny buckets!

---

## 11. The Forbidden Middle Zone & Why Modern CPUs Get Hot

### Q: Even with 2 transistors (CMOS), the forbidden middle zone and short circuit aren't completely solved. Why?
- Real transistors behave like gradual valves: **NMOS** starts turning ON above **`~0.7V`**, while **PMOS** stays ON all the way up to **`~2.6V`**.
- Between `0.7V` and `2.6V` (worst right at **`1.65V`** — the **Forbidden Middle Zone**), **BOTH PMOS and NMOS are ON at the exact same time** -> electricity shoots straight from `3.3V` Power -> through PMOS -> through NMOS -> into `0V` Ground (**short-circuit / shoot-through current + heat**).
- **What CMOS solves (99.9% of the time):** Because the previous gate slams wires cleanly to `0V` or `3.3V`, wires *never park* in the middle zone. While idle, current is ~zero!
- **What physics CANNOT avoid (Why CPUs heat up!):** Voltage cannot teleport from `0V` to `3.3V` — it *must* cross `1.65V` for ~10 picoseconds on every single flip! At **4 GHz** (4 billion switches/sec × billions of transistors), those brief crossings (plus charging wire capacitance) generate **100+ Watts of heat**!
- Visuals: `visuals/cmos_forbidden_zone.html`, `visuals/cmos_shared_io_valves.html`, `visuals/cmos_flow_movie.html`

---

## 12. Why `AND` Needs 6 Transistors Instead of 4 (All Logic Gate Counts)

### Q: If `AND` has 2 inputs, why doesn't it only need 4 transistors (2 PMOS + 2 NMOS)?
Try building a 4-transistor 2-input gate with **PMOS on top (`3.3V`)** and **NMOS on bottom (`0V`)**:
- Stack **2 NMOS in series** on the bottom (`A`, `B`) and **2 PMOS in parallel** on the top (`A`, `B`).
- When **BOTH `A = 1` AND `B = 1`**, both bottom NMOS turn ON -> **bottom (`0V`) wins -> Output = `0`!**
- When **either `A = 0` OR `B = 0`**, a top PMOS turns ON -> **top (`3.3V`) wins -> Output = `1`!**
- Check the truth table: `(0,0)->1`, `(0,1)->1`, `(1,0)->1`, **`(1,1)->0`** -> **that's `NAND` (opposite of `AND`), NOT `AND`!**
- Because NMOS can't move to the top (gets stuck at 78%), silicon glues a **2-transistor `NOT` Inverter** onto the output of **`NAND`** to flip `0 -> 1`:
  - **`AND` = `NAND` (4) + `NOT` (2) = 6 transistors!**
  - **`OR` = `NOR` (4) + `NOT` (2) = 6 transistors!**
  - **`XOR`** needs flipped copies `NOT A` and `NOT B` (2 Inverters = 4 transistors) + a 4–8 transistor switch network = **8–12 transistors**.
- Visuals (one per gate): `visuals/gate_not_2t.html`, `visuals/gate_nand_4t.html`, `visuals/gate_nor_4t.html`, `visuals/gate_and_6t.html`, `visuals/gate_or_6t.html`, `visuals/gate_xor_8t.html`, `visuals/nand_to_and_6t.html`

| Gate | Inputs | CMOS Transistors | Built From |
| :--- | :---: | :---: | :--- |
| **`NOT` (Inverter)** | 1 | **2** | 1 PMOS (top) + 1 NMOS (bottom) |
| **`NAND`** | 2 | **4** | 2 PMOS parallel (top) + 2 NMOS series (bottom) |
| **`NOR`** | 2 | **4** | 2 PMOS series (top) + 2 NMOS parallel (bottom) |
| **`AND`** | 2 | **6** | `NAND` (4) + `NOT` Inverter (2) |
| **`OR`** | 2 | **6** | `NOR` (4) + `NOT` Inverter (2) |
| **`XOR`** | 2 | **8–12** | 2 Inverters (`NOT A`, `NOT B`) + switch network |

### The 3-Rule DIY Recipe (How to Derive ANY CMOS Gate Yourself)
Once you know PMOS (`3.3V` top, FLOWING when `G = 0`) and NMOS (`0V` bottom, FLOWING when `G = 1`), you never have to memorize a single gate:
1. **Pick the bottom NMOS network first** to decide when `Out` should drain to `0`:
   - **Series** = BOTH must be `1` to drain (`A AND B -> Out = 0` -> makes **`NAND`**).
   - **Parallel** = EITHER `1` drains (`A OR B -> Out = 0` -> makes **`NOR`**).
2. **Make the top PMOS network the exact opposite (dual):**
   - If bottom is **Series**, make top **Parallel** (and vice versa). That guarantees top and bottom are NEVER both ON at the same time (no short circuits!).
3. **Want the non-inverted version (`AND`, `OR`)?**
   - Just tack a **2-transistor `NOT` Inverter** onto the output (`NAND + NOT = AND`, `NOR + NOT = OR`).

### Q: Why is `XOR` so weird? Why does it need 2 Inverters at the start and 8 transistors arranged in 4 lanes in the middle?
Use the exact **Series = AND / Parallel = OR** rule!
- **Why 2 Inverters (`!A` & `!B`) at the start?**
  - Bottom **NMOS** ONLY turns ON when its Gate = **`1`**. So how can NMOS detect `A = 0` AND `B = 0`? It can't directly! Flip `A` and `B` first with two `2T NOT` gates so `0,0` becomes `!A = 1, !B = 1` — now NMOS turns ON! (And the exact same `!A`, `!B` let top **PMOS** detect `1`s by flipping them to `0`s!)
- **Why 8 transistors in 4 lanes in the middle?**
  - **Bottom NMOS (drains to `0` when SAME = `(0,0) OR (1,1)`):**
    - **Lane 1 (Series):** `NMOS(!A)` + `NMOS(!B)` -> detects `A=0 AND B=0`
    - **Lane 2 (Series):** `NMOS(A)` + `NMOS(B)` -> detects `A=1 AND B=1`
    - Placed **in Parallel** so **EITHER** `0,0` **OR** `1,1` drains Output to `0`! *(4 transistors)*
  - **Top PMOS (pours `1` when DIFFERENT = `(0,1) OR (1,0)`):**
    - **Lane 1 (Series):** `PMOS(A)` + `PMOS(!B)` -> detects `A=0 AND B=1`
    - **Lane 2 (Series):** `PMOS(!A)` + `PMOS(B)` -> detects `A=1 AND B=0`
    - Placed **in Parallel** so **EITHER** `0,1` **OR** `1,0` pours `3.3V` to Output! *(4 transistors)*
  - **Total:** `4T` (2 inverters) + `4T` (bottom NMOS) + `4T` (top PMOS) = **12 transistors**, and for every possible input, **exactly 1 of the 4 lanes wins** while the other 3 are blocked!
- Visuals: `visuals/xor_why_inverters.html`, `visuals/xor_lego_build.html`

---

## 13. Getting a Physical Chip Delivered & Visuals Index

### Verified In-Stock Beginner FPGA Boards (Checked Live Dec 2026)
- **Fast US Delivery (Recommended):** **Alchitry Cu V2 (\$59.99, free US shipping)** + optional snap-on **Alchitry Io V2 (\$19.99 — 24 DIP switches, 24 LEDs, 5 buttons, 7-segment display)** from `shop.alchitry.com` (also in stock at SparkFun). Uses Lattice `iCE40-HX8K` (100% open-source toolchain).
- **Lowest Cost (Ships from China):** **Sipeed Tang Nano 20K (\$31.90)** at `spotpear.com` (Gowin `GW2AR-18`, 6 LEDs, 2 buttons, HDMI, USB-C).
- **Real Custom Silicon (6–12 months, ~\$150–\$300):** **Tiny Tapeout** (`tinytapeout.com`) fabricates your Verilog on a real foundry silicon wafer!

### Standalone Animations Saved in `visuals/`
- **Atoms & Doping:** `silicon_crystal_3d.html`, `doping_atoms_movie.html`, `nmos_pmos_chemistry.html`
- **Single Wall (`Phos | Boron`):** `pb_forward_loop.html`, `pb_reverse_loop.html`, `np_battery_push_pull.html`
- **NMOS (`Phos | Boron | Phos`):** `why_npn_blocks.html`, `nmos_bare_loop.html`, `nmos_off_loop.html`, `nmos_on_loop.html`, `how_gate_erases_wall.html`, `how_transistor_is_made.html`
- **PMOS (`Boron | Phos | Boron`):** `pmos_bare_loop.html`, `pmos_off_loop.html`, `pmos_on_loop.html`
- **G, S, D & Strong 1 / Strong 0:** `gds_magnet_movie.html`, `pmos_nmos_cups_movie.html`, `cmos_on_one_wafer.html`
- **Floating Wire, CMOS Inverter & CPU Heat:** `floating_wire_demo.html`, `cmos_water_pipe_diagram.html`, `cmos_shared_io_valves.html`, `cmos_forbidden_zone.html`, `cmos_flow_movie.html`
- **Every Logic Gate (Overview + 20 Individual Truth-Table Row Loops):**
  - **NOT (2T):** `gate_not_2t.html`
  - **NAND (4T):** `gate_nand_4t.html`, `nand_case_00.html`, `nand_case_01.html`, `nand_case_10.html`, `nand_case_11.html`
  - **NOR (4T):** `gate_nor_4t.html`, `nor_case_00.html`, `nor_case_01.html`, `nor_case_10.html`, `nor_case_11.html`
  - **AND (6T):** `gate_and_6t.html`, `nand_to_and_6t.html`, `and_case_00.html`, `and_case_01.html`, `and_case_10.html`, `and_case_11.html`
  - **OR (6T):** `gate_or_6t.html`, `or_case_00.html`, `or_case_01.html`, `or_case_10.html`, `or_case_11.html`
  - **XOR (12T):** `xor_why_inverters.html`, `xor_step_by_step.html`, `xor_lego_build.html`, `gate_xor_8t.html`, `xor_case_00.html`, `xor_case_01.html`, `xor_case_10.html`, `xor_case_11.html`
  - **Your Chip & Adders:** `transistor_to_gate.html`, `half_adder_explorer.html`, `chip_playground.html`
  - **Verilog -> Silicon & Yosys Diagrams:** `verilog_fpga_vs_asic_diagram.jpg`, `my_first_chip_rtl_yosys.png`, `my_first_chip_gates_yosys.png`

---

## 14. Reading Verilog: Syntax, Special Characters, MUX Gates & Parallel Hardware

### Q: Does Verilog get compiled or executed?
Yes—down **two different paths**:
1. **Synthesis (making real hardware):** Tools like `yosys` compile [`src/my_first_chip.v`](src/my_first_chip.v) into a **netlist** of physical logic gates (`AND`, `OR`, `XOR`, `NOT`, `MUX`), then into an FPGA bitstream or custom silicon GDSII mask. Once on hardware, **nothing executes line by line**—every gate exists simultaneously.
2. **Simulation (testing on your PC):** `iverilog` compiles your chip + testbench (`test/tb_my_first_chip.v`) into a simulator program (`build/sim.vvp`), and `vvp` runs it on your CPU, pretending to be a lab bench flipping virtual voltages nanosecond by nanosecond.

### Q: How do I read [`src/my_first_chip.v`](src/my_first_chip.v)? What do all the keywords & symbols mean?
- `module ... endmodule` — Defines a chip package with external pins.
- `input` / `output` — Pin direction.
- `[3:0]`, `[1:0]` — Bus (wire bundle) width written `[MSB:LSB]`. `[3:0]` = 4 parallel wires (holding `0`–`15`); no brackets = 1 single wire.
- **`wire` vs. `reg` (Why aren't `a`, `b`, `op` declared `reg`?):**
  - Classic Verilog's rule depends on **who drives (assigns) the signal inside that module**, NOT whether there is memory!
  - `a`, `b`, `op` are **`input` pins** driven from *outside* the chip (we only read them inside `my_first_chip`), so Verilog requires them to be `wire`.
  - `result` and `carry` are assigned inside an `always` block (`result = ...;`), so Verilog's grammar requires them to be declared `reg`—even though `always @(*)` synthesizes into pure combinational wires with zero memory!
  - *(Note: In [`test/tb_my_first_chip.v`](test/tb_my_first_chip.v), the types flip—the testbench drives `a`, `b`, `op` inside `initial`/`task` so they are `reg`, while `result` and `carry` are driven by the chip so they are `wire`. Modern SystemVerilog replaces both with `logic`.)*
- `always @(*)` — `@` means "trigger whenever...", `(*)` means "any input read inside this block changes." Tells the synthesizer: **pure combinational logic** (no clock, no memory).
- `begin ... end` — Code-block delimiters (equivalent to `{ ... }` in C/JS, because Verilog reserves `{ }` for bit concatenation).
- **Sized literals (`<bits>'<base><value>`):** `4'b0000` (4-bit binary), `1'b0` (1-bit binary), `2'b01` (2-bit binary), `4'd12` (4-bit decimal = `1100`).
- `&` / `^` — Bitwise `AND` / bitwise `XOR` (4 parallel gates wired bit-by-bit).
- Setting defaults (`result = 4'b0000; carry = 1'b0;`) at the top of `always @(*)` prevents the synthesizer from inferring accidental memory latches when a branch doesn't assign `carry`.

### Q: How do lines 38–39 (`{carry, result} = {1'b0, a} + {1'b0, b};`) work?
- **`{ ... }` is bit concatenation (gluing wires together)**, NOT a code block.
- `{1'b0, a}` prepends one `0` bit to the left of 4-bit `a`, widening it to a **5-bit** wire bundle (same numeric value, 1 extra bit of headroom so carry/borrow isn't truncated).
- **`ADD` example (`12 + 7`):**
  - `{1'b0, 4'd12}` = `5'b01100` (12), `{1'b0, 4'd7}` = `5'b00111` (7)
  - `01100 + 00111` = `5'b10011` (19) -> splits into `carry = 1'b1` (overflow!) and `result = 4'b0011` (`3`, since `16 + 3 = 19`).
- **`SUB` example:**
  - `9 - 4`: `5'b01001 - 5'b00100` = `5'b00101` -> `carry = 0` (no borrow), `result = 5`.
  - `3 - 5`: `5'b00011 - 5'b00101` wraps in 5-bit unsigned arithmetic to `5'b11110` (`30`, i.e., `-2` mod 32) -> `carry = 1` (**borrow flag**, meaning `a < b`), `result = 4'b1110` (`14`, which is `-2` in 4-bit two's complement).

### Q: What is a MUX gate?
- **MUX = Multiplexer** — a digital train-track switch or TV HDMI input selector.
- Takes multiple data inputs (`D0`, `D1`, ...), uses selector pin(s) (`S`) to pick **one**, and passes only that wire to output `Y`.
- Built from plain basic gates: a 2-to-1 MUX is simply `Y = (D0 AND NOT S) OR (D1 AND S)`.

### Q: If hardware doesn't "skip lines", why doesn't line 39 (`SUB`) overwrite `carry` and `result` during `ADD`?
- Because in real silicon, lines 38, 39, 40, and 41 are **not** wired directly to `result`/`carry`—the synthesizer builds **all 4 circuits (`$add`, `$sub`, `$and`, `$xor`) side by side**, all permanently wired to `a` and `b` and all computing simultaneously!
- Each circuit outputs to its own private internal wire entering one door of a **4-to-1 MUX** (`$pmux`).
- `op[1:0]` controls the MUX selector: when `op = 2'b00` (`ADD`), the MUX opens door 0 (`$add`) and blocks doors 1–3 (`$sub`, `$and`, `$xor`). Line 39 is electrically active, but its output stops at a closed MUX door!
- Proof from real Yosys synthesis of our chip: [`visuals/my_first_chip_rtl_yosys.png`](visuals/my_first_chip_rtl_yosys.png).

### Q: What is a "physical lab bench" and how does [`test/tb_my_first_chip.v`](test/tb_my_first_chip.v) mimic it?
A real lab bench tests a chip by plugging it into a breadboard, wiring physical toggle switches to its inputs, lighting LEDs on its outputs, and probing voltages with an oscilloscope:

| Real Physical Lab Bench | Testbench (`test/tb_my_first_chip.v`) |
| :--- | :--- |
| Plug chip legs into breadboard & jumper wires | `my_first_chip dut ( .a(a), .b(b), .op(op), ... );` (`.pin(wire)` named port map) |
| Flip physical toggle switches to `3.3V`/`0V` | `a = 4'd3; b = 4'd5; op = 2'b00;` inside `initial` / `task` |
| Wait for electricity to settle through gates | `#10;` (wait 10 simulated nanoseconds; unit set by `` `timescale 1ns/1ps ``) |
| Check whether output LEDs match expected bits | `if (result !== exp_result)` (`!==` catches unknown `x` & floating `z` states!) + `$display` |
| Oscilloscope / logic analyzer voltage graph | `$dumpfile("build/sim.vcd"); $dumpvars(...);` |

*(Extra syntax note: backtick `` ` `` = compiler directive, `$` = simulator system task, `[23:0] op_name` = 3 ASCII chars × 8 bits = 24-bit packed label.)*

---

## 15. From Verilog to Physical Silicon: FPGA vs. ASIC & Yosys

![How Verilog Becomes a Physical Chip: FPGA vs. ASIC](visuals/verilog_fpga_vs_asic_diagram.jpg)

### Pipeline: How Verilog Becomes a Physical Chip
1. **Verilog RTL (`src/my_first_chip.v`):** Human-readable circuit description.
2. **Synthesis (`yosys`):** Converts `+`, `-`, `case` into an optimized gate-level netlist (`AND`, `OR`, `XOR`, `NOT`, `MUX`).
3. **Technology Mapping:** Maps abstract gates to target primitives — either **FPGA Lookup Tables (`LUT4`)** or **ASIC CMOS standard cells** (`NAND2`, `NOR2`, `INV`).
4. **Place & Route (`nextpnr` for FPGA / `OpenROAD` for ASIC):** Assigns physical `(x, y)` coordinates and routes microscopic wiring without short circuits.
5. **Physical Hardware:** Either an **FPGA bitstream (`.bin`)** uploaded over USB in seconds, or a **GDSII mask file** fabricated at a foundry.

### FPGA vs. ASIC — Deep Comparison

| Dimension | **FPGA** (Field-Programmable Gate Array) | **ASIC** (Application-Specific Integrated Circuit) |
| :--- | :--- | :--- |
| **What it is** | A pre-made chip filled with a grid of tiny programmable truth-tables (**LUTs**) and programmable **routing switches** (configured by SRAM/Flash). | A custom silicon chip where your exact transistors and copper wires are **permanently etched** into a silicon wafer via photolithography. |
| **Reprogrammable?** | **Yes — infinitely!** Upload a new Verilog design over USB in ~2 seconds. | **No — fixed forever.** A single bug requires a costly new mask respin. |
| **Upfront Cost (NRE)** | **\$30–\$200** for a dev board; zero mask cost. | **\$70–\$300** for a shared hobby tile (Tiny Tapeout 130nm/180nm), **\$10k–\$100k+** for older-node shuttles, **\$10M–\$100M+** for bleeding-edge 3nm/2nm masks. |
| **Unit Cost at Scale** | Expensive per chip (\$5–\$5,000+ each). | Dirt cheap at millions of units (pennies to tens of dollars per die). |
| **Speed, Power & Size** | ~3–5× slower, ~5–10× larger area & higher power (overhead of programmable switches). | **Peak speed, smallest area, lowest power** (every transistor does real work). |
| **Where Used** | Prototyping ASICs before tapeout, learning/universities, high-frequency trading, radar/telecom/defense, low-volume robotics & industrial gear. | Smartphone SoCs (Apple M/A-series), GPUs/TPUs (NVIDIA, Google), SSD controllers, car ECUs, Wi-Fi/Bluetooth chips. |

### What Is Yosys? History & Real-World Usage
- **What it is:** **Yosys** (*Yosys Open SYnthesis Suite*) is the leading **open-source RTL synthesis framework**—the compiler that turns Verilog into gate-level netlists, FPGA LUTs, ASIC standard-cell netlists, and formal-verification models.
- **History:**
  - **2012:** Created by **Claire Wolf** as a bachelor's thesis at **TU Wien** (Vienna University of Technology), when virtually no capable open-source Verilog synthesis tool existed.
  - **2013:** Published at Austrochip (`Yosys — A Free Verilog Synthesis Suite`), pairing its extensible C++ pass architecture with UC Berkeley's **ABC** logic optimizer.
  - **2015:** Claire Wolf & Mathias Lasser unveiled **Project IceStorm** at 32C3, reverse-engineering the Lattice iCE40 FPGA bitstream format and pairing it with Yosys to create the **first fully open-source FPGA toolchain** (demoing a RISC-V SoC on real silicon).
  - **2018–present:** **YosysHQ** formed to maintain Yosys, **`nextpnr`** (open place-and-route), and **SymbiYosys** (formal verification), while Yosys became the synthesis engine powering open-source ASIC flows (**OpenROAD**, **OpenLane / LibreLane**, **Tiny Tapeout**).
- **Is Yosys actually used today?**
  - **Yes — widely!** It is the standard synthesis engine for:
    - **Open-source FPGA flows** (Lattice iCE40/ECP5, Gowin, and academic/hobby boards).
    - **Real open-source ASIC tapeouts** via OpenROAD/OpenLane/LibreLane on SkyWater 130nm, GF180MCU, and IHP 130nm (thousands of fabricated chips via **Tiny Tapeout**, ETH Zürich's PULP research chips, university SoCs, and startups).
    - **Industry formal verification** via **SymbiYosys** (mathematically proving hardware properties without relying only on simulation) and **university VLSI courses** worldwide.
  - **Where commercial tools still dominate:** Bleeding-edge multi-billion-transistor commercial chips at 2nm/3nm/5nm (Apple, NVIDIA, AMD, Qualcomm) still rely primarily on proprietary multi-million-dollar suites like **Synopsys Design Compiler / Fusion Compiler** and **Cadence Genus** for signoff-grade timing, power, and physical optimization.

---

## 16. How to Run & Visually See Your Chip in Simulation

You can inspect [`src/my_first_chip.v`](src/my_first_chip.v) in **four visual ways** without owning any physical hardware yet:

1. **Functional Terminal Simulation (`make sim`):**
   - Runs `iverilog` + `vvp` on [`test/tb_my_first_chip.v`](test/tb_my_first_chip.v), printing `PASS`/`FAIL` for every test vector and saving the voltage timeline to `build/sim.vcd`.
2. **Waveform Viewer (Virtual Oscilloscope on `build/sim.vcd`):**
   - **Browser (zero install):** Drag `build/sim.vcd` into **[Surfer](https://app.surfer-project.org/)** to zoom into every wire (`a`, `b`, `op`, `result`, `carry`) changing at `0ns`, `10ns`, `20ns`, `30ns`, `40ns`.
   - **VS Code / Cursor:** Install the **VaporView** or **Surfer** extension and click `build/sim.vcd`.
   - **Desktop app:** `gtkwave build/sim.vcd` (`brew install gtkwave` on macOS / `sudo apt install gtkwave` on Linux).
3. **See Your Actual Synthesized Chip Schematic (`make schematic`):**
   - Generates two real diagrams directly from `yosys` + Graphviz:
     - `build/chip_rtl.png` (saved copy: [`visuals/my_first_chip_rtl_yosys.png`](visuals/my_first_chip_rtl_yosys.png)) — Block-level RTL view showing `$add`, `$sub`, `$and`, `$xor` running in parallel into the `$pmux` selectors!
     - `build/chip_gates.png` (saved copy: [`visuals/my_first_chip_gates_yosys.png`](visuals/my_first_chip_gates_yosys.png)) — Full 67-gate synthesized netlist (`30 AND`, `20 OR`, `9 XOR`, `7 NOT`, `1 MUX`).
   - **Interactive in-browser live gate simulator:** Paste [`src/my_first_chip.v`](src/my_first_chip.v) into **[DigitalJS Online](https://digitaljs.tilk.eu/)** (runs Yosys in your browser and lets you toggle input pins while watching electricity light up every real synthesized gate live!) or **[EDA Playground](https://www.edaplayground.com/)**.
4. **Local Interactive Chip Playground:**
   - Open [`visuals/chip_playground.html`](visuals/chip_playground.html) in your browser to flip virtual switches for `a`, `b`, and `op` and watch the 4-bit LEDs and carry LED respond live.

