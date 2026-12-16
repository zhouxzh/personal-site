module macpe #(parameter H=0)(
    input clk, input [7:0] west, input signed [7:0] weight,
    input signed [15:0] north, output reg [7:0] east, output [15:0] south);
    wire signed [15:0] product = $signed({1'b0,west}) * weight;
    // Separate voted product bank. The accumulator still protects exactly H=8.
    wire [15:0] prod_a;
    wire [8:0] prod_b, prod_c;
    (* keep *) bank #(.N(16)) PA(clk,product,prod_a);
    (* keep *) bank #(.N(9)) PB(clk,product[15:7],prod_b);
    (* keep *) bank #(.N(9)) PC(clk,product[15:7],prod_c);
    wire [8:0] hi=prod_a[15:7];
    wire [15:0] product_q = {(hi & prod_b)|(hi & prod_c)|(prod_b & prod_c),prod_a[6:0]};
    wire [15:0] d = north + product_q;
    always @(posedge clk) east <= west;
    wire [15:0] a;
    (* keep *) bank #(.N(16)) A(clk,d,a);
    generate if(H>0) begin: protected_bits
        wire [H-1:0] b,c;
        (* keep *) bank #(.N(H)) B(clk,d[15 -: H],b);
        (* keep *) bank #(.N(H)) C(clk,d[15 -: H],c);
        wire [H-1:0] x=a[15 -: H];
        assign south[15 -: H]=(x & b)|(x & c)|(b & c);
        if(H<16) assign south[15-H:0]=a[15-H:0];
    end else begin: plain
        assign south=a;
    end endgenerate
endmodule
