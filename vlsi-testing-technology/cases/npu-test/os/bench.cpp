#include "Vos_top.h"
#include "vectors.h"
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using U=uint32_t;
using L=uint64_t;
int main(int argc,char**argv){
    if(argc!=4)return 2;
    int batch=atoi(argv[1]),start=atoi(argv[2]),end=atoi(argv[3]);
    assert(batch>=1 && batch<=8 && 360%batch==0 && start>=0 && end<=5120);
    Vos_top m;
    m.clk=0;m.issue=m.valid=m.first=m.load_bias=0;
    m.read_row=0;m.pixels=0;m.bias_in=0;m.word_in=0;
    int edges=0;
    auto tick=[&](){m.clk=0;m.eval();m.clk=1;m.eval();++edges;};
    puts("batch,fault,edges,correct,checksum,score_changed,label_changed,lost,fixed");
    for(int id=start;id<=end;id++){
        edges=0;
#ifdef FI
        m.fault=id;
#else
        assert(id==0);
#endif
        U hash=0;
        int right=0,changed=0,labels_changed=0,lost=0,fixed=0;
        for(int i=0;i<360;i+=batch){
            m.load_bias=1;
            for(int c=0;c<10;c++){m.bias_in=bias[0][c];tick();}
            m.load_bias=0;
            for(int t=0;t<64+batch-1+9;t++){
                L xs=0;
                for(int r=0;r<batch;r++){
                    int k=t-r;
                    if(k>=0 && k<64)xs|=L(pixels[i+r][k])<<(8*r);
                }
                m.pixels=xs;
                m.first=(t==0);m.valid=(t<64);
                for(int slot=0;slot<3;slot++){
                    U w=0;
                    for(int j=0;j<4;j++){
                        int c=slot*4+j,k=t-c;
                        if(c<10 && k>=0 && k<64)w|=U(uint8_t(weights[c][k]))<<(8*j);
                    }
                    m.word_in=w;m.issue=(slot==2);tick();
                }
            }
            m.issue=m.first=m.valid=0;
            tick();tick();
            for(int r=0;r<batch;r++){
                m.read_row=r;tick();
                int top=0,gold=0,best=-32769;
                for(int c=0;c<10;c++){
                    int v=int16_t(m.scores[c/2]>>(16*(c%2)));
                    if(v!=scores[i+r][c]){
                        assert(id>0 && (id-1)%2560/320==r && (id-1)/32%10==c);
                        ++changed;
                    }
                    if(v>best){top=c;best=v;}
                    if(scores[i+r][c]>scores[i+r][gold])gold=c;
                    hash=hash*16777619u^U(v);
                }
                int label=labels[0][i+r];
                right+=top==label;labels_changed+=top!=gold;
                lost+=(gold==label && top!=label);fixed+=(gold!=label && top==label);
            }
        }
        assert(edges==(360/batch)*(10+3*(64+batch-1+9)+2+batch));
        if(!id)assert(right==344 && hash==1048214491);
        printf("%d,%d,%d,%d,%u,%d,%d,%d,%d\n",batch,id,edges,right,hash,changed,labels_changed,lost,fixed);
    }
    m.final();
}
