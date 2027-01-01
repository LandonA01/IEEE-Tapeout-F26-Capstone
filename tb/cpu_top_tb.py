import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer


async def start(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())
    dut.rst_n.value = 0
    dut.cs_n.value = 1
    dut.sclk.value = 0
    dut.mosi.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1
    await Timer(100, unit="ns")


async def send_byte(dut, byte):
    received = 0
    for i in range(8):
        dut.mosi.value = (byte >> (7 - i)) & 1
        await Timer(100, unit="ns")
        dut.sclk.value = 1
        received = (received << 1) | int(dut.miso.value)
        await Timer(100, unit="ns")
        dut.sclk.value = 0
    return received


async def transfer(dut, data):
    """One SPI transfer: cs_n low, send every byte, cs_n high."""
    dut.cs_n.value = 0
    await Timer(200, unit="ns")
    received = []
    for byte in data:
        received.append(await send_byte(dut, byte))
    await Timer(200, unit="ns")
    dut.cs_n.value = 1
    await Timer(1000, unit="ns")       # gives the program time to run
    return received


async def run(dut, program):
    await transfer(dut, program)                 # load 4 instructions
    return await transfer(dut, [0, 0, 0, 0])     # read back r0-r3


@cocotb.test()
async def test_first_program(dut):
    await start(dut)
    program = [
        0b01_0_00_101,   # ADDI r0, 5
        0b01_0_01_011,   # ADDI r1, 3
        0b00_00_00_01,   # ADD  r0, r1
        0b11_10_10_00,   # MOV  r2, r0
    ]
    result = await run(dut, program)
    assert result == [8, 3, 8, 0], f"got {result}"
