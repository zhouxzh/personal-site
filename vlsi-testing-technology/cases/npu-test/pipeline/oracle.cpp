// Independent scalar reference. Compute only the affected column for each fault.
#include "vectors.h"
#include <cstdint>
#include <cstdio>
int main(){
  puts("fault,correct,checksum");
  for(int id=1;id<=5120;id++){
    int n=(id-1)%2560,row=n/320,col=n/32%10,bit=n/2%16;
    auto force=[=](int x){ return (n&1)?(x|(1<<bit)):(x&~(1<<bit)); };
    int right=0; uint32_t hash=0;
    for(int i=0;i<360;i++){
      int s=bias[0][col],best=-32769,top=-1;
      for(int k=0;k<64;k++){
        int p=weights[col][k]*pixels[i][k];
        if(k%8==row && id>2560)p=force(p);
        s=int16_t(s+p);
        if(k%8==row && id<=2560 && bit<8)s=int16_t(force(s));
      }
      for(int c=0;c<10;c++){
        int v=c==col?s:scores[i][c];
        if(v>best){best=v;top=c;}
        hash=hash*16777619u^uint32_t(v);
      }
      right+=top==labels[0][i];
    }
    printf("%d,%d,%u\n",id,right,hash);
  }
}
