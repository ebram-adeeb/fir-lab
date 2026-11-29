import numpy as np
from collections import deque
import cocotb 
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, ReadOnly, Timer
from cocotb.utils import get_sim_time
from fir_stimulus_gen import stimulus_gen

#reference model
def fir3_ref(x, x_1, x_2, ideal=True):
    prod = (x + x_1 + x_2) * 10923
    y_fixed = (prod + (1 << 14)) >> 15
    if ideal:
        y_ideal = (x + x_1 + x_2) / 3.0 
        return y_fixed, y_ideal
    return y_fixed

#collapse sequencer & drive into one async def block, works for simple designs 
async def fir3_drive(dut, segments):
    dut.rst_n.value = 0
    dut.en.value = 0
    dut.x.value = 0 
    await FallingEdge(dut.clk)
    for segment in segments:
        dut.rst_n.value = 1
        dut.en.value = 1
        for sample in segment["data"]:
            dut.x.value = sample & 0xFFF
            await FallingEdge(dut.clk)
        dut.rst_n.value = 0
        dut.en.value = 0
        await FallingEdge(dut.clk)
        
#collapse monitor & scoreboard
async def fir3_monitor(dut, stats):
    x_samples = deque([0]*3, maxlen=3)
    y_sample = 0
    current_segment = {"Frequency": 0, "data":[]}
    prev_t = 0
    while True:
        await RisingEdge(dut.clk)
        await ReadOnly()

        if not dut.rst_n.value.is_resolvable or not dut.en.value.is_resolvable:
            dut._log.error(
                f"Unresolved control signal: rst_n={dut.rst_n.value}, en={dut.en.value}"
            )
            continue

        if int(dut.rst_n.value) == 0:
            x_samples.extend([0, 0, 0])
            y_sample = 0
            if len(current_segment) > 0:
                stats["segments"].append(current_segment)
                current_segment = {"Frequency": 0, "data":[]}
            prev_t = get_sim_time(unit="ns")
            continue

        if int(dut.rst_n.value) == 1:
            if not dut.x.value.is_resolvable or not dut.y.value.is_resolvable:
                stats["errors"] += 1
                dut._log.error(
                    f"Unresolved data while enabled: x={dut.x.value}, y={dut.y.value}"
                )
                continue
            y_sample = int(dut.y.value.to_signed())
            if int(dut.en.value) == 1:
                x_samples.appendleft(int(dut.x.value.to_signed()))
                #self check functionality & data export
                [expected, ideal] = fir3_ref(x_samples[0], x_samples[1], x_samples[2])
                
                #time counter
                t = get_sim_time(unit="ns") - prev_t #subtract t from before the segment started
                #doesn't match the hardware reference
                if y_sample != expected:
                    stats["errors"] += 1
                    dut._log.error(
                        f"Output doesn't match the reference: Y = {y_sample}, Expected = {expected}"
                    )    
                #error is larger than what was calculated (0.531)
                if abs(y_sample - ideal) >= 0.6:
                    stats["errors"] += 1
                    dut._log.error(
                        f"Difference from the ideal model is too large: error = { abs(y_sample - ideal)}"
                    )
                current_segment["data"].append([x_samples[0], y_sample, t])
                stats["checked"] += 1
        
@cocotb.test()
async def fir3_test(dut):
    stimulus = stimulus_gen()
    stats = {"errors": 0, "checked": 0, "segments": []}
    for i in stats["segments"]:
        i["Frequency"] = [float(v["Frequency"]) for v in stimulus]
    cocotb.start_soon(Clock(dut.clk, 1, unit="ns").start())
    cocotb.start_soon(fir3_monitor(dut, stats))
    await cocotb.start_soon(fir3_drive(dut, stimulus))
    dut._log.info(f"Checked {stats['checked']} samples, {stats['errors']} errors")
    assert stats["checked"] > 0, "monitor never checked anything"
    assert stats["errors"] == 0, f"{stats['errors']} errors"