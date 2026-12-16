#include <algorithm>
#include <cstdint>
#include <cstdio>
#include "datapath.h"
#include "vectors.h"

int main(){
    uint32_t regs[1024]{}, out[10], voted[10];
    for(int c=0;c<10;c++){
        regs[16+c]=bias[0][c];
        for(int k=0;k<64;k++) regs[128+c*64+k]=weights[c][k];
    }
    puts("node,bit,type,row,col,correct,changed,lost,fixed,images_with_score_error,checksum");
    for(unsigned m=64;m<128;m++) for(unsigned site=0;site<80;site++){
        const int bit=(m%32)/2, sa=m%2, row=site/10, col=site%10;
        uint32_t hash=0;
        int correct=0,changed=0,lost=0,fixed=0,errors=0;
        for(int i=0;i<360;i++){
            std::copy_n(pixels[i],64,regs+64);
            mac::infer(regs,{m,site},out,0);
            mac::infer(regs,{m,site},voted,16);
            auto force=[&](int n){int u=(n+65536)%65536;return n+(sa-(u/(1<<bit))%2)*(1<<bit);};
            int sum=bias[0][col];
            for(int k=0;k<64;k++){
                int p=pixels[i][k]*weights[col][k];
                if(k%8==row && m<96) p=force(p);
                sum+=p;
                if(k%8==row && m>=96) sum=force(sum);
                sum=((sum+163840)%65536)-32768;
            }
            int best=-32769,pred=0,gold=0;
            for(int c=0;c<10;c++){
                int v=c==col?sum:scores[i][c];
                if(out[c]!=uint32_t(v)||out[c]!=voted[c])return 2;
                if(v>best){best=v;pred=c;}
                if(scores[i][c]>scores[i][gold])gold=c;
                hash=hash*16777619u^uint32_t(v);
            }
            int t=labels[0][i];
            correct+=pred==t; changed+=pred!=gold;lost+=(gold==t && pred!=t);
            fixed+=(gold!=t && pred==t);errors+=sum!=scores[i][col];
        }
        printf("%s,%d,SA%d,%d,%d,%d,%d,%d,%d,%d,%u\n",m<96?"product":"adder",bit,sa,row,col,correct,changed,lost,fixed,errors,hash);
    }
}
