#ifndef OVERLAP
#define OVERLAP 0
#endif
#include "boot.h"
#ifndef BATCH
#define BATCH 16
#endif
typedef unsigned long long U64;
#define ONE 0x3f80000000000000ull
#define NONE 0xffffffffu
static signed char wt[64][16];
static int off[16], out[16][16];
static U64 tile(u32 a,u32 m){ return ((U64)m<<48)|(16ull<<32)|a; }
static void field(u32 x){print(",");number(x);}
static u32 issue(u32 f,U64 a,U64 b){
    npu[0]=a;npu[1]=a>>32;npu[2]=b;npu[3]=b>>32;
    __asm__ volatile("" ::: "memory");
    if(f==0x102) npu[14]=2; else npu[4]=f;
    u32 status=npu[5];
    __asm__ volatile("" ::: "memory");
    return status;
}
#define SEND(f,a,b) do{u32 status=issue(f,a,b);if(status){print("ERROR");field(f);field(status);print("\n");return;}}while(0)
static void stamp(u32 ws,u32 images){
    print("LT");field(ws);field(images);
    for(u32 r=10;r<=13;r++) field(npu[r]);
    for(u32 r=15;r<=17;r++) field(npu[r]);
    print("\n");
}
void run(void){
    npu[6]=0;
    if(issue(99,0,0)!=1 || issue(4,0,0)!=2 ||
       issue(0,ONE|0x100101,64)!=0 || issue(2,0x10000000,tile(0,1))!=4 ||
       issue(2,0x80000000,tile(16383,2))!=3){print("ERROR guards\n");return;}
    if(issue(0x102,0,tile(16,1))!=6 || issue(0,ONE|0x10000,1ull<<48) ||
       issue(6,tile(NONE,16),tile(NONE,1)) || issue(0x102,(U64)pixels,tile(0,1)) ||
       issue(0x102,(U64)pixels,tile(16,1))!=6 || issue(4,tile(0,1),tile(64,16))!=6){
        print("ERROR prefetch guards\n");return;
    }
    print("GUARDS OK\n");
    for(u32 j=0;j<16;j++){
        off[j]=j<10?bias[0][j]:0;
        for(u32 k=0;k<64;k++) wt[k][j]=j<10?weights[j][k]:0;
    }
    for(u32 ws=0;ws<2;ws++){
        const u32 fault=0;
        npu[6]=fault;
        SEND(0,ONE|0x10000|(ws<<2),1ull<<48);
        SEND(0,ONE|0x100101,64);
        SEND(0,ONE|0x100109,16);
        SEND(0,ONE|0x100111,0);
        SEND(0,2,ONE|64);
        u32 correct=0,hash=0,errors=0;
        for(u32 k=0;k<64;k+=16) SEND(1,(U64)wt[k],tile(64+k,16));
        if(!fault) stamp(ws,0);
        for(u32 i=0;i<360;i+=BATCH){
            u32 m=360-i<BATCH?360-i:BATCH;
            u32 c=0x80000000u+((ws && (i&16))?512:0);
            SEND(14,(U64)off,tile(c,m));
            for(u32 k=0;k<64;k+=16){
                u32 slot=OVERLAP?(k&16):k;
                if(!OVERLAP || k==0) SEND(2,(U64)&pixels[i][k],tile(slot,m));
                SEND(6,tile(ws?64+k:NONE,16),tile(ws||k==48?c|0x40000000u:NONE,m));
                if(OVERLAP && k<48) SEND(0x102,(U64)&pixels[i][k+16],tile(slot^16,m));
                SEND(ws||k==0?4:5,tile(slot,m),tile(ws?NONE:64+k,16));
            }
            SEND(3,(U64)out,tile(c|0x20000000u,m));
            if(!fault) stamp(ws,i+m);
            for(u32 r=0;r<m;r++){
                u32 best=0;
                for(u32 j=0;j<10;j++){
                    int v=out[r][j];
                    if(v>out[r][best]) best=j;
                    if(!fault && v!=scores[i+r][j]) errors++;
                    hash=hash*16777619u^(u32)v;
                }
                for(u32 j=10;j<16;j++) errors+=out[r][j]!=0;
                correct+=best==labels[0][i+r];
            }
        }
        print("RES");field(ws);field(fault);field(correct);field(hash);field(errors);
        field(npu[7]);field(npu[8]);field(npu[9]);print("\n");
    }
    print("DONE\n");
}
