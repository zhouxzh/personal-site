// Output-stationary PE. Products and local sums have independent TMR widths.
// Test ports exist only in Verilator builds that define FI.
module osbank #(parameter N=16)(input clk, ce, input [N-1:0] d, output [N-1:0] q);
  for(genvar k=0;k<N;k=k+1) begin: bits
    (* keep *) TRELLIS_FF #(.CEMUX("CE")) ff(.CLK(clk),.CE(ce),.LSR(1'b0),.DI(d[k]),.Q(q[k]));
  end
endmodule
module osword #(parameter N=0)(input clk, ce,input [15:0] d,output [15:0] q
`ifdef FI
    ,input [15:0] mask,input stuck
`endif
);
  wire [15:0] raw;
  (* keep *) osbank #(.N(16)) A(clk,ce,d,raw);
`ifdef FI
  wire [15:0] a=stuck ? raw|mask : raw&~mask;
`else
  wire [15:0] a=raw;
`endif
  if(N>0) begin: copies
    wire [N-1:0] b,c;
    (* keep *) osbank #(.N(N)) B(clk,ce,d[15 -: N],b);
    (* keep *) osbank #(.N(N)) C(clk,ce,d[15 -: N],c);
    wire [N-1:0] x=a[15 -: N];
    assign q[15 -: N]=(x&b)|(x&c)|(b&c);
    if(N<16) assign q[15-N:0]=a[15-N:0];
  end else assign q=a;
endmodule

module ospe #(parameter H=8,P=9)(
 input clk,advance,accumulate,first,
 input [7:0] west, input signed [7:0] north, input [15:0] bias,
 output reg [7:0] east,south,output [15:0] score
`ifdef FI
 ,input [15:0] amask,pmask,input stuck
`endif
);
  always @(posedge clk) if(advance) begin east<=west; south<=north; end
  wire signed [15:0] product=$signed({1'b0,west})*north;
  wire [15:0] saved;
  osword #(.N(P)) prod(clk,advance,product,saved
`ifdef FI
    ,pmask,stuck
`endif
  );
  wire [15:0] d=(first?bias:score)+saved;
  osword #(.N(H)) acc(clk,accumulate,d,score
`ifdef FI
    ,amask,stuck
`endif
  );
endmodule

// Same peak input ports as WS: four weight bytes, eight pixel bytes and
// one bias per clock. The driver skews both streams. An issue every third
// clock consumes two full words plus the low half of a third word.
module os_top #(parameter H=8,P=9)(
 input clk,load_bias,issue,valid,first,input [31:0] word_in,
 input [63:0] pixels,input [15:0] bias_in,input [2:0] read_row,
 output reg [159:0] scores, output [7:0] east_probe
`ifdef FI
 ,input [31:0] fault
`endif
);
  reg [159:0] bias;
  reg [63:0] history,left;
  reg [79:0] top;
  reg [16:0] active,head;
  reg advance,retire;
  always @(posedge clk) begin
    advance<=issue; retire<=advance;
    history<={word_in,history[63:32]};
    if(load_bias) begin
      bias<={bias_in,bias[159:16]};
      active<=0;head<=0;
    end
    if(issue) begin
      left<=pixels;
      top<={word_in[15:0],history};
      active<={active[15:0],valid};
      head<={head[15:0],first};
    end
  end
  wire [7:0] x[0:7][0:10], w[0:8][0:9];
  wire [159:0] result[0:7];
  for(genvar j=0;j<10;j=j+1) assign w[0][j]=top[8*j+:8];
  for(genvar r=0;r<8;r=r+1) begin: row
    assign x[r][0]=left[8*r+:8];
    assign east_probe[r]=^x[r][10];
    for(genvar c=0;c<10;c=c+1) begin: col
`ifdef FI
      wire [31:0] loc=(fault-1)%2560;
      wire [15:0] mask=(fault!=0 && loc/32==r*10+c)?(16'h1<<loc[4:1]):0;
`endif
      ospe #(.H(H),.P(P)) pe(clk,advance,retire && active[r+c],head[r+c],
        x[r][c],w[r][c],bias[16*c+:16],x[r][c+1],w[r+1][c],result[r][16*c+:16]
`ifdef FI
        ,fault<=2560?mask:16'b0,fault>2560?mask:16'b0,loc[0]
`endif
      );
    end
  end
  always @(posedge clk) scores<=result[read_row];
endmodule
