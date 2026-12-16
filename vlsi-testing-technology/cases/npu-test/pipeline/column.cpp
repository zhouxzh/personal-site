#include "Vcolumn.h"
#include "vectors.h"
#include <cstdio>
#include <cstdlib>
#include <cstdint>
int main(int argc,char **argv){
    if(argc!=3) return 1;
    Vcolumn dut;
    puts("fault,correct,checksum");
    for(int id=atoi(argv[1]); id<=atoi(argv[2]); ++id){
        int col=((id-1)/32%10), right=0;
        uint32_t hash=0;
        dut.fault=id;
        uint64_t weight[8]={};
        for(int k=0;k<64;++k)
            weight[k/8]|=uint64_t(uint8_t(weights[col][k]))<<(8*(k%8));
        for(int i=0;i<360;++i){
            int sum=bias[0][col],top=-1,best=-32769;
            for(int b=0;b<8;++b){
                dut.weights=weight[b];
                dut.north=uint16_t(sum);
                // Edge r stores the product, edge r+1 the voted sum.
                for(int t=0;t<=8;++t){
                    dut.pixels=t<8 ? uint64_t(pixels[i][b*8+t])<<(8*t) : 0;
                    dut.clk=0;dut.eval();dut.clk=1;dut.eval();
                }
                sum=int16_t(dut.result);
            }
            for(int c=0;c<10;++c){
                int v=c==col?sum:scores[i][c];
                if(v>best){best=v;top=c;}
                hash=hash*16777619u^uint32_t(v);
            }
            right+=top==labels[0][i];
        }
        printf("%d,%d,%u\n",id,right,hash);
    }
    dut.final();
}
