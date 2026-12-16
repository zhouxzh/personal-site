"""Run from the existing OpenNPU-VP root with both QBox builds installed."""
from pathlib import Path
import csv, re, subprocess as sp
out=Path('results/architecture')
out.mkdir(parents=True,exist_ok=True)
work=Path('build/architecture')
work.mkdir(parents=True,exist_ok=True)
driver=r"""
static inline __attribute__((always_inline)) void upload(void){
    for(unsigned c=0;c<10;c++){
        npu[16+c]=bias[0][c];
        for(unsigned k=0;k<64;k++) npu[128+64*c+k]=weights[c][k];
    }
}
"""
body=r"""
void kernel(void){
#if MODE==1
    upload();
#endif
    for(unsigned i=0;i<360;i++){
#if MODE==2
        upload();
#endif
        for(unsigned k=0;k<64;k++) npu[64+k]=pixels[i][k];
        npu[0]=1;
        if(npu[0]!=2) return;
        for(unsigned c=0;c<10;c++) result[i][c]=(int)npu[32+c];
    }
}
"""
src=Path('firmware/cpu-compare.c').read_text()
pos=src.index('__attribute__')
device=src[:pos]+driver+src[pos:src.index('void kernel')]+body+src[src.index('__attribute__',pos+1):]
device=device.replace('    kernel();','''    npu[1]=0; npu[2]=0; npu[3]=0;
#if MODE==3
    upload();
#endif
    kernel();''').replace('CPU_ONLY','DEVICE')
plugin=Path('verification/bit-sweep/count.c').read_text()
plugin=plugin.replace('static void count',r'''static unsigned long reads,writes,loads,stores;
static void mem(unsigned cpu, qemu_plugin_meminfo_t info, uint64_t addr, void *data){
    if(addr>=0x10000000 && addr<0x10001000){
        if(qemu_plugin_mem_is_store(info)) writes++; else reads++;
    }else{
        if(qemu_plugin_mem_is_store(info)) stores++; else loads++;
    }
}
static void count''').replace('        fprintf(stderr,"KERNEL',r'''        fprintf(stderr,"TRAFFIC %lu %lu %lu %lu\n",reads,writes,loads,stores);
        fprintf(stderr,"KERNEL''').replace('        if(pc>=0x80001000', '''        if(pc>=0x80001000 && pc<0x80002000)
            qemu_plugin_register_vcpu_mem_cb(ins,mem,QEMU_PLUGIN_CB_NO_REGS,QEMU_PLUGIN_MEM_RW,NULL);
        if(pc>=0x80001000''')
(work/'traffic.c').write_text(plugin)
shell=Path('scripts/count-cpu.sh').read_text()
shell=shell[shell.index('export PATH='):]
shell=shell.replace('build/bit-sweep','build/architecture').replace('results/bit-sweep','results/architecture').replace('verification/bit-sweep/count.c','build/architecture/traffic.c').replace('"$work/vp/faults-vp"','"$PWD/build/pareto/$arch/vp/faults-vp"')
shell=shell.replace('firmware/cpu-compare.c','build/architecture/bench.c').replace('grep -F \'CPU_ONLY correct','grep -F \'correct')
shell=shell.replace("log=results/architecture/", '"$cc" -dumpfullversion\nlog=results/architecture/')
import shutil
shutil.copy('platforms/arm/faults/main.cc',work/'main.cc')
cm=Path('platforms/arm/faults/CMakeLists.txt').read_text()
(work/'CMakeLists.txt').write_text(cm.replace('../../../models/npu','../../models/npu'))
device_header=Path('models/npu/systolic.h').read_text()
key='        if(p.is_write() &&'
assert device_header.count(key)==1
(work/'systolic.h').write_text(device_header.replace(key,"""        if(p.is_write() && i>=768 && i<944){
            uint32_t word;
            std::memcpy(&word,p.get_data_ptr(),4);
            for(unsigned j=0;j<4;j++) regs[64+(i-768)*4+j]=(word>>(j*8))&255u;
            p.set_response_status(tlm::TLM_OK_RESPONSE);
            return;
        }
"""+key))
raw=[list(map(int,s.split())) for s in Path('networks/digits/digits.txt').read_text().splitlines()]
def packed(name,data):
    def words(row):
        return ','.join(hex(sum((row[k+j]&255)<<(8*j) for j in range(4))) for k in range(0,64,4))
    return 'static const unsigned '+name+'[][16]={'+','.join('{'+words(row[1:65])+'}' for row in data)+'};'
(work/'packed.h').write_text(packed('px',raw[11:])+packed('wt',raw[:10]))
def variant(pre):
    def transfer(src,dst):
        values=' | '.join(f'((unsigned)({src}[k*4+{j}] & 255)<<{8*j})' for j in range(4))
        return f'for(unsigned k=0;k<16;k++) npu[{dst}+k]='+((src.replace('weights','wt').replace('pixels','px')+'[k]') if pre else values)+';'
    return ('#include "packed.h"\n' if pre else '')+device.replace(
        'for(unsigned k=0;k<64;k++) npu[128+64*c+k]=weights[c][k];',transfer('weights[c]','784+16*c')).replace(
        'for(unsigned k=0;k<64;k++) npu[64+k]=pixels[i][k];',transfer('pixels[i]','768'))
shell=shell.replace('build/pareto/$arch/vp/faults-vp','build/architecture/$arch/vp/faults-vp')
(work/'bench.sh').write_text('set -euo pipefail\n'+shell)
rows=[]
for arch in ['arm','rv64']:
    d=out/arch
    d.mkdir(exist_ok=True)
    vp=work/arch/'vp'
    sp.run(['cmake','-S',str(work),'-B',str(vp),'-DCMAKE_BUILD_TYPE=Release','-DCMAKE_PREFIX_PATH='+str(Path('build',arch,'install').resolve())],check=True)
    sp.run(['cmake','--build',str(vp),'-j2'],check=True)
    for mode,name in enumerate(['scalar','batch','reload','resident','pack','prepacked']):
        (work/'bench.c').write_text(src if not mode else '#define MODE '+str(1 if mode>=4 else mode)+'\n'+(variant(mode==5) if mode>=4 else device))
        sp.run(['bash',str(work/'bench.sh'),arch],check=True)
        shutil.copyfile(work/arch/'cpu/build/faults.elf', work/arch/f'{name}.elf')
        asm=(d/'kernel.asm').read_text()
        (d/f'{name}.asm').write_text(asm[asm.index('Disassembly'):])
        log=(d/'cpu.log').read_text()
        (d/f'{name}.log').write_text(log)
        ins=int(re.search(r'KERNEL instructions=(\d+) entries=1',log)[1])
        traffic=list(map(int,re.search(r'TRAFFIC (\d+) (\d+) (\d+) (\d+)',log).groups()))
        writes=360*17+170 if mode>=4 else 360*65+[0,650,360*650,0][mode]
        assert traffic[:2]==([360*11,writes] if mode else [0,0])
        assert 'correct=344 errors=0' in log
        rows.append([arch,name,ins,*traffic,344,0])
with (out/'measurements.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow('cpu mode insns mmio_read mmio_write loads stores correct score_errors'.split());w.writerows(rows)
print((out/'measurements.csv').read_text())
