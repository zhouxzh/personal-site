// Timing harness: original PE arithmetic, explicit independent ECP5 storage.
module bank #(parameter N=16)(input clk, input [N-1:0] d, output [N-1:0] q);
  for(genvar k=0;k<N;k=k+1) begin: bits
    (* keep *) TRELLIS_FF ff(.CLK(clk),.DI(d[k]),.Q(q[k]),.LSR(1'b0));
  end
endmodule
module array_top #(parameter H=0)(
  input clk,load, input [9:0] capture_en, input [31:0] word_in, input [63:0] pixels,
  input [15:0] partial_in, output reg [159:0] partial_out,
  output [7:0] east_probe);
  reg [639:0] weights;
  reg [63:0] left;
  reg [159:0] top;
  always @(posedge clk) begin
    if(load) weights <= {word_in,weights[639:32]};
    left <= pixels;
    if(load) top <= {partial_in,top[159:16]};
  end
  wire [7:0] x [0:7][0:10];
  wire [15:0] y [0:8][0:9];
  for(genvar r=0;r<8;r=r+1) begin: row
    assign x[r][0]=left[8*r+:8];
    assign east_probe[r]=^x[r][10];
    for(genvar c=0;c<10;c=c+1) begin: col
      macpe #(.H(H)) pe(clk,x[r][c],weights[8*(8*c+r)+:8],y[r][c],x[r][c+1],y[r+1][c]);
    end
  end
  for(genvar c=0;c<10;c=c+1) begin: capture
    assign y[0][c]=top[16*c+:16];
    always @(posedge clk) if(capture_en[c]) partial_out[16*c+:16] <= y[8][c];
  end
endmodule
