// Faults affect only the southbound channel. Replay the eight PEs of
// the affected column with the correct row skew (column offset removed).
module column(input clk, input [31:0] fault, input [63:0] pixels, weights,
              input [15:0] north, output [15:0] result);
  wire [15:0] y[0:8];
  assign y[0]=north;
  for(genvar r=0;r<8;r=r+1) begin: rows
    macpe #(.H(8),.SITE(r)) pe(clk,pixels[r*8+:8],weights[r*8+:8],y[r],,y[r+1]);
  end
  assign result=y[8];
endmodule
