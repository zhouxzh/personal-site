"""Run from OpenNPU-VP root. Build a private instrumented copy, never edit the original."""
from pathlib import Path
import subprocess as sp, csv, hashlib, statistics as st
here=Path(__file__).resolve().parent
out=Path('results/datapath')
work=Path('build/datapath')
for p in (work,out): p.mkdir(exist_ok=True,parents=True)
src=Path('models/npu/systolic_core.h').read_text()
def replace(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
# 64..95 force the multiplier output, 96..127 the adder output before fanout.
src=replace(src,'unsigned v=unsigned(partial+product)&65535;', '''
                auto force_bit = [&](int word){
                    unsigned mask=1u<<((fault.mode%32)/2);
                    return signed16((fault.mode&1)? unsigned(word)|mask:unsigned(word)&~mask);
                };
                if(hit && fault.mode>=64 && fault.mode<96) product=force_bit(product);
                unsigned v=unsigned(partial+product)&65535;
                if(hit && fault.mode>=96) v=unsigned(force_bit(v))&65535;
                if(fault.mode>=64) v=store_vote(v,protection,0,0,0);
''')
# Valid mode range for the extended interface. store_vote(..., replicas=0) must pass d unchanged.
src=replace(src,'mode<64) return site<80','mode<128) return site<80')
(work/'datapath.h').write_text(src)
with (work/'vectors.h').open('w') as f:sp.run(['python3','networks/digits/export.py'],stdout=f,check=True)
sp.run(['g++','-O3','-std=c++17','-Wall','-I'+str(work),'-Imodels/npu',str(here/'compare.cpp'),'-o',str(work/'compare')],check=True)
with (out/'sites.csv').open('w') as f:sp.run([str(work/'compare')],stdout=f,check=True)
rows=list(csv.DictReader((out/'sites.csv').open()))
ref={(int(r['bit']),r['type'],int(r['row']),int(r['col'])):r for r in csv.DictReader(open('results/pareto/sites.csv',encoding='utf-8-sig')) if r['protected_bits']=='0'}
assert len(ref)==2560 and len(rows)==5120
for r in rows:
    if r['node']=='adder':
        q=ref[int(r['bit']),r['type'],int(r['row']),int(r['col'])]
        for k in ['correct','changed','lost','fixed','images_with_score_error','checksum']:
            assert r[k]==q[k],(r,k)
with (out/'overview.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('node,bit,type,faults,score_detected,label_detected,mean_pct,worst_pct,lost,fixed'.split(','))
    for node in ['product','adder']:
        for b in ['all']+list(map(str,range(16))):
            for sa in ['all','SA0','SA1']:
                a=[r for r in rows if r['node']==node and b in ('all',r['bit']) and sa in ('all',r['type'])]
                assert len(a)==80*(16 if b=='all' else 1)*(2 if sa=='all' else 1)
                c=[int(r['correct']) for r in a]
                w.writerow([node,b,sa,len(a),sum(int(r['images_with_score_error'])>0 for r in a),sum(int(r['changed'])>0 for r in a),round(st.mean(c)/3.6,6),round(min(c)/3.6,6),sum(int(r['lost']) for r in a),sum(int(r['fixed']) for r in a)])
# Cut at the register outputs. Keep the exact majority equations and low-bit wiring.
rtl=Path('verification/tmr/pe.v').read_text()
part=rtl[rtl.index('    generate if(H>0)'):]
for bank in ['B','C']:
    part=replace(part,f'(* keep *) bank #(.N(H)) {bank}(clk,d[15 -: H],{bank.lower()});',f'assign {bank.lower()} = q{bank}[15 -: H];')
miter="""module cut #(parameter H=0)(input [15:0] d,err,input [1:0] sel, output ok);
wire [15:0] mask = 16'hffff << (16-H);
wire [15:0] a=d ^ ((sel==0 || sel==3)?err:16'b0);
wire [15:0] qB=d ^ ((sel==1 || sel==3)?err:16'b0);
wire [15:0] qC=d ^ ((sel==2 || sel==3)?err:16'b0);
wire [15:0] south;
wire [15:0] expected = sel==3 ? (d^err) : sel==0 ? (d^(err & ~mask)) : d;
assign ok=(south==expected);
"""
(work/'cut.v').write_text(miter+part)
with (out/'proof.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['H','property','rtl_sha256'])
    for h in range(17):
        cmd=f'read_verilog {work}/cut.v; chparam -set H {h} cut; prep -top cut; sat -verify -prove ok 1 -show-inputs'
        log=sp.check_output(['build/tmr-tools/usr/bin/yosys','-Q','-p',cmd],text=True)
        (out/f'proof-{h}.log').write_text(log)
        assert 'SUCCESS!' in log
        w.writerow([h,'PASS',hashlib.sha256(rtl.encode()).hexdigest()])
print('PASS: two shared paths, H=0 and 16, scalar oracle, prior baseline, 17 SAT properties')
sp.run(['g++','-O3','-std=c++17','-Wall','-I'+str(work),'-Imodels/npu',str(here/'diagnostic.cpp'),'-o',str(work/'diagnostic')],check=True)
with (out/'diagnostic.csv').open('w') as f:sp.run([str(work/'diagnostic')],stdout=f,check=True)
sp.run(['python3',str(here/'explain.py')],check=True)
