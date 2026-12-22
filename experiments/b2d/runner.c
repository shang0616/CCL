/* Standalone Windows consumer. Arguments: mode fuel capacity image source slots.
   stdout is the payload only. stderr contains a machine-readable receipt. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <windows.h>

static int32_t code[512], data[601], out[512];
static int staged, ticks;
static int32_t returned;
static int64_t stamp(void) {
    LARGE_INTEGER t;
    QueryPerformanceCounter(&t);
    return t.QuadPart;
}
static int number(const char *token, int32_t *v) {
    char *end;
    errno = 0;
    intmax_t x = strtoimax(token, &end, 10);
    if (errno || end==token || *end || x<INT32_MIN || x>INT32_MAX) return 0;
    *v = (int32_t)x;
    return 1;
}
static int read_words(char *name, int32_t *dest, int capacity) {
    FILE *f = fopen(name, "rb");
    if (!f) return -1;
    char token[64];
    int n = 0;
    while (fscanf(f, "%63s", token)==1) {
        if (n>=capacity || !number(token, dest+n)) {
            n = -1;
            break;
        }
        n++;
    }
    if (ferror(f)) n = -1;
    fclose(f);
    return n;
}
static int validate(int n, int mode) {
    /* Operand shape table: 0 padding, 1 register, 2 literal, 3 program counter. */
    static const int spec[8][3]={{1,2,0},{1,1,0},{1,1,1},{1,1,3},{1,0,0},{1,0,0},{1,1,0},{1,1,0}};
    if (!n || n%4 || code[n-4]!=4) return 2;
    for (int i=0; i<n; i+=4) {
        int op=code[i];
        if (op<0 || op>=mode) return 2;
        for (int k=0; k<3; k++) {
            int32_t x=code[i+1+k];
            switch (spec[op][k]) {
                case 0: if (x) return 2; break;
                case 1: if ((uint32_t)x>=16) return 2; break;
                case 3: if (x<0 || x>=n/4) return 2; break;
            }
        }
    }
    return 0;
}
static int compute(int fuel, int cap, int len, int words) {
        int32_t scratch[300];
        for (int i=0; i<words; i++) scratch[i]=0;
        int32_t reg[16]={0};
        int pc=0;
        reg[0]=len;
        for (;;) {
            if (ticks==fuel) return 5;
            ticks++;
            int32_t *ins=code+4*pc++;
            int a=ins[1], b=ins[2], c=ins[3];
            switch (ins[0]) {
            case 0: reg[a]=b; continue;
            case 1:
                if (reg[b]<0 || reg[b]>=len) return 3;
                reg[a]=data[reg[b]];
                continue;
            case 2:
                if ((reg[c]>0 && reg[b]>INT32_MAX-reg[c]) ||
                    (reg[c]<0 && reg[b]<INT32_MIN-reg[c])) return 4;
                reg[a]=reg[b]+reg[c];
                continue;
            case 3: if (reg[a]<reg[b]) pc=c; continue;
            case 4:
                returned=reg[a];
                return returned ? 7 : 0;
            case 5:
                if (staged==cap) return 6;
                out[staged++]=reg[a];
                continue;
            case 6:
            case 7: {
                uint32_t at=(uint32_t)reg[b];
                if (at >= (uint32_t)words) return 8;
                if (ins[0]==6) reg[a]=scratch[at];
                else scratch[at]=reg[a];
                continue;
            }
            }
        }
}
int main(int argc, char **argv) {
    if (argc!=7) return 64;
    LARGE_INTEGER rate;
    QueryPerformanceFrequency(&rate);
    int32_t mode, fuel, cap, slots;
    if (!number(argv[1],&mode) || !number(argv[2],&fuel) || !number(argv[3],&cap)
        || !number(argv[6],&slots) || slots<0 || slots>300 || (mode==6 && slots)
        || (mode!=8 && mode!=6) || fuel<0 || fuel>65536 || cap<0 || cap>512) return 64;
    int64_t a=stamp();
    int n=read_words(argv[4],code,512);
    int len=read_words(argv[5],data,600);
    int64_t b=stamp();
    int status=(n<0 || len<0)?1:validate(n,mode);
    int64_t c=stamp();
    if (!status) status=compute(fuel,cap,len,slots);
    int64_t d=stamp();
    if (!status) {
        for (int i=0;i<staged;i++) printf("%" PRId32 "\n",out[i]);
        if (fflush(stdout) || ferror(stdout)) return 74;
    }
    int64_t e=stamp();
    fprintf(stderr,"%d %d %d %d %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 "\n",
            status,ticks,staged,returned,rate.QuadPart,b-a,c-b,d-c,e-d);
    return 0;
}
