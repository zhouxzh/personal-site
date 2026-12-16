#pragma once
#include <systemc>
#include <tlm>
#include <tlm_utils/simple_initiator_socket.h>
#include <tlm_utils/simple_target_socket.h>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <cstdlib>

struct GemminiTlm : sc_core::sc_module {
    tlm_utils::simple_target_socket<GemminiTlm,32> target_socket{"target_socket"};
    tlm_utils::simple_initiator_socket<GemminiTlm,32> initiator_socket{"initiator_socket"};
    using U=uint32_t;
    using L=uint64_t;
    static constexpr U ACC=1u<<31, ADD=1u<<30, FULL=1u<<29, NONE=~0u;
    static constexpr L ONE=0x3f80000000000000ull;
    struct Tile {
        U addr,m,n,row;
        explicit Tile(L x=0):addr(U(x)),m(x>>48),n((x>>32)&65535),row(addr&0x1fffffff){}
        bool valid(U flags,U rows) const {
            return (addr&0xe0000000)==flags && m && m<=16 && n && n<=16 && row<=rows-m;
        }
        bool sp() const {return valid(0,16384);}
    };
    int8_t spad[16384][16]{},weights[16][16]{};
    U acc[1024][16]{},partial[16][16]{};
    U reg[18]{}; // rs1 lo/hi, rs2 lo/hi, funct, status, fault, opportunities, activated, MACs
    U stride[4]{},configured=0;
    bool ws=false,pending=false,resident=false;
    Tile src,dst;
    std::ofstream trace;
    explicit GemminiTlm(sc_core::sc_module_name name):sc_module(name){
        target_socket.register_b_transport(this,&GemminiTlm::access);
        if(auto path=std::getenv("GEMMINI_TRACE")) trace.open(path,std::ios::binary);
    }
    U read_acc(U row,U j){
        U v=acc[row][j], f=reg[6];
        if(f && row<512 && j==3){
            ++reg[7];
            U mask=1u<<((f-1)/2);
            U changed=((f-1)&1)?v|mask:v&~mask;
            reg[8]+=changed!=v;
            return changed;
        }
        return v;
    }
    // One queued MVIN descriptor. A pair joins before the next command.
    bool queued=false;
    L next_addr=0;
    Tile next;
    // Resource service time. No wait here: the initiator receives annotated time.
    enum Resource : U { DMA=10, SPAD, ARRAY, ACCUM };
    static constexpr U period_ns=5, startup=8, bus_bytes=16;
    void charge(Resource r,U cycles,sc_core::sc_time& delay){
        reg[r]+=cycles;
        delay+=sc_core::sc_time(double(cycles)*period_ns,sc_core::SC_NS);
    }
    int transfer(U f,L addr,Tile t,sc_core::sc_time& delay){
        bool out=f==3,wide=t.addr&ACC;
        U id=out?3:f==14?2:f==1?1:0;
        if(!(configured&(1<<id))) return 2;
        if(out ? !t.valid(ACC|FULL,1024) : !(t.sp()||t.valid(ACC,1024))) return 3;
        U bytes=t.n*(wide?4:1);
        if(addr<0x80000000ull || addr>=0x90000000ull ||
           addr+L(t.m-1)*stride[id]+bytes>0x90000000ull) return 4;
        for(U i=0;i<t.m;i++){
            U buf[16]{};
            if(out) for(U j=0;j<t.n;j++) buf[j]=read_acc(t.row+i,j);
            tlm::tlm_generic_payload p;
            p.set_command(out?tlm::TLM_WRITE_COMMAND:tlm::TLM_READ_COMMAND);
            p.set_address(addr+L(i)*stride[id]);
            p.set_data_ptr(reinterpret_cast<unsigned char*>(buf));
            p.set_data_length(bytes);
            p.set_streaming_width(bytes);
            initiator_socket->b_transport(p,delay);
            if(!p.is_response_ok()) return 5;
            if(out){
                if(trace.is_open()) trace.write(reinterpret_cast<char*>(buf),bytes);
            } else if(wide) std::memcpy(acc[t.row+i],buf,bytes);
            else std::memcpy(spad[t.row+i],buf,bytes);
        }
        // One descriptor per command, beats rounded separately for each row.
        charge(DMA,startup+t.m*((bytes+bus_bytes-1)/bus_bytes),delay);
        charge(wide?ACCUM:SPAD,t.m,delay);
        if(out && trace.is_open()) trace.flush();
        return 0;
    }
    int execute(U f,L x,L y,sc_core::sc_time& delay){
        Tile a(x),b(y);
        if(queued && f!=4 && f!=5) return 6;
        if(f==0){
            U id=(x>>3)&3;
            if(x==(ONE|0x10000|((x>>2&1)<<2)) && y==(1ull<<48)){
                ws=x&4; pending=resident=false; configured|=16;
            } else if(id<3 && x==(ONE|0x100101|(id<<3)) && y<=0xffffffffu){
                stride[id]=y; configured|=1<<id;
            } else if(x==2 && (y>>32)==(ONE>>32)){
                stride[3]=U(y);configured|=8;
            } else return 1;
            return 0;
        }
        if(f==1||f==2||f==14||f==3) return transfer(f,x,b,delay);
        if(f!=4 && f!=5 && f!=6) return 1;
        if(!(configured&16)) return 2;
        if(f==6){
            if(pending) return 2;
            if(ws?!a.sp():a.addr!=NONE) return 3;
            if(!b.valid(ACC,1024)&&!b.valid(ACC|ADD,1024)&&(ws||b.addr!=NONE)) return 3;
            src=a; dst=b;pending=true;return 0;
        }
        if(!pending || (f==5 && (!resident||ws))) return 2;
        Tile w=ws?src:b;
        if(!a.sp()||!w.sp()||(ws&&b.addr!=NONE)||a.n!=w.m||
           dst.m!=a.m||dst.n!=w.n) return 3;
        if(f==5 && (last_m!=a.m||last_n!=w.n)) return 3;
        if(queued && ((a.row!=0 && a.row!=16) || next.row!=(a.row^16u) ||
           next.m!=a.m || next.n!=a.n || w.row<32)) return 6;
        // Finish the shared scratchpad reads before either parallel branch.
        charge(SPAD,a.m+w.m,delay);
        auto start=delay;
        auto load_end=start;
        if(queued){
            int err=transfer(2,next_addr,next,load_end);
            if(err) return err;
        }
        if(ws) for(U k=0;k<w.m;k++) std::memcpy(weights[k],spad[w.row+k],w.n);
        for(U i=0;i<a.m;i++) for(U j=0;j<w.n;j++){
            U sum=f==5?partial[i][j]:0;
            for(U k=0;k<a.n;k++)
                sum+=int(spad[a.row+i][k])*int(ws?weights[k][j]:spad[w.row+k][j]);
            partial[i][j]=sum;
            if(dst.addr!=NONE)
                acc[dst.row+i][j]=sum+((dst.addr&ADD)?read_acc(dst.row+i,j):0);
        }

        // Rectangular wavefront. WS shifts in weights before streaming A.
        charge(ARRAY,a.m+a.n+w.n-2+(ws?w.m:0),delay);
        if(dst.addr!=NONE) charge(ACCUM,a.m*((dst.addr&ADD)?2:1),delay);
        if(queued){
            // LT fork/join: include the annotated downstream RAM latency.
            auto end=delay>load_end?delay:load_end;
            reg[16]+=U(((delay-start)+(load_end-start)-(end-start)).value() /
                       sc_core::sc_time(period_ns,sc_core::SC_NS).value());
            ++reg[17];
            delay=end;
            queued=false;
        }
        reg[9]+=a.m*a.n*w.n;
        last_m=a.m;last_n=w.n;
        pending=false;resident=!ws && dst.addr==NONE;
        return 0;
    }
    U last_m=0,last_n=0;
    void access(tlm::tlm_generic_payload& p,sc_core::sc_time& delay){
        auto addr=p.get_address();
        p.set_response_status(tlm::TLM_ADDRESS_ERROR_RESPONSE);
        if(addr%4||addr>=sizeof reg) return;
        if(p.get_byte_enable_ptr()){p.set_response_status(tlm::TLM_BYTE_ENABLE_ERROR_RESPONSE);return;}
        if(!p.get_data_ptr()||p.get_data_length()!=4||p.get_streaming_width()<4){
            p.set_response_status(tlm::TLM_BURST_ERROR_RESPONSE);return;
        }
        U index=addr/4,v=0;
        if(p.is_read()) std::memcpy(p.get_data_ptr(),&reg[index],4);
        else if(p.is_write() && (index<=4||index==6||index==14)){
            std::memcpy(&v,p.get_data_ptr(),4);
            if(index==6){
                if(v>64){reg[5]=1;}
                else {reg[6]=v;reg[5]=reg[7]=reg[8]=reg[9]=reg[10]=reg[11]=reg[12]=reg[13]=reg[14]=reg[15]=reg[16]=reg[17]=0;queued=false;configured=0;pending=resident=false;}
            } else {
                reg[index]=v;
                L x=reg[0]|L(reg[1])<<32, y=reg[2]|L(reg[3])<<32;
                if(index==14){
                    Tile t(y);
                    if(v!=2 || !pending || queued || !t.sp() || (t.row!=0 && t.row!=16)) reg[5]=6;
                    else {next_addr=x;next=t;queued=true;reg[5]=0;}
                } else if(index==4){
                    auto before=delay;
                    reg[5]=execute(v,x,y,delay);
                    reg[15]+=U((delay-before).value()/sc_core::sc_time(period_ns,sc_core::SC_NS).value());
                }
            }
        } else {p.set_response_status(tlm::TLM_COMMAND_ERROR_RESPONSE);return;}
        p.set_response_status(tlm::TLM_OK_RESPONSE);
    }
};
