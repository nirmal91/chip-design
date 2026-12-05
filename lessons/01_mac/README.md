# Lesson 1 — One multiply-accumulate (MAC) unit

## Why start here

A neural network spends almost all its compute on matrix multiplies. A matrix multiply is many dot products. A dot product is one operation repeated:

```
total = total + a × b
```

A circuit that does this once per clock tick is a **MAC** (multiply-accumulate). A TPU's matrix unit is a grid of MACs, 256×256 of them in TPU v1. Build one, prove it right, see what it costs in gates. Lesson 2 wires 16 of them into a 4×4 grid.

## Four ideas you need first

1. **Verilog describes hardware; it does not run.** `mac.v` reads like code, but every line becomes wires and gates that all exist at once. A `for` loop builds copies of a circuit. It doesn't repeat a step.
2. **The clock.** A square wave ticking, here 100 million times a second. On each rising edge, every **register** (a group of flip-flops, the chip's memory cells) grabs its new value at the same instant. Between edges, the logic settles.
3. **Fixed bit widths.** Hardware numbers have a fixed width. int8 holds −128…127. The product of two int8s needs 16 bits. Summing many products needs more, so `acc` is 32 bits. Pick it too small and the total silently wraps around. Exercise 2 shows this.
4. **A golden model.** You can't eyeball hardware. You write the same maths in Python, run both, and demand an exact match. This is **verification**, and on real chips it takes more effort than the design.

## The files

| File | What it is |
|---|---|
| `mac.v` | The hardware: 8 lines of real logic. |
| `test_mac.py` | The tests: cocotb drives the simulated chip from Python and checks it against Python's answer. |
| `Makefile` | `make` runs the tests in the Icarus simulator; `make synth` turns the Verilog into gates with Yosys. |

## Run it

```bash
make          # 5 tests, all should PASS
make synth    # gate count
```

On a Mac: `brew install icarus-verilog yosys` and `pip install cocotb`.

## What the results mean

**Tests:** 5 of 5 pass. The last test feeds 1000 random int8 pairs; the hardware total (94050) equals Python's exactly.

**Synthesis** (Yosys, generic gates, no real chip process yet):

| Cell type | Count | What it is |
|---|---|---|
| `$_SDFFE_PP0P_` | 32 | flip-flops: the 32-bit `acc` register, with reset and enable built in |
| AND/OR/XOR/… | ~1059 | logic: an 8×8 multiplier plus a 32-bit adder |

So one MAC ≈ 1,100 gates. TPU v1's 65,536 MACs would be ~70 million gates for the matrix unit alone. Area, and so power, grows with the square of the array's side. That's the first PPA intuition this lesson buys you.

## See the waveform

The test run writes `sim_build/mac.fst`, a recording of every signal at every tick. Open it in [Surfer](https://surfer-project.org) (works in the browser) or GTKWave and look at `clk`, `a`, `b`, `en`, `acc`. Watching `acc` step up on each rising edge is how hardware engineers debug.

## Exercises (do them in order, by hand)

1. **Read `mac.v` line by line.** For each line, say aloud what hardware it makes.
2. **Break the bit width.** Change `acc` from `[31:0]` to `[15:0]` (in the port list and the reset value `32'sd0` → `16'sd0`). Run `make`. Which test fails and why? Work out by hand how many worst-case products (−128 × −128) fit in 16 bits. Undo it.
3. **Break `signed`.** Delete `signed` from input `a`. Run `make`. Which tests fail? Why does 3 × 4 still pass?
4. **Add a test** that checks `rst` in the middle of a run clears `acc` back to 0.
5. **Watch the waveform** and find the exact tick where `acc` first becomes 12 in `test_one_product`.

When all five make sense, you're ready for Lesson 2.
