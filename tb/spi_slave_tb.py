import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer


async def start(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())   # chip clock: 50 MHz
    dut.rst_n.value = 0
    dut.cs_n.value = 1       # 1 = nobody is talking to the chip
    dut.sclk.value = 0
    dut.mosi.value = 0
    dut.tx_byte.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1
    await Timer(100, unit="ns")


async def send_bits(dut, byte, count=8):
    """Play the master: send bits on mosi, and collect bits from miso."""
    received = 0
    for i in range(count):
        dut.mosi.value = (byte >> (7 - i)) & 1     # put out one bit, biggest first
        await Timer(100, unit="ns")
        dut.sclk.value = 1                         # tick: both sides read a bit
        received = (received << 1) | int(dut.miso.value)
        await Timer(100, unit="ns")
        dut.sclk.value = 0
    return received


async def select(dut):
    dut.cs_n.value = 0
    await Timer(200, unit="ns")


async def deselect(dut):
    await Timer(200, unit="ns")
    dut.cs_n.value = 1
    await Timer(200, unit="ns")


async def count_rx_valid(dut, rings):
    """Every time rx_valid is 1, write down the byte."""
    while True:
        await FallingEdge(dut.clk)
        if int(dut.rx_valid.value) == 1:
            rings.append(int(dut.rx_byte.value))


@cocotb.test()
async def test_receive(dut):
    await start(dut)
    rings = []
    cocotb.start_soon(count_rx_valid(dut, rings))

    await select(dut)
    for byte in [0x45, 0x4B, 0x01, 0xE8]:
        await send_bits(dut, byte)
    await deselect(dut)

    assert rings == [0x45, 0x4B, 0x01, 0xE8], f"got {rings}"


@cocotb.test()
async def test_send(dut):
    await start(dut)
    for byte in [0xA5, 0x08, 0x00, 0xFF]:
        dut.tx_byte.value = byte
        await select(dut)
        received = await send_bits(dut, 0x00)
        await deselect(dut)
        assert received == byte, f"got {received}, expected {byte}"


@cocotb.test()
async def test_both_ways(dut):
    await start(dut)
    rings = []
    cocotb.start_soon(count_rx_valid(dut, rings))

    dut.tx_byte.value = 0xA5                 # the chip sends this...
    await select(dut)
    received = await send_bits(dut, 0x4B)    # ...while the master sends this
    await deselect(dut)

    assert received == 0xA5, f"master got {received}"
    assert rings == [0x4B], f"chip got {rings}"


@cocotb.test()
async def test_cut_off(dut):
    await start(dut)
    rings = []
    cocotb.start_soon(count_rx_valid(dut, rings))

    await select(dut)
    await send_bits(dut, 0xFF, count=3)      # only 3 bits, then hang up
    await deselect(dut)

    await select(dut)
    await send_bits(dut, 0x4B)               # a full byte should still work
    await deselect(dut)

    assert rings == [0x4B], f"got {rings}"
