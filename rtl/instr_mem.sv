module instr_mem #(
	parameter DATA_WIDTH = 8,
	parameter INSTR_CNT = 4
)(
    input  logic       clk,
    input  logic       write_en,     // 1 = save write_data this cycle
    input  logic [$clog2(INSTR_CNT)-1:0] write_addr,   // which slot to fill
    input  logic [DATA_WIDTH-1:0] write_data,   // the instruction byte from SPI
    input  logic[$clog2(INSTR_CNT)-1:0] pc,         // which slot the CPU wants
    output logic [DATA_WIDTH-1:0] instr         // the instruction in that slot
);

logic [DATA_WIDTH-1:0] mem [INSTR_CNT-1:0];

always_ff @(posedge clk) begin
	if (write_en)
		mem[write_addr] <= write_data;
end

assign instr = mem[pc];

endmodule


