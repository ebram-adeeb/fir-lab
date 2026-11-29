SIM ?= verilator
WAVES ?= 1
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(PWD)/fir3.v
COCOTB_TOPLEVEL = fir3
COCOTB_TEST_MODULES = fir3_cocotb

include $(shell cocotb-config --makefiles)/Makefile.sim