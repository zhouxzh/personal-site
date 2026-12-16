"""Yosys SAT checks actual per-width voter equations after cutting storage banks."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
pool=Path('build/pair/proof')
pool.mkdir(parents=True,exist_ok=True)
src=Path('verification/pair/macpe.v').read_text()
# Register outputs see the same correct d; XOR arbitrary fault masks into A.
# Both voters cut at bank boundaries. The adder is kept, east is irrelevant.
src=src.replace('input clk,','input [15:0] px,ax,product_src, input clk,')
src=src.replace('output [15:0] south','output [15:0] south, output [15:0] observed_product')
src=src.replace("$signed({1'b0,west}) * weight","product_src")
src=src.replace('    wire [15:0] d =','    assign observed_product=product_q;\n    wire [15:0] d =')
src=src.replace('PA(clk,product,prod_a)','PA(clk,product ^ px,prod_a)').replace(' A(clk,d,a)',' A(clk,d ^ ax,a)')
src=src.replace('always @(posedge clk) east <= west;','')
assert 'product ^ px' in src and 'd ^ ax' in src and 'product = product_src;' in src
src+='''\nmodule bank #(parameter N=16)(input clk,input [N-1:0] d,output [N-1:0] q);
  assign q=d;
endmodule
module miter #(parameter H=0, P=0)(input [15:0] product_src, north, px, ax,output mismatch);
  wire [15:0] south, observed_product;
  macpe #(.H(H),.P(P)) pe(px,ax,product_src,1'b0,8'b0,8'b0,north,,south,observed_product);
  wire [15:0] expected_product=product_src ^ (px & (16'hffff >> P));
  wire [15:0] expected_sum=(expected_product+north) ^ (ax & (16'hffff >> H));
  assign mismatch=(south!=expected_sum) || (observed_product!=expected_product);
endmodule
'''
(pool/'proof.v').write_text(src)
def check(k):
    a,p=divmod(k,17)
    cmd=f'read_verilog -sv {pool}/proof.v; chparam -set H {a} -set P {p} miter; prep -top miter -flatten; sat -verify -prove mismatch 0'
    log=subprocess.check_output(['build/tmr-tools/usr/bin/yosys','-Q','-p',cmd],stderr=subprocess.STDOUT,text=True)
    (pool/f'{a}-{p}.log').write_text(log)
    assert 'SUCCESS!' in log
    return f'{a},{p},PASS\n'
with ThreadPoolExecutor(2) as workers:
    lines=list(workers.map(check,range(289)))
Path('results/pair/voters.csv').write_text('A,P,status\n'+''.join(lines))
print('SAT PASS',len(lines))
