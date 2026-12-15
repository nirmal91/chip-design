// =============================================================================
// tb_my_first_chip.v — Testbench (Virtual Lab Bench for Your Chip)
// =============================================================================
// Before manufacturing a chip or flashing an FPGA, engineers test it in a
// simulator. This testbench "wires up" my_first_chip, flips the input pins,
// and checks that the output pins match what we expect.
// =============================================================================

`timescale 1ns/1ps

module tb_my_first_chip;

    // Signals wired to our chip's pins
    reg  [3:0] a;
    reg  [3:0] b;
    reg  [1:0] op;
    wire [3:0] result;
    wire       carry;

    integer errors = 0;

    // Instantiate our chip ("Device Under Test")
    my_first_chip dut (
        .a      (a),
        .b      (b),
        .op     (op),
        .result (result),
        .carry  (carry)
    );

    // Helper task to apply inputs, wait 10ns for signals to settle, and check
    task run_test(
        input [3:0] in_a,
        input [3:0] in_b,
        input [1:0] in_op,
        input [3:0] exp_result,
        input       exp_carry,
        input [23:0] op_name
    );
        begin
            a  = in_a;
            b  = in_b;
            op = in_op;
            #10; // Wait 10 nanoseconds in simulation time

            if (result !== exp_result || carry !== exp_carry) begin
                $display("FAIL | %s | a=%2d (%b) b=%2d (%b) => got result=%2d (%b) carry=%b, expected result=%2d carry=%b",
                         op_name, a, a, b, b, result, result, carry, exp_result, exp_carry);
                errors = errors + 1;
            end else begin
                $display("PASS | %s | a=%2d (%b) b=%2d (%b) => result=%2d (%b) carry=%b",
                         op_name, a, a, b, b, result, result, carry);
            end
        end
    endtask

    initial begin
        // Record signal waveforms so you can inspect timing if desired
        $dumpfile("build/sim.vcd");
        $dumpvars(0, tb_my_first_chip);

        $display("=== Simulating my_first_chip (4-bit Mini ALU) ===");
        run_test(4'd3,  4'd5,  2'b00, 4'd8,  1'b0, "ADD"); // 3 + 5 = 8
        run_test(4'd12, 4'd7,  2'b00, 4'd3,  1'b1, "ADD"); // 12 + 7 = 19 (carry=1, result=3)
        run_test(4'd9,  4'd4,  2'b01, 4'd5,  1'b0, "SUB"); // 9 - 4 = 5
        run_test(4'b1100, 4'b1010, 2'b10, 4'b1000, 1'b0, "AND"); // 12 & 10 = 8
        run_test(4'b1100, 4'b1010, 2'b11, 4'b0110, 1'b0, "XOR"); // 12 ^ 10 = 6

        $display("=================================================");
        if (errors == 0)
            $display("ALL TESTS PASSED! Your chip logic works.");
        else
            $display("FAILED with %0d error(s).", errors);

        $finish;
    end

endmodule
