module cpu_top (
    input  logic clk, rst_n,
    input  logic sclk, cs_n, mosi,     // from the microcontroller
    output logic miso,                 // to the microcontroller
    output logic miso_enable           // 1 while the chip is selected
);

    // Wires between the blocks
    logic [7:0] rx_byte, read_data, instr;
    logic       rx_valid, take_branch;
    logic       write_en, Execute, Readback;
    logic [1:0] pc, index;

    spi_slave spi_1 (
        .clk(clk),
        .rst_n(rst_n),
        .sclk(sclk),
        .cs_n(cs_n),
        .mosi(mosi),
        .tx_byte(read_data),       // the CPU's answer goes out
        .miso(miso),
        .miso_enable(miso_enable),
        .rx_byte(rx_byte),
        .rx_valid(rx_valid)
    );

    fsm fsm_1 (
        .clk(clk),
        .rst_n(rst_n),
        .rx_valid(rx_valid),
        .pc(pc),
        .take_branch(take_branch),
        .write_en(write_en),
        .Execute(Execute),
        .Readback(Readback),
        .index(index)
    );
    
    instr_mem instr_mem_1 (
        .clk(clk),
        .write_en(write_en),
        .write_addr(index),      // which slot to fill
        .write_data(rx_byte),      // the byte from SPI
        .pc(pc),
        .instr(instr)
    );

    datapath datapath_1 (
        .clk(clk),
        .rst_n(rst_n),
        .Readback(Readback),
        .Execute(Execute),
        .instr(instr),           // from the instruction memory
        .read_index(index),      // which register to send
        .pc(pc),
        .read_data(read_data),
        .take_branch(take_branch)
    );
    

endmodule
