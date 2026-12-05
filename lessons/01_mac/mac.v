// Lesson 1: one multiply-accumulate (MAC) unit.
//
// This is the smallest useful piece of an AI chip. A matrix multiply is
// nothing but many dot products, and a dot product is nothing but
// "multiply two numbers, add the result to a running total" over and over.
// A TPU's systolic array is a grid of these cells.
//
// Every clock tick, if `en` is high:   acc <= acc + a * b
// If `rst` is high on a tick:          acc <= 0

`timescale 1ns/1ps

module mac (
    input  wire               clk,   // the clock: hardware does one step per rising edge
    input  wire               rst,   // synchronous reset: clears the total
    input  wire               en,    // enable: only accumulate when this is 1
    input  wire signed [7:0]  a,     // int8 input  (-128 .. 127)
    input  wire signed [7:0]  b,     // int8 weight (-128 .. 127)
    output reg  signed [31:0] acc    // int32 running total
);

    // `always @(posedge clk)` describes a register (flip-flops): it holds
    // its value and only changes at the rising edge of the clock.
    // `<=` is a non-blocking assignment: every register updates at the
    // same instant, using the values from just before the edge.
    always @(posedge clk) begin
        if (rst)
            acc <= 32'sd0;
        else if (en)
            acc <= acc + a * b;   // a*b is at most 16 bits; acc has room for ~131k worst-case products
    end

endmodule
