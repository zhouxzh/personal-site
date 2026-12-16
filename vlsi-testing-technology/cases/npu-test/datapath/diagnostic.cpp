#include <algorithm>
#include <cstdio>
#include "datapath.h"
// Special test configuration. Every PE sees -1, then seven 0 products.
int main(){
    uint32_t regs[1024]{},base[10],out[10],voted[10];
    for(int k=0;k<8;k++){
        regs[64+k]=1;
        for(int c=0;c<10;c++)regs[128+c*64+k]=255;
    }
    mac::infer(regs,{0,0},base);
    for(auto v:base) if(v!=uint32_t(-8))return 1;
    puts("node,stuck,faults,score_detected,label_detected");
    for(unsigned start:{64u,96u})for(unsigned sa=0;sa<2;sa++){
        int score=0,label=0;
        for(unsigned b=0;b<16;b++)for(unsigned s=0;s<80;s++){
            unsigned mode=start+2*b+sa;
            mac::infer(regs,{mode,s},out);
            mac::infer(regs,{mode,s},voted,16);
            if(!std::equal(out,out+10,voted))return 2;
            int pred=0;
            for(int c=0;c<10;c++){
                if(start==64 && out[c]!=uint32_t(mac::signed16(-8+(c==int(s%10)?(sa?7:-1)*(1<<b):0))))return 3;
                if(mac::signed16(out[c])>mac::signed16(out[pred]))pred=c;
            }
            score+=!std::equal(out,out+10,base);
            label+=pred!=0;
        }
        printf("%s,SA%u,1280,%d,%d\n",start==64?"product":"adder",sa,score,label);
        if(start==64 && score!=1280)return 4;
    }
}
