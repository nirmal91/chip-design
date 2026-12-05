# `make`        -> run the cocotb tests in the Icarus simulator
# `make synth`  -> turn the Verilog into gates with Yosys and count them
SIM                 ?= icarus
TOPLEVEL_LANG       ?= verilog
VERILOG_SOURCES     := $(PWD)/mac.v
COCOTB_TOPLEVEL     := mac
COCOTB_TEST_MODULES := test_mac
WAVES               ?= 1

include $(shell cocotb-config --makefiles)/Makefile.sim

synth:
	yosys -q -p "read_verilog mac.v; synth -top mac; tee -o synth.log stat"; cat synth.log
