module tb #(parameter H=8, parameter PIPE=1);
  localparam TILE=37+PIPE, IMAGE=8*TILE+1;
  reg [7:0] label_mem[0:359];
  integer fault=0,correct=0,top,score,best;
  reg [31:0] checksum=0;
  reg clk=0,load;
  reg [9:0] en;
  reg [31:0] w;
  reg [63:0] x;
  reg [15:0] north;
  wire [159:0] out;
  wire [7:0] probe;
  array_top #(.H(H)) dut(clk,load,en,w,x,north,out,probe);
  reg [7:0] weight[0:639],pixel[0:23039];
  reg [15:0] bias[0:9],refsum[0:28799];
  integer i,b,t,r,c,k,j,edges=0;
  initial begin
    $readmemh("build/pipeline/labels.hex",label_mem);
    if (!$value$plusargs("fault=%d",fault)) fault=0;
    $readmemh("build/pnr/weight.hex",weight);
    $readmemh("build/pnr/pixel.hex",pixel);
    $readmemh("build/pnr/bias.hex",bias);
    $readmemh("build/pnr/refsum.hex",refsum);
    for(i=0;i<360;i=i+1) begin
      // Capture the last column on the next tile's first load edge, or handshake.
      for(t=0;t<IMAGE;t=t+1) begin
        b=t/TILE; j=t%TILE;
        load=(j<20 && b<8);
        en=(j==0 && t>0) ? 512 : ((j>=28+PIPE) ? (1<<(j-28-PIPE)) : 0);
        w=0; north=0; x=0;
        if(load) begin
          for(k=0;k<4;k=k+1)
            w[8*k+:8]=weight[((4*j+k)/8)*64+8*b+((4*j+k)%8)];
          if(j>=10) north=b==0 ? bias[j-10] : out[(j-10)*16+:16];
        end
        if(b<8 && j>=19 && j<27) x[(j-19)*8+:8]=pixel[i*64+b*8+j-19];
        #1 clk=1; #1 clk=0; edges=edges+1;
        if(!fault && j==0 && t>0) for(c=0;c<10;c=c+1)
          if(out[16*c+:16]!==refsum[i*80+(b-1)*10+c])
            $fatal(1,"mismatch H=%d i=%d b=%d c=%d actual=%h expected=%h",H,i,b,c,out[16*c+:16],refsum[i*80+(b-1)*10+c]);
      end
      top=0; best=-32769;
      for(c=0;c<10;c=c+1) begin
        score=$signed(out[c*16+:16]);
        if(score>best) begin best=score; top=c; end
        checksum=(checksum*32'd16777619)^score;
      end
      if(top==label_mem[i]) correct=correct+1;
    end
    if(edges!=IMAGE*360 || (!fault && correct!=344)) $fatal(1,"counter mismatch");
    $display("RESULT %0d %0d %0d %0d",fault,edges,correct,checksum);
  end
endmodule
