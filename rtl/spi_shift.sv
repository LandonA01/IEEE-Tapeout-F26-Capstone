module spi_shift (
    input logic clk,
    input logic rst_n,

    input logic sclk_rise,
    input logic sclk_fall,

    input logic cs_n_sync,
    input logic cs_n_rise,
    input logic cs_n_fall,

    input logic mosi_sync,
    output logic [7:0] rx_byte,
    output logic rx_valid,

    output logic miso,
    input logic [7:0] tx_byte
);

    logic [2:0] counter;
    logic [7:0] tx_reg;

    assign miso = tx_reg[7];

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rx_byte <= 8'0;
            rx_valid <= 1'b0;
            tx_reg <= 8'0;
            counter <= 3'0; //for bit counting
        end else begin
            //default behaviorr for rx_valid
            rx_valid <= 1'b0;

            if (sclk_rise && !cs_n_sync) begin //sample mosi on the rise 
                rx_byte <= {rx_byte[6:0], mosi_sync};
                if (counter == 3'd7) begin 
                    rx_valid <= 1'b1;
                end 
                counter <= counter + 3'd1;
            end

            if ((sclk_fall && !cs_n_sync) || cs_n_fall) begin
                if (counter == 3'd0) begin
                    tx_reg <=  tx_byte;
                end else begin
                    tx_reg <= {tx_reg[6:0], 1'b0};
                end
            end

            if (cs_n_rise) begin 
                counter <= 3'd0;
            end
        end
    end

endmodule
