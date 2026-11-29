//3-point moving average filter
//implements 1/3 averaging via Q1.15 multiplication (10923) 
//then 15-bit shift right operation  
module fir3 (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               en,
    input  wire signed [11:0] x,
    output reg  signed [11:0] y
);  
    //localparam N     = 3; //no. of sampling points in moving average filter
    localparam CONST = 16'sd10923;
    //delay
    reg [11:0] x_1, x_2;
    always @(posedge clk) begin
        if(!rst_n) begin
            x_1 <= 12'b0; x_2 <= 12'b0;
        end else if (en) begin
            x_1 <= x; x_2 <= x_1; 
        end
    end

    //combinational signals & operations
    wire signed [11:0] y_int;
    wire signed [13:0] sum;
    wire signed [27:0] mult, mult_round;

    //sum, extend sign bit before summing
    assign sum          = {{2{x_2[11]}},x_2} + {{2{x_1[11]}},x_1} + {{2{x[11]}},x};
    //multiply by a constant, synthesis further optimizes this expression
    assign mult         = sum * CONST;
    //add the most significant fractional bit for rounding towards the nearst integer
    assign mult_round   = mult + 28'sd16384;
    //divide by 32768, logically the same as a shift right by 15 bits
    assign y_int        = mult_round[26:15];

    //Output register
    reg signed [11:0] y_reg;
    always @(posedge clk) begin
        if(!rst_n) begin
            y_reg <= 12'b0;
        end else if (en) begin
            y_reg <= y_int;
        end
    end
    assign y = y_reg;
endmodule