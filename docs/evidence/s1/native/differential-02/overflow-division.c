/* AUTOMATIC Core IR subset lowering; runtime helpers are handwritten. */
#include "runtime.h"
static void entry(Context *c) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    uint8_t r3 = 0;
    goto b0;
b0: ;
    c->span_start=39; c->span_end=40; if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(9223372036854775808));
    if(c->fault) goto cleanup;
    c->span_start=62; c->span_end=63; if(!tick(c)) goto cleanup;
    r1 = from_i64_bits(UINT64_C(18446744073709551615));
    if(c->fault) goto cleanup;
    c->span_start=39; c->span_end=40; if(!tick(c)) goto cleanup;
    r2 = div_i64(c,r0,r1,false);
    if(c->fault) goto cleanup;
    c->span_start=33; c->span_end=38; if(!tick(c)) goto cleanup;
    print_i64(c,r2);
    if(c->fault) goto cleanup;
    c->span_start=33; c->span_end=38; if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    c->span_start=0; c->span_end=0; if(!tick(c)) goto cleanup;
    goto cleanup;
cleanup: ;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); entry(&c); double elapsed=now_ns()-start;
emit_result(&c,elapsed); return c.fault ? 1 : 0; }
