"""Predecode the exact six measured .kernel sections, never the host program.
Only the objdump forms below are implemented. Unsupported instructions fail closed.
"""
import csv, hashlib, re, subprocess as sp
from pathlib import Path

def translate(arch,pc,asm):
    arm=arch=='arm'
    op,*args=asm.split(None,1)
    args=re.split(r'\s*,\s*',args[0].strip()) if args else []
    def number(t): return int(t.lstrip('#'),0)
    def reg(t):
        if arm:
            assert re.fullmatch('[wx][0-9]+',t)
            return int(t[1:])
        return ['zero','ra','sp','gp','tp','t0','t1','t2','s0','s1','a0','a1','a2','a3','a4','a5','a6','a7','s2','s3','s4','s5','s6','s7','s8','s9','s10','s11','t3','t4','t5','t6'].index(t)
    def val(t):
        if t.startswith(('#','-')) or t[0].isdigit(): return str(number(t))
        name=f'r[{reg(t)}]'
        return f'U({name})' if arm and t.startswith('w') else name
    def put(expr):
        assert arm or reg(args[0])!=0
        if arm and args[0].startswith('w'): expr=f'U({expr})'
        return f'r[{reg(args[0])}]={expr};'
    if op=='ret': return 'finished=true;'
    if op=='nop':return ''
    if op=='cmp':return f'equal=({val(args[0])}=={val(args[1])});'
    if op in ('b.ne','bne'):
        cond='!equal' if arm else val(args[0])+'!='+val(args[1])
        return f'if({cond}) target=0x{args[-1]};'
    if op=='adrp':return put(str(int(args[1],16))+'ULL')
    if op=='auipc':return put(str(pc+(number(args[1])<<12))+'ULL')
    if op=='lui':return put(str(number(args[1])<<12)+'ULL')
    if op in ('li','mv','mov'):return put(val(args[1]))
    if op=='movk':
        assert args[2]=='lsl #16'
        return put(f'({val(args[0])}&~0xffff0000ULL)|({number(args[1])}ULL<<16)')
    if op=='ubfiz':
        return put(f'((Q({val(args[1])})&{(1<<number(args[3]))-1}ULL)<<{number(args[2])})')
    if op in ('ldrb','ldrsb','ldr','str','lw','lb','lbu','sw'):
        write=op in ('str','sw')
        width=1 if op in ('ldrb','ldrsb','lb','lbu') else 4
        post=''
        if arm:
            m=re.fullmatch(r'\[(x\d+)(?:, (x\d+|#\d+)(, lsl #2)?)?\](?:, #(\d+))?',', '.join(args[1:]))
            base,offset,shift,increment=m.groups()
            addr=val(base)
            if offset:addr+='+('+val(offset)+('<<2' if shift else '')+')'
            if increment:post=val(base)+'+='+increment+';'
        else:
            off,base=re.fullmatch(r'(-?\d+)\((\w+)\)',args[1]).groups()
            addr=val(base)+'+('+off+')'
        action=f'write(addr,U({val(args[0])}));' if write else put(f'read(addr,{width},{int(op in ("ldrsb","lb","lw"))})')
        return f'Q addr={addr}; if(!access_ready(addr,{int(write)}))return false;'+action+post
    if op=='sext.w':return put(f'sx({val(args[1])})')
    if op in ('madd','mulw'):
        expr=f'U({val(args[1])})*U({val(args[2])})'
        return 'if(age<3)return false; multiplies++;'+put((expr+'+'+val(args[3])) if arm else 'sx('+expr+')')
    symbol={'add':'+','sub':'-','addi':'+','addiw':'+','addw':'+','slli':'<<','slliw':'<<','lsl':'<<','srli':'>>','orr':'|','or':'|','and':'&'}[op]
    rhs=val(args[2])
    if len(args)>3:
        assert args[3] in ('uxtw','lsl #8','lsl #24')
        if args[3]!='uxtw':rhs='('+rhs+'<<'+str(number(args[3].split()[1]))+')'
    expr=val(args[1])+symbol+rhs
    if op in ('addw','addiw','slliw'): expr='sx('+expr+')'
    return put(expr)

def generate():
    w=Path('build/cycles')
    w.mkdir(exist_ok=True,parents=True)
    lines=[]
    manifest=[]
    for index,(a,mode) in enumerate((a,m) for a in ('arm','rv64') for m in ('scalar','batch','pack')):
        elf=Path('build/architecture')/a/(mode+'.elf')
        prefix='aarch64-linux-gnu-' if a=='arm' else 'build/rv-tools/usr/bin/riscv64-unknown-elf-'
        dump=sp.check_output([prefix+'objdump','-d','-j','.kernel',elf],text=True)
        prior=(Path('results/architecture')/a/(mode+'.asm')).read_text()
        assert dump[dump.index('Disassembly'):]==prior
        nm=sp.check_output([prefix+'nm',elf],text=True)
        assert int(re.search(r'(?m)^(\w+) b result$',nm)[1],16)==0x8000c000
        sp.run([prefix+'objcopy','-O','binary',elf,w/f'{index}.bin'],check=True)
        ops=re.findall(r'(?m)^\s*([a-f0-9]+):\s+([a-f0-9]{8})\s+([^\n]+)',dump)
        assert len(ops)*4==int(sp.check_output([prefix+'size','-A',elf],text=True).split('.kernel')[1].split()[0])
        for i,(address,word,asm) in enumerate(ops):
            pc=int(address,16)
            assert pc==0x80001000+i*4
            asm=re.split(r'\s+(?:<|//|# )',asm)[0].strip()
            lines.append('case %d:{%s break;} // %s'%(index*1024+i,translate(a,pc,asm),asm))
        manifest.append([a,mode,len(ops),hashlib.sha256(elf.read_bytes()).hexdigest()])
    (w/'instructions.inc').write_text('\n'.join(lines))
    with open('results/cycles/firmware.csv','w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['isa','mode','static_instructions','elf_sha256']);writer.writerows(manifest)
if __name__=='__main__':generate()
