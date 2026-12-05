"""Lesson 1 tests: check the MAC against Python, bit for bit.

cocotb runs the Verilog in a simulator (Icarus) and lets Python poke the
inputs and read the outputs. Python is the "golden model": we compute the
right answer in software and demand the hardware matches it exactly.
"""
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge


async def setup(dut):
    """Start a 100 MHz clock (10 ns period) and reset the MAC."""
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value = 1
    dut.en.value = 0
    dut.a.value = 0
    dut.b.value = 0
    await FallingEdge(dut.clk)   # one rising edge passes while rst=1 -> acc cleared
    await FallingEdge(dut.clk)
    dut.rst.value = 0


async def step(dut, a, b, en=1):
    """Drive inputs, let one rising edge happen, return to a safe point.

    We change inputs on the FALLING edge so they are stable when the
    RISING edge samples them. Reading after the next falling edge shows
    the value the register took at the rising edge.
    """
    dut.a.value = a
    dut.b.value = b
    dut.en.value = en
    await FallingEdge(dut.clk)


def acc(dut):
    return dut.acc.value.to_signed()


@cocotb.test()
async def test_reset_clears(dut):
    await setup(dut)
    assert acc(dut) == 0


@cocotb.test()
async def test_one_product(dut):
    await setup(dut)
    await step(dut, 3, 4)
    assert acc(dut) == 12


@cocotb.test()
async def test_negative_numbers(dut):
    await setup(dut)
    await step(dut, -5, 7)
    assert acc(dut) == -35
    await step(dut, -128, -128)          # the most extreme int8 product
    assert acc(dut) == -35 + 16384


@cocotb.test()
async def test_enable_holds_value(dut):
    await setup(dut)
    await step(dut, 10, 10)
    await step(dut, 99, 99, en=0)        # en=0: inputs ignored
    assert acc(dut) == 100


@cocotb.test()
async def test_dot_product_matches_python(dut):
    """1000 random int8 pairs: hardware total must equal Python's sum."""
    await setup(dut)
    random.seed(1)
    xs = [random.randint(-128, 127) for _ in range(1000)]
    ws = [random.randint(-128, 127) for _ in range(1000)]
    for x, w in zip(xs, ws):
        await step(dut, x, w)
    expected = sum(x * w for x, w in zip(xs, ws))
    dut._log.info("dot product: hardware=%d python=%d", acc(dut), expected)
    assert acc(dut) == expected
