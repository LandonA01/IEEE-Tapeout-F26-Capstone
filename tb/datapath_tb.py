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



async def check_program(dut, program, expected):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())
    await reset(dut)
    await run_program(dut, program)
    for i in range(4):
        actual = await read_register(dut, i)
        assert actual == expected[i], f"r{i} = {actual}, expected {expected[i]}"


@cocotb.test()
async def test_first_program(dut):
    program = [
        0b01_0_00_101,   # ADDI r0, 5    r0 = 5
        0b01_0_01_011,   # ADDI r1, 3    r1 = 3
        0b00_00_00_01,   # ADD  r0, r1   r0 = 5 + 3 = 8
        0b11_10_10_00,   # MOV  r2, r0   r2 = 8
    ]
    await check_program(dut, program, [8, 3, 8, 0])


@cocotb.test()
async def test_logic_ops(dut):
    program = [
        0b01_0_00_110,   # ADDI r0, 6    r0 = 6
        0b01_0_01_011,   # ADDI r1, 3    r1 = 3
        0b00_01_00_01,   # SUB  r0, r1   r0 = 6 - 3 = 3
        0b00_11_01_00,   # XOR  r1, r0   r1 = 3 ^ 3 = 0
    ]
    await check_program(dut, program, [3, 0, 0, 0])


@cocotb.test()
async def test_flags(dut):
    program = [
        0b11_00_00_01,   # CMP  r0, r1   0 - 0 = 0, so Zero = 1
        0b10_01_11_00,   # BZ   3        Zero is 1, so jump to line 3
        0b01_0_01_111,   # ADDI r1, 7    skipped
        0b01_0_10_101,   # ADDI r2, 5    r2 = 5
    ]
    await check_program(dut, program, [0, 0, 5, 0])


@cocotb.test()
async def test_or_subi(dut):
    program = [
        0b01_0_00_101,   # ADDI r0, 5    r0 = 5
        0b01_0_01_010,   # ADDI r1, 2    r1 = 2
        0b00_10_00_01,   # OR   r0, r1   r0 = 0101 | 0010 = 7
        0b01_1_00_011,   # SUBI r0, 3    r0 = 7 - 3 = 4
    ]
    await check_program(dut, program, [4, 2, 0, 0])


@cocotb.test()
async def test_shl_adc(dut):
    program = [
        0b01_1_00_001,   # SUBI r0, 1    r0 = 0 - 1 = 255 (wraps around)
        0b11_11_00_00,   # SHL  r0       r0 = 254, the bit shifted out sets Carry = 1
        0b11_01_01_10,   # ADC  r1, r2   r1 = 0 + 0 + Carry = 1, Carry becomes 0
        0b11_01_10_01,   # ADC  r2, r1   r2 = 0 + 1 + 0 = 1
    ]
    await check_program(dut, program, [254, 1, 1, 0])


@cocotb.test()
async def test_jmp(dut):
    program = [
        0b10_00_10_00,   # JMP  2        always jumps to line 2
        0b01_0_01_111,   # ADDI r1, 7    skipped
        0b01_0_10_101,   # ADDI r2, 5    r2 = 5
        0b01_0_11_001,   # ADDI r3, 1    r3 = 1
    ]
    await check_program(dut, program, [0, 0, 5, 1])


@cocotb.test()
async def test_bnz_not_taken(dut):
    program = [
        0b11_00_00_01,   # CMP  r0, r1   0 - 0 = 0, so Zero = 1
        0b10_10_11_00,   # BNZ  3        Zero is 1, so no jump
        0b01_0_01_111,   # ADDI r1, 7    runs: r1 = 7
        0b01_0_10_101,   # ADDI r2, 5    r2 = 5
    ]
    await check_program(dut, program, [0, 7, 5, 0])


@cocotb.test()
async def test_bnz_taken(dut):
    program = [
        0b01_0_00_001,   # ADDI r0, 1    r0 = 1, so Zero = 0
        0b10_10_11_00,   # BNZ  3        Zero is 0, so jump to line 3
        0b01_0_01_111,   # ADDI r1, 7    skipped
        0b01_0_10_101,   # ADDI r2, 5    r2 = 5, then line 0 runs again: r0 = 2
    ]
    await check_program(dut, program, [2, 0, 5, 0])


@cocotb.test()
async def test_bc_taken(dut):
    program = [
        0b01_0_00_011,   # ADDI r0, 3    r0 = 3
        0b01_1_00_001,   # SUBI r0, 1    r0 = 2, no borrow, so Carry = 1
        0b10_11_00_00,   # BC   0        Carry is 1, so jump back: r0 = 2 + 3 = 5
        0b01_0_01_111,   # ADDI r1, 7    never reached
    ]
    await check_program(dut, program, [5, 0, 0, 0])
