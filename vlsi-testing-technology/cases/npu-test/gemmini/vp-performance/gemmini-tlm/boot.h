#include "vectors.h"
typedef unsigned int u32;
static volatile u32 *const npu=(volatile u32*)0x10000000UL;
static void print(const char *s) {
    while (*s) *(volatile u32*)0x09000000UL=(unsigned char)*s++;
}
static void number(u32 x) {
    if(x>=10) number(x/10);
    *(volatile u32*)0x09000000UL='0'+x%10;
}
#ifdef __riscv
__asm__(".section .text.start,\"ax\"\n.global _start\n_start:\n"
        "li sp,0x90000000\ncall run\nfence iorw,iorw\n"
        "li t0,0x11000000\nsw zero,0(t0)\n1: j 1b\n.text\n");
#else
__asm__(".section .text.start,\"ax\"\n.global _start\n_start:\n"
        "ldr x0,=0x90000000\nmov sp,x0\nbl run\n"
        "ldr x0,=0x84000008\nhvc #0\n1: b 1b\n.text\n");
#endif
