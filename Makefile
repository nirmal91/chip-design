BUILD_DIR := build
SRC       := src/my_first_chip.v
TB        := test/tb_my_first_chip.v
SIM_BIN   := $(BUILD_DIR)/sim.vvp

.PHONY: sim schematic clean

sim:
	@mkdir -p $(BUILD_DIR)
	iverilog -g2012 -o $(SIM_BIN) $(SRC) $(TB)
	vvp $(SIM_BIN)

schematic:
	@mkdir -p $(BUILD_DIR)
	yosys -q -p "read_verilog $(SRC); proc; opt; show -format png -prefix $(BUILD_DIR)/chip_rtl -colors 2 -stretch my_first_chip"
	yosys -q -p "read_verilog $(SRC); synth -top my_first_chip; abc -g AND,OR,XOR,MUX; stat; show -format png -prefix $(BUILD_DIR)/chip_gates my_first_chip"
	@echo "Generated $(BUILD_DIR)/chip_rtl.png and $(BUILD_DIR)/chip_gates.png"

clean:
	rm -rf $(BUILD_DIR)
