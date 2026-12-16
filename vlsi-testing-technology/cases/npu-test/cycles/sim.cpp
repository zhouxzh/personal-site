#include <systemc>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include "vectors.h"
using namespace sc_core;
using U=uint32_t;
using Q=uint64_t;
static Q sx(U x){return Q(int64_t(int32_t(x)));}
static int signed16(int x){return int(U(x)&65535)-((U(x)&32768)?65536:0);}

// One outstanding request. CPU writes scratch only while idle. Tags cross at
// clock boundaries; data written on the last MAC edge precedes observation of done.
struct Array : sc_module {
    sc_in<bool> clk{"clk"};
    sc_in<U> start{"start"};
    sc_out<U> done{"done"};
    U regs[1024]{},tag=0;
    int w[8][10]{}, east[8][10]{}, south[8][10]{}, sums[10]{};
    unsigned lanes, tile=0, phase=0, age=0, macs=0, completed=0;
    bool busy=false;
    U high=0, hold=0, fault=0; // 1 + (((row*10+col)*16+bit)*2+SA)
    int vote(int value,int r,int c) const {
        U mask=(65535u<<(16-high))&65535u;
        U a=U(value)&65535u, b=a&mask, d=a&mask;
        if(fault && (fault-1)/32==U(r*10+c)){
            U bit=1u<<(((fault-1)/2)%16);
            a=((fault-1)&1)?(a|bit):(a&~bit);
        }
        return signed16((a&~mask)|(a&b)|(a&d)|(b&d));
    }
    std::ofstream trace;
    Array(sc_module_name name,unsigned width,const std::string& path):sc_module(name),lanes(width){
        assert(lanes && 80%lanes==0);
        if(!path.empty()){
            trace.open(path);
            trace<<"edge,image,tile,phase,active_pe,total_mac,partial9\n";
        }
        SC_METHOD(step);sensitive<<clk.pos();dont_initialize();
    }
    void step(){
        if(!busy){
            if(start.read()==tag)return;
            tag=start.read();
            assert(tag==completed+1);
            busy=true; tile=phase=age=macs=0;
            for(int c=0;c<10;c++)sums[c]=signed16(regs[16+c]);
        }
        ++age;
        const unsigned load=80/lanes;
        unsigned active=0;
        bool waiting=hold && phase>=load && (phase-load)%2;
        if(waiting){
            // Keep outputs stable for an extra edge after every active diagonal.
        }else if(phase<load){
            // Banked local weight store: "lanes" independent 8-bit reads per edge.
            for(unsigned j=0;j<lanes;j++){
                unsigned k=phase*lanes+j, r=k%8,c=k/8;
                int v=regs[128+64*c+8*tile+r]&255;
                w[r][c]=v-(v>=128?256:0);
            }
        }else{
            int t=int((phase-load)/(1+hold));
            // Only r+c=t fires. Both predecessors were written on the previous edge.
            for(int r=0;r<8;r++){
                int c=t-r;
                if(c<0||c>=10)continue;
                int x=c?east[r][c-1]:int(regs[64+8*tile+r]&255);
                int partial=r?south[r-1][c]:sums[c];
                east[r][c]=x;
                south[r][c]=vote(partial+x*w[r][c],r,c);
                ++active;++macs;
            }
            if(t==16){
                for(int c=0;c<10;c++){
                    sums[c]=south[7][c];
                    int ref=bias[0][c];
                    for(unsigned k=0;k<8*(tile+1);k++)ref+=pixels[tag-1][k]*weights[c][k];
                    if(!fault)assert(sums[c]==signed16(ref));
                }
            }
        }
        if(trace.is_open()&&tag==68)trace<<age<<','<<tag-1<<','<<tile<<','<<(phase<load?"load":waiting?"hold":"mac")<<','<<active<<','<<macs<<','<<sums[9]<<'\n';
        if(++phase==load+17*(1+hold)){
            phase=0;
            if(++tile==8){
                for(int c=0;c<10;c++)regs[32+c]=U(sums[c]);
                assert(age==8*(load+17*(1+hold))&&macs==640);
                regs[0]=2;
                busy=false;
                ++completed;
                done.write(tag);
            }
        }
    }
};

