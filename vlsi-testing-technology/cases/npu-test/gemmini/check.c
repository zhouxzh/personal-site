// Run on the Rocket core. Tiled Gemmini RoCC matmul, no CPU matmul fallback.
#include <stdint.h>
#include <stdio.h>
#include "include/gemmini_testutils.h"
#include "vectors.h"
_Static_assert(DIM==16 && sizeof(elem_t)==1 && sizeof(acc_t)==4,"check generated parameters");
static elem_t wt[64][16] row_align(1);
static acc_t off[16] row_align_acc(1);
static acc_t out[360][16] row_align_acc(1);
#ifndef FLOW
#error "Choose FLOW=WS or OS"
#endif
int main(void) {
  const char *name = FLOW == WS ? "WS" : "OS";
  gemmini_flush(0);
  for(int c=0;c<10;c++){
    off[c]=bias[0][c];
    for(int k=0;k<64;k++) wt[k][c]=weights[c][k];
  }
  printf("START Digits %s DIM=%d images=360\n",name,DIM);
  gemmini_fence();
  unsigned long start=read_cycles();
  for(int i=0;i<360;i+=16) {
    int n=i==352 ? 8 : 16;
    tiled_matmul_auto(n,16,64,(const elem_t *)pixels[i],&wt[0][0],off,&out[i][0],
      64,16,16,16,MVIN_SCALE_IDENTITY,MVIN_SCALE_IDENTITY,MVIN_SCALE_IDENTITY,
      NO_ACTIVATION,ACC_SCALE_IDENTITY,0,true,false,false,true,false,0,FLOW);
  }
  gemmini_fence();
  unsigned long elapsed=read_cycles()-start;
  unsigned hash=0;
  int correct=0, mismatch=0, diff=0, pad=0;
  for(int i=0;i<360;i++){
    int top=0,ref=0;
    for(int c=0;c<10;c++){
      int v=out[i][c];
      if(v!=scores[i][c]) {
        if(mismatch<3) printf("DIFF i=%d c=%d got=%d ref=%d\n",i,c,v,scores[i][c]);
        ++mismatch;
      }
      hash=hash*16777619u^(unsigned)v;
      if(v>out[i][top])top=c;
      if(scores[i][c]>scores[i][ref])ref=c;
    }
    for(int c=10;c<16;c++) pad+=out[i][c]!=0;
    correct+=top==labels[0][i];
    diff+=top!=ref;
  }
  printf("RESULT Digits %s correct=%d/360 mismatch=%d/3600 predictions_changed=%d padding_errors=%d checksum=%u cycles=%lu\n",name,correct,mismatch,diff,pad,hash,elapsed);
  // A mismatch is intentional here. Compare the checksum against the monitored values on host.
  return pad!=0;
}
