"""Generate simulation-only fault taps. Never pass them to synthesis."""
from pathlib import Path
import re
out=Path('build/pipeline')
s=Path("build/cycles/vectors.h").read_text().split(' labels[')[1].split('=')[1].split(';')[0]
labels=re.findall(r'\d+',s)
assert len(labels)==360
(out/'labels.hex').write_text('\n'.join(labels)+'\n')
arr=Path('verification/pnr/array.sv').read_text()
assert arr.count('.H(H)')==1
(out/'inject.sv').write_text(arr.replace('.H(H)', '.H(H), .SITE(10*r+c)'))
for v,file in [('pipe','macpe.v'),('safe','safe.v')]:
    folder=out/v
    folder.mkdir(parents=True,exist_ok=True)
    pe=Path('verification/pipeline',file).read_text()
    pe=pe.replace('parameter H=0','parameter H=0, parameter SITE=0')
    assert pe.count('north + product_q')==1 and pe.count('A(clk,d,a)')==1
    pe=pe.replace('    wire signed [15:0] product', '''    // 1..2560 = A; 2561..5120 = product copy A. Force Q before consumption.
    wire [31:0] id = tb.fault;
    wire [31:0] loc = (id-1)%2560;
    wire [15:0] mask = 16'h1 << loc[4:1];
    function automatic [15:0] stuck(input [15:0] v);
        stuck = loc[0] ? (v|mask) : (v&~mask);
    endfunction
    wire hit = (loc/32 == SITE);
    wire signed [15:0] product''')
    if v=='pipe':
        pe=pe.replace('north + product_q','north + ((hit && id>2560) ? stuck(product_q) : product_q)')
    else:
        assert 'PA(clk,product,prod_a)' in pe
        pe=pe.replace('wire [15:0] prod_a;', '''wire [15:0] rawprod;
    wire [15:0] prod_a = (hit && id>2560) ? stuck(rawprod) : rawprod;''').replace('PA(clk,product,prod_a)','PA(clk,product,rawprod)')
    pe=pe.replace('wire [15:0] a;', '''wire [15:0] raw;
    wire [15:0] a = (hit && id!=0 && id<=2560) ? stuck(raw) : raw;''').replace('A(clk,d,a)','A(clk,d,raw)')
    (folder/'inject_pe.sv').write_text(pe)
    (folder/'col_pe.sv').write_text(pe.replace('tb.fault','column.fault').replace('loc/32','loc/320'))