// In-order, IF / ID / EX. EX holds the entire pipe on multicycle operations.
// Instructions are predecoded from the six verified ELF kernels.
struct Core : sc_module {
    sc_in<bool> clk{"clk"};
    sc_out<U> start{"start"};
    sc_in<U> done{"done"};
    Array& dev;
    U id,io,ram;
    static constexpr Q entry=0x80001000,base=0x10000000,output=0x8000c000;
    Q pc=entry,decode=0,execute=0,target=0,r[32]{},cycles=0,insns=0,branches=0;
    Q reads=0,writes=0,loads=0,stores=0,multiplies=0;
    bool equal=false,finished=false;
    unsigned age=0,correct=0;
    Q launch=0;
    std::array<unsigned char,65536> memory{};
    std::vector<Q> completions;
    Core(sc_module_name name,Array& acc,U image,U bus,U data):sc_module(name),dev(acc),id(image),io(bus),ram(data){
        std::ifstream file("build/cycles/"+std::to_string(id)+".bin",std::ios::binary);
        assert(file);
        file.read(reinterpret_cast<char*>(memory.data()),memory.size());
        assert(file.gcount()>0x2000 && file.gcount()<=0xc000);
        SC_METHOD(step);sensitive<<clk.pos();dont_initialize();
    }
    bool access_ready(Q a,bool store){
        if(a>=0x80000000 && a<0x80010000)return age>=ram;
        assert(a>=base&&a<base+4096&&a%4==0);
        if(age<io)return false;
        if(a==base&&store){
            if(age==io){
                assert(done.read()==start.read());
                start.write(start.read()+1);launch=cycles;return false;
            }
            if(done.read()!=start.read())return false;
            assert(cycles-launch==dev.age+1);
        }
        return true;
    }
    Q read(Q a,int bytes,bool sign){
        U v=0;
        if(a>=0x80000000){
            assert(a+bytes<=output);
            ++loads;
            for(int i=0;i<bytes;i++)v|=U(memory[a-0x80000000+i])<<(8*i);
        }else{
            ++reads;
            U i=(a-base)/4;
            assert(bytes==4&&(i==0||(i>=32&&i<42)));
            v=dev.regs[i];
        }
        if(!sign)return v;
        return bytes==1?Q(int64_t(int8_t(v))):sx(v);
    }
    void write(Q a,U v){
        if(a>=0x80000000){
            assert(a==output+4*stores && stores<3600);
            unsigned i=stores/10,c=stores%10;
            assert(v==U(scores[i][c]));
            for(unsigned j=0;j<4;j++)memory[a-0x80000000+j]=v>>(8*j);
            ++stores;
            if(c==9){
                completions.push_back(cycles);
                int best=-32769,top=-1;
                for(int k=0;k<10;k++){
                    U raw=0;
                    for(int j=0;j<4;j++)raw|=U(memory[0xc000+40*i+4*k+j])<<(8*j);
                    if(int32_t(raw)>best){best=int32_t(raw);top=k;}
                }
                correct+=top==labels[0][i];
            }
        }else{
            ++writes;
            U i=(a-base)/4;
            if(!i){assert(v==1&&dev.regs[0]==2);return;}
            if(i>=768&&i<944){
                for(unsigned j=0;j<4;j++)dev.regs[64+(i-768)*4+j]=(v>>(8*j))&255;
            }else{
                assert((i>=16&&i<26)||(i>=64&&i<768));
                dev.regs[i]=v;
            }
        }
    }
    bool issue(){
        assert(execute>=entry&&execute<entry+4096);
        switch(id*1024+(execute-entry)/4){
#include "instructions.inc"
            default:assert(false);
        }
        return true;
    }
    void step(){
        ++cycles;
        assert(cycles<50000000);
        target=0;
        if(execute){
            ++age;
            if(!issue())return;
            ++insns;age=0;
            if(finished){sc_stop();return;}
        }
        if(target){
            ++branches;pc=target;execute=decode=0;
        }else{
            execute=decode;decode=pc;pc+=4;
        }
    }
};

