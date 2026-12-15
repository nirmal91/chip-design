// =============================================================================
// my_first_chip.v — A 4-bit Mini ALU (Arithmetic Logic Unit)
// =============================================================================
// Unlike Python or JavaScript, Verilog doesn't run line-by-line on a CPU.
// Instead, this code describes PHYSICAL WIRES and LOGIC GATES that exist
// simultaneously in silicon (or inside an FPGA).
//
// Inputs (10 pins):
//   a[3:0]   : 4-bit number (0 to 15)  — think of 4 physical switches
//   b[3:0]   : 4-bit number (0 to 15)  — 4 more switches
//   op[1:0]  : 2-bit operation select  — 2 switches to pick the mode:
//                2'b00 -> ADD  (a + b)
//                2'b01 -> SUB  (a - b)
//                2'b10 -> AND  (a & b)
//                2'b11 -> XOR  (a ^ b)
//
// Outputs (5 pins):
//   result[3:0] : 4-bit answer         — think of 4 LEDs
//   carry       : 1-bit overflow/carry — 1 extra LED (lights up if a+b > 15)
// =============================================================================

module my_first_chip (
    input  wire [3:0] a,
    input  wire [3:0] b,
    input  wire [1:0] op,
    output reg  [3:0] result,
    output reg        carry
);

    // "always @(*)" means: whenever ANY input wire changes, immediately
    // recompute the outputs (pure combinational logic — no clock needed).
    always @(*) begin
        // Default values prevent accidental memory/latches in hardware
        result = 4'b0000;
        carry  = 1'b0;

        case (op)
            2'b00: {carry, result} = {1'b0, a} + {1'b0, b}; // ADD
            2'b01: {carry, result} = {1'b0, a} - {1'b0, b}; // SUB (carry=borrow)
            2'b10: result          = a & b;                  // Bitwise AND
            2'b11: result          = a ^ b;                  // Bitwise XOR
        endcase
    end

endmodule
