module spi_ctrl_fsm #(
  parameter int IMEM_ADDR_W = 8,
  parameter int RESULT_BYTES = 4
) (


  input logic clk;
  input logic rst_n;


  //from spi_slave.sv
  input logic [7:0] rx_byte,
  input logic rx_valid,
  input logic cs_n_sync, 
  output logic [7:0] tx_byte, 

  //dealing with instruction memory stuff 
  output logic imem_we, //the enable signal for writing
  output logic [IMEM_ADDR_W-1:0] imem_waddr,
  output logic [7:0] imem_wdata,

  //control and result readback
  output logic exec_start,
  input logic exec done, 
  input logic [RESULT_BYTES* 8 -1:0] result_data 
);
  
  
