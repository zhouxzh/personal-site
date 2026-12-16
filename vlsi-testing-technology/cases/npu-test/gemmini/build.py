"""Patch copies of Chipyard-generated Verilog and build a separate TestDriver."""
from pathlib import Path
import os,re,subprocess,shlex
root=Path(__file__).resolve().parent
lab=root.parent
sim=Path(os.environ['C'])/'sims/verilator'
d=sim/'generated-src/chipyard.harness.TestHarness.GemminiRocketConfig'
v=d/'gen-collateral'
out=root/'rtl'
out.mkdir(exist_ok=True)
files=(d/'sim_files.common.f').read_text()
def mod(name, edits):
    global files
    f=v/(name+'.sv')
    t=f.read_text()
    for a,b in edits:
        assert t.count(a)==1,(name,a,t.count(a))
        t=t.replace(a,b)
    (out/f.name).write_text(t)
    assert files.count(str(f)+'\n')==1
    files=files.replace(str(f)+'\n',str(out/f.name)+'\n')
def tap(mode,raw,signal):
    return f"""
  integer fault;
  initial if (!$value$plusargs("fi=%d",fault)) fault=0;
  wire [31:0] mask = (FI && fault >= {mode} && fault < {mode+64}) ?
       (32'b1 << ((fault-{mode}) >> 1)) : 32'b0;
  wire [31:0] {signal} = fault[0] ? ({raw} & ~mask) : ({raw} | mask);
"""
mod('Mesh',[('Tile mesh_3_3 (',"Tile #(.FI(1)) mesh_3_3 (")])
mod('Tile',[('module Tile(', 'module Tile #(parameter bit FI=0) ('),('PE_256 tile_0_0 (','PE_256 #(.FI(FI)) tile_0_0 (')])
mod('PE_256',[('module PE_256(', 'module PE_256 #(parameter bit FI=0) ('),
    ('reg  [31:0] c1;', 'reg [31:0] raw_c1;'+tap(1,'raw_c1','c1')+"""
  integer fi_valid=0, fi_diff=0;
  always @(posedge clock) if(FI && io_in_valid) begin
    fi_valid <= fi_valid + 1;
    if(c1 != raw_c1) fi_diff <= fi_diff + 1;
  end
  final if(FI) $display("PESTAT %0d %0d %0d",fault,fi_valid,fi_diff);
"""),
    ('c1 <= _GEN_2;', 'raw_c1 <= _GEN_2;'),('c1 <= io_in_control_propagate','raw_c1 <= io_in_control_propagate'),('c1 = _RANDOM','raw_c1 = _RANDOM')])
mod('Scratchpad',[('AccumulatorMem acc_mems_0 (','AccumulatorMem #(.FI(1)) acc_mems_0 (')])
lanes=', '.join('io_read_resp_bits_data_%d_0'%j for j in range(16))
monitor="""
  integer fi_reads=0, fi_activated=0, fi_rmw=0;
  reg fi_en;
  always @(posedge clock) begin
    fi_en <= !reset && (_q_io_enq_valid_T | _mem_io_ren_T_1 & io_write_bits_acc);
    if (fi_en) begin
      fi_reads <= fi_reads+1;
      if (raw_mem != _mem_io_rdata_3_0) fi_activated <= fi_activated+1;
    end
    if (!reset && _mem_io_ren_T_1 && io_write_bits_acc) fi_rmw <= fi_rmw+1;
    if(!reset && io_read_resp_ready && io_read_resp_valid && io_read_resp_bits_fromDMA)
      $display("ACC %0d """+' '.join(['%08x']*16)+'",FI, '+lanes+""");
  end
  final $display("MEMSTAT %0d %0d %0d %0d", FI,fi_reads,fi_activated,fi_rmw);
"""
mod('AccumulatorMem',[('module AccumulatorMem(', 'module AccumulatorMem #(parameter bit FI=0) ('),
    ('wire [31:0] _mem_io_rdata_3_0;', 'wire [31:0] raw_mem;'+tap(65,'raw_mem','_mem_io_rdata_3_0')),
    ('.io_rdata_3_0  (_mem_io_rdata_3_0)', '.io_rdata_3_0  (raw_mem)'),
    ('endmodule',monitor+'\nendmodule')])
(root/'files.f').write_text(files)
args=shlex.split((root/'verilator.args').read_text().replace('@LAB@',str(lab)))
for arg,file in [('-f','files.f'),('-o','fi-sim'),('-Mdir','obj')]:
    args[args.index(arg)+1]=str(root/file)
assert args[0]=='verilator' and '--assert' in args
subprocess.run(args,cwd=sim,check=True)
subprocess.run(['make','-j8','VM_PARALLEL_BUILDS=1','-C',str(root/'obj'),'-f','VTestDriver.mk'],check=True)
