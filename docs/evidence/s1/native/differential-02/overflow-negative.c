/* AUTOMATIC Core IR subset lowering; runtime helpers are handwritten. */
#include "runtime.h"
static void entry(Context *c) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    uint8_t r3 = 0;
    int64_t s0 = 0;
    goto b0;
b0: ;
    c->span_start=41; c->span_end=42; if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(9223372036854775808));
    if(c->fault) goto cleanup;
    c->span_start=33; c->span_end=36; if(!tick(c)) goto cleanup;
    s0=r0;
    if(c->fault) goto cleanup;
    c->span_start=74; c->span_end=75; if(!tick(c)) goto cleanup;
    r1 = s0;
    if(c->fault) goto cleanup;
    c->span_start=73; c->span_end=74; if(!tick(c)) goto cleanup;
    r2 = sub_i64(c,0,r1);
    if(c->fault) goto cleanup;
    c->span_start=67; c->span_end=72; if(!tick(c)) goto cleanup;
    print_i64(c,r2);
    if(c->fault) goto cleanup;
    c->span_start=67; c->span_end=72; if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    c->span_start=67; c->span_end=72; if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    c->span_start=0; c->span_end=0; if(!tick(c)) goto cleanup;
    goto cleanup;
cleanup: ;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); entry(&c); double elapsed=now_ns()-start;
emit_result(&c,elapsed); return c.fault ? 1 : 0; }
