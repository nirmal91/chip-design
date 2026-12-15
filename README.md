# Chip Design — Learning Notes & First Verilog Chip

A beginner-friendly workspace for learning how digital chips work from the transistor level up to Verilog simulation, CAD synthesis, and running on a physical FPGA.

---

## Project Structure

- `src/my_first_chip.v` — A 4-bit Mini ALU (Arithmetic Logic Unit) with `ADD`, `SUB`, `AND`, and `XOR`.
- `test/tb_my_first_chip.v` — Self-checking Verilog testbench that simulates the chip and records waveforms (`build/sim.vcd`).
- `Makefile` — Runs simulation (`make sim`) and generates Yosys RTL/gate schematics (`make schematic`).
- `STUDY_GUIDE.md` — Complete Q&A learning notes (atoms -> transistors -> gates -> Verilog syntax -> FPGA vs. ASIC -> Yosys -> visual simulation).
- `visuals/` — Standalone interactive HTML animations plus rendered diagrams (`verilog_fpga_vs_asic_diagram.jpg`, `my_first_chip_rtl_yosys.png`, `my_first_chip_gates_yosys.png`).

### Quick Start (Simulate & Visualize the Chip)

```bash
make sim        # Compile & simulate with Icarus Verilog -> writes build/sim.vcd
make schematic  # Synthesize with Yosys -> generates build/chip_rtl.png & build/chip_gates.png
```

You can also inspect gate counts directly in `yosys`:

```bash
yosys -p "read_verilog src/my_first_chip.v; synth -top my_first_chip; abc -g AND,OR,XOR,MUX; stat"
```

---

## Core Concepts: Transistors, Logic Gates & Chips

### The Hardware Hierarchy

1. **Transistor (1 microscopic switch):**
   An electronically controlled ON/OFF switch (like a faucet controlled by voltage instead of your hand). It has no "logic" on its own — it just opens or closes a path for electricity.
2. **Logic Gate (2–12 transistors):**
   A small circuit of transistors wired together to obey a boolean rule on binary voltages (`0` = Ground / 0V, `1` = Power / 3.3V):
   - **`NOT`** (1 input): flips `0 -> 1` and `1 -> 0`.
   - **`AND`** (2 inputs): outputs `1` only if **both** inputs are `1`.
   - **`OR`** (2 inputs): outputs `1` if **either** input is `1`.
   - **`XOR`** (2 inputs): outputs `1` if the inputs are **different** (`0,1` or `1,0`).
   - **`NAND` / `NOR`** (2 inputs): inverted `AND` / inverted `OR` (the fundamental building blocks of modern silicon).
3. **Functional Block (tens to thousands of gates):**
   Combining gates creates math and memory — for example, adding two single bits (`A + B`) takes just **1 `XOR` gate** (for the `Sum` bit) and **1 `AND` gate** (for the `Carry` bit). Our 20-line 4-bit Mini ALU in `src/my_first_chip.v` has **15 external pins** (10 inputs, 5 outputs) and synthesizes to **67 logic gates** (~300–400 transistors), or **21 LUT4 + 8 Carry cells** on a Lattice iCE40 FPGA.
4. **Full Chip / CPU / GPU (millions of gates = billions of transistors):**
   The exact same building blocks scaled up using **Chip CAD / EDA** software (like Yosys, OpenLane, Cadence, or Synopsys).

---

## Deep Dive: Why Does CMOS Need 2, 4, 6, or 8–12 Transistors Per Gate?

If an `AND` gate is just "two switches in a row," why does a real chip use **6 transistors** for `AND`, **4** for `NAND`, **2** for `NOT`, and **8–12** for `XOR`?

Two physical realities of real silicon explain all of it:

### 1. The "Floating Wire" Problem -> Complementary Pull-Up & Pull-Down (CMOS)

If you only put two switches between Power (`1`) and an output wire, opening either switch disconnects the output from **everything** — leaving the wire "floating" in mid-air with trapped static charge. Downstream gates won't know whether a floating wire is `0` or `1`.

- **Naive 1970s fix (1 switch + 1 resistor):** Pull the wire gently toward `0` with a resistor. Problem: whenever the switch is ON, power leaks straight through the resistor to ground, wasting energy and generating huge heat.
- **Modern CMOS fix (Complementary MOS):** Every gate has **two opposing teams of transistors**:
  - **Pull-UP network (PMOS transistors):** Connected to Power (`1`). PMOS switches turn **ON** when their input is `0`.
  - **Pull-DOWN network (NMOS transistors):** Connected to Ground (`0`). NMOS switches turn **ON** when their input is `1`.

Because one team turns OFF whenever the other turns ON:
- The output is **always** solidly driven to `1` or `0` (never floating).
- Almost **zero current** leaks from Power to Ground when idle (which is why your phone doesn't melt).

That immediately doubles the switch count per input:
- **`NOT` (1 input):** 1 PMOS (pull up) + 1 NMOS (pull down) = **2 transistors**.
- **`NAND` / `NOR` (2 inputs):** 2 PMOS + 2 NMOS = **4 transistors**.

### 2. Why `NAND` Is 4 Transistors, While `AND` Is 6 (Silicon Naturally Inverts!)

Because **NMOS** (connected to Ground = `0`) turns ON when inputs are `1`, putting 2 NMOS switches in series naturally pulls the output to **`0`** when both A **and** B are `1`. Meanwhile, 2 PMOS switches in parallel pull the output to **`1`** whenever A is `0` **or** B is `0`.

That behavior is **NOT-AND (`NAND`)**, and it takes only **1 stage = 4 transistors**!

To build a non-inverted **`AND`**, real chips literally build:
- `NAND` (4 transistors) + `NOT` inverter (2 transistors) = **6 transistors**!

The exact same thing happens for `OR`:
- `NOR` (4 transistors) + `NOT` inverter (2 transistors) = **6 transistors**!

*(This is why real chip designers and CAD tools prefer `NAND` and `NOR` gates everywhere — in silicon they are smaller, cheaper, and faster than `AND` and `OR`.)*

### 3. Why `XOR` Takes 8–12 Transistors

`XOR` asks *"are A and B different?"* — logically `(A AND NOT B) OR (NOT A AND B)`.

Unlike `NAND`/`NOR`, you need **both** the original signals (`A`, `B`) **and** their inverted copies (`NOT A`, `NOT B`):
- Two `NOT` inverters to create `NOT A` and `NOT B` = **4 transistors**
- Plus the switching network combining them = **4–8 more transistors** (8–10 total with compact transmission-gate designs, or **12 transistors** in standard full static CMOS).

### Summary Table

| Gate | Inputs | Transistors (CMOS) | Why |
| :--- | :---: | :---: | :--- |
| **`NOT`** | 1 | **2** | 1 PMOS (pull-up) + 1 NMOS (pull-down) |
| **`NAND`** | 2 | **4** | 2 PMOS in parallel (up) + 2 NMOS in series (down) |
| **`NOR`** | 2 | **4** | 2 PMOS in series (up) + 2 NMOS in parallel (down) |
| **`AND`** | 2 | **6** | `NAND` (4) + `NOT` (2) because CMOS naturally inverts |
| **`OR`** | 2 | **6** | `NOR` (4) + `NOT` (2) because CMOS naturally inverts |
| **`XOR`** | 2 | **8–12** | Needs inverted copies (`NOT A`, `NOT B`) + switching network |