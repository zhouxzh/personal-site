// Independent scalar propagation model for both physical mappings.
#include "vectors.h"
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
int main(int argc,char** argv){
    if(argc!=4)return 2;
    const bool os=argv[1][0]=='o';
    int A=atoi(argv[2]),P=atoi(argv[3]);
    puts("fault,row,col,bank,bit,sa,protected,correct,checksum,exposed,exposed_correct,activated,score_changed,label_changed,lost,fixed,peak_delta,first_label_change");
    for(int id=1;id<=5120;id++){
        int site=(id-1)%2560,row=site/320,col=site/32%10,bit=site/2%16,sa=site%2;
        bool prod=id>2560,covered=bit>=16-(prod?P:A);
        int correct=0,exposed=0,exposed_correct=0,activated=0,changed=0,flips=0,lost=0,fixed=0,peak=0,first=-1;
        uint32_t hash=0;
        for(int i=0;i<360;i++){
            bool hit=!os||i%8==row,active=false;
            int sum=bias[0][col];
            auto force=[&](int v){
                int a=int16_t(sa?v|(1<<bit):v&~(1<<bit));
                active|=a!=v;
                return covered?v:a;
            };
            if(hit){
                for(int k=0;k<64;k++){
                    bool here=os||k%8==row;
                    int p=weights[col][k]*pixels[i][k];
                    if(here && prod)p=force(p);
                    sum=int16_t(sum+p);
                    if(here && !prod)sum=force(sum);
                }
            }else sum=scores[i][col];
            int delta=abs(sum-scores[i][col]);
            if(delta>peak)peak=delta;
            changed+=delta!=0;activated+=active;
            int best=-32769,top=0,gold=0;
            for(int c=0;c<10;c++){
                int v=c==col?sum:scores[i][c];
                if(v>best){top=c;best=v;}
                if(scores[i][c]>scores[i][gold])gold=c;
                hash=hash*16777619u^uint32_t(v);
            }
            int label=labels[0][i];
            if(top!=gold && first<0)first=i;
            correct+=top==label;flips+=top!=gold;
            lost+=top!=label && gold==label;fixed+=top==label && gold!=label;
            exposed+=hit;exposed_correct+=(hit&&top==label);
        }
        assert(correct==344-lost+fixed && activated>=changed && changed>=flips && exposed>=activated);
        printf("%d,%d,%d,%c,%d,%d,%d,%d,%u,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",id,row,col,prod?'P':'A',bit,sa,covered,correct,hash,exposed,exposed_correct,activated,changed,flips,lost,fixed,peak,first);
    }
}
