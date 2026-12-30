import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer


#
async def reset(dut):
    dut.rst_n.value = 0
    dut.Execute.value = 0
    dut.Readback.value = 0
    dut.read_index.value = 0
    dut.instr.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

async def run_program(dut,program):
    dut.Execute.value = 1
    for _ in range(4):
        pc = int(dut.pc.value)
        dut.instr.value = program[pc]
        await FallingEdge(dut.clk)
    dut.Execute.value = 0

async def read_register(dut,index):
   dut.Readback.value = 1 
   dut.read_index.value = index
   await Timer(1, unit="ns")
   return int(dut.read_data.value)

@cocotb.test()
async def test_first_program(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())
    await reset(dut)
    program = [ 
      0b01_0_00_101, #ADDI r0,5
      0b01_0_01_011, #ADDI r1,3
      0b00_00_00_01, #ADD r0,r1
      0b11_10_10_00, #MOV r2,r0
    ]


    expected = [
            8,
            3,
            8,
            0,
    ]

    await run_program(dut, program)

    for i in range(4):
        actual = await read_register(dut, i)
        assert actual == expected[i], f"r{i} = {actual}, expected {expected[i]}"
@cocotb.test()
async def test_logic_ops(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())
    await reset(dut)
    program = [
      0b01_0_00_110, #ADDI r0,6
      0b01_0_01_011, #ADDI r1,3
      0b00_01_00_01, #SUB r0,r1
      0b00_11_01_00, #XOR r1,r0
    ]


    expected = [
            3,
            0,
            0,
            0,
    ]

    await run_program(dut, program)

    for i in range(4):
        actual = await read_register(dut, i)
        assert actual == expected[i], f"r{i} = {actual}, expected {expected[i]}"

