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

  gemmini_flush(0);
  for(int c=0;c<10;c++){
    off[c]=bias[0][c];
    for(int k=0;k<64;k++) wt[k][c]=weights[c][k];
  }

  gemmini_fence();

  for(int i=0;i<360;i+=16) {
    int n=i==352 ? 8 : 16;
    tiled_matmul_auto(n,16,64,(const elem_t *)pixels[i],&wt[0][0],off,&out[i][0],
      64,16,16,16,MVIN_SCALE_IDENTITY,MVIN_SCALE_IDENTITY,MVIN_SCALE_IDENTITY,
      NO_ACTIVATION,ACC_SCALE_IDENTITY,0,true,false,false,true,false,0,FLOW);
  }
  gemmini_fence();
  return 0;
}