// Isolated device service with vectors prepared before the request.
// Launch on the same controller edge as observing the preceding done tag.
struct Source : sc_module {
    sc_in<bool> clk{"clk"};
    sc_out<U> start{"start"};
    sc_in<U> done{"done"};
    Array& dev;
    unsigned sent=0,correct=0,checksum=0;
    Q ticks=0;
    std::vector<Q> completions;
    Source(sc_module_name name,Array& a):sc_module(name),dev(a){
        for(int c=0;c<10;c++){
            dev.regs[16+c]=bias[0][c];
            for(int k=0;k<64;k++)dev.regs[128+64*c+k]=weights[c][k];
        }
        SC_METHOD(step);sensitive<<clk.pos();dont_initialize();
    }
    void step(){
        ++ticks;
        assert(ticks<=1000000);
        if(done.read()!=sent)return;
        if(sent){
            int top=0;
            for(int c=0;c<10;c++){
                if(!dev.fault)assert(dev.regs[32+c]==U(scores[sent-1][c]));
                checksum=checksum*16777619u^dev.regs[32+c];
                if(int32_t(dev.regs[32+c])>int32_t(dev.regs[32+top]))top=c;
            }
            correct+=top==labels[0][sent-1];
            completions.push_back(ticks-1);
        }
        if(sent==360){sc_stop();return;}
        for(int k=0;k<64;k++)dev.regs[64+k]=pixels[sent][k];
        start.write(++sent);
    }
};

int sc_main(int argc,char** argv){
    assert(argc==6||argc==9);
    U id=std::stoul(argv[1]),bus=std::stoul(argv[2]),ram=std::stoul(argv[3]),lanes=std::stoul(argv[4]);
    assert(id<=6&&bus&&ram);
    std::string prefix=argv[5];
    sc_clock clock("clock",10,SC_NS,0.5,10,SC_NS,true);
    sc_signal<U> start,done;
    Array acc("array",lanes,prefix=="-"||id!=2?"":prefix+"-edges.csv");
    if(argc==9){
        acc.high=std::stoul(argv[6]);
        acc.hold=std::stoul(argv[7]);
        acc.fault=std::stoul(argv[8]);
        assert(acc.high<=16 && acc.hold<=1 && (!acc.hold||acc.high));
        assert(acc.fault<=2560 && (!acc.fault||id==6));
    }
    acc.clk(clock);acc.start(start);acc.done(done);
    if(id==6){
        Source src("source",acc);
        src.clk(clock);src.start(start);src.done(done);
        sc_start();
        if(argc==9)std::cout<<"CHECKSUM "<<src.checksum<<std::endl;
        assert((acc.fault||src.correct==344)&&acc.completed==360&&src.ticks==1+360*(acc.age+1));
        assert(sc_time_stamp()==sc_time(src.ticks*10,SC_NS));
        if(prefix!="-"){
            std::ofstream f(prefix+"-images.csv");
            f<<"image,completion_edge,interval_cycles\n";
            for(unsigned i=0;i<360;i++){
                assert(src.completions[i]==(i+1)*(acc.age+1));
                f<<i<<','<<src.completions[i]<<','<<acc.age+1<<'\n';
            }
        }
        std::cout<<"RESULT "<<src.ticks-1<<' '<<src.completions.front()<<' '<<src.completions.back()
            <<" 0 0 0 0 0 0 0 "<<acc.age<<' '<<src.correct<<"\n";
        return 0;
    }
    Core cpu("core",acc,id,bus,ram);
    cpu.clk(clock);cpu.start(start);cpu.done(done);
    sc_start();
    assert(cpu.finished&&cpu.stores==3600&&cpu.correct==344);
    assert(acc.completed==(id%3?360:0));
    assert(cpu.multiplies==(id%3?0:230400));
    assert(sc_time_stamp()==sc_time(cpu.cycles*10,SC_NS));
    Q check=2+cpu.insns+2*cpu.branches+2*cpu.multiplies+
        (cpu.loads+cpu.stores)*(ram-1)+(cpu.reads+cpu.writes)*(bus-1)+acc.completed*(acc.age+1);
    assert(cpu.cycles==check);
    if(prefix!="-"){
        std::ofstream log(prefix+"-images.csv");
        log<<"image,completion_edge,interval_cycles\n";
        Q last=0;
        for(size_t i=0;i<cpu.completions.size();i++){
            Q edge=cpu.completions[i];
            log<<i<<','<<edge<<','<<edge-last<<'\n';last=edge;
        }
    }
    std::cout<<"RESULT "<<cpu.cycles<<' '<<cpu.completions.front()<<' '<<cpu.completions.back()
        <<' '<<cpu.insns<<' '<<cpu.reads<<' '<<cpu.writes<<' '<<cpu.loads<<' '<<cpu.stores
        <<' '<<cpu.branches<<' '<<cpu.multiplies<<' '<<acc.age<<' '<<cpu.correct<<"\n";
    return 0;
}
