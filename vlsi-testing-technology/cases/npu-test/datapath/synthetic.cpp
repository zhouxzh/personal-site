#include <algorithm>
#include <iostream>
#include "datapath.h"
#include "vectors.h"
int main(){
    uint32_t regs[1024]{},base[10],out[10],voted[10];
    for(int c=0;c<10;c++){
        regs[16+c]=bias[0][c];
        for(int k=0;k<64;k++) regs[128+c*64+k]=weights[c][k];
    }
    while(std::cin>>regs[64]){
        for(int k=1;k<64;k++) if(!(std::cin>>regs[64+k]))return 1;
        mac::infer(regs,{0,0},base);
        for(unsigned m=64;m<96;m++)for(unsigned s=0;s<80;s++){
            mac::infer(regs,{m,s},out);
            mac::infer(regs,{m,s},voted,16);
            if(!std::equal(out,out+10,voted))return 2;
            std::cout<<!std::equal(out,out+10,base);
        }
        std::cout<<'\n';
    }
}
