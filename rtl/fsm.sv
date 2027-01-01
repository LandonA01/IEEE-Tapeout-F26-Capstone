module fsm (
    input  logic       clk, rst_n,
    input  logic       rx_valid,      // SPI finished a byte
    input  logic [1:0] pc,            // which line the CPU is on
    input  logic       take_branch,   // 1 = the CPU is jumping
    output logic       write_en,      // to instr_mem
    output logic       Execute,       // to the CPU
    output logic       Readback,      // to the CPU
    output logic [1:0] index          // which slot or register
);

    typedef enum logic [1:0] {LOAD, EXECUTE, DONE} state_t;
    state_t state;

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            state <= LOAD;
            index <= 2'd0;
        end else begin
            case (state)
                LOAD: begin
                    if (rx_valid) begin                       // a byte arrived
                        index <= index + 2'd1;                // next slot
                        if (index == 2'd3)
			       	state <= EXECUTE;  // that was the 4th
                    end
                end

                EXECUTE: begin
					if((pc == 2'd3) && (take_branch == 1'd0))
			state <= DONE;
		   else 
			state <= EXECUTE;
			   //if pc is 3 and we're NOT jumping, go to DONE
                end

                DONE: begin
                   if (rx_valid) begin                       // a byte arrived
                        index <= index + 2'd1;                // next slot
                        if (index == 2'd3) 
				state <= LOAD;  // that was the 4th
                    end
                 //  go back to LOAD after the 4th
                end

                default:
		       	state <= LOAD;
				index <= 2'd0;
            endcase
        end
    end

    assign write_en = (state == LOAD) && rx_valid;
    assign Execute = (state == EXECUTE);
    assign Readback = (state == DONE);

    //  Execute is 1 when the state is EXECUTE
    //  Readback is 1 when the state is DONE

endmodule
