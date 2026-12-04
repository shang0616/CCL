/* AUTOMATIC Core IR subset lowering; runtime helpers are handwritten. */
#include "runtime.h"
static void entry(Context *c) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    int64_t r2 = 0;
    uint8_t r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    int64_t r6 = 0;
    uint8_t r7 = 0;
    Ref s0 = {NULL,false};
    goto b0;
b0: ;
    c->span_start=42; c->span_end=43; if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    c->span_start=41; c->span_end=42; if(!tick(c)) goto cleanup;
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    c->span_start=33; c->span_end=36; if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r1));
    if(c->fault) goto cleanup;
    c->span_start=56; c->span_end=57; if(!tick(c)) goto cleanup;
    r2 = from_i64_bits(UINT64_C(7));
    if(c->fault) goto cleanup;
    c->span_start=50; c->span_end=55; if(!tick(c)) goto cleanup;
    print_i64(c,r2);
    if(c->fault) goto cleanup;
    c->span_start=50; c->span_end=55; if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    c->span_start=70; c->span_end=89; if(!tick(c)) goto cleanup;
    r4 = from_i64_bits(UINT64_C(9223372036854775807));
    if(c->fault) goto cleanup;
    c->span_start=92; c->span_end=93; if(!tick(c)) goto cleanup;
    r5 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    c->span_start=70; c->span_end=89; if(!tick(c)) goto cleanup;
    r6 = add_i64(c,r4,r5);
    if(c->fault) goto cleanup;
    c->span_start=64; c->span_end=69; if(!tick(c)) goto cleanup;
    print_i64(c,r6);
    if(c->fault) goto cleanup;
    c->span_start=64; c->span_end=69; if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    c->span_start=64; c->span_end=69; if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    c->span_start=0; c->span_end=0; if(!tick(c)) goto cleanup;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&s0},2);
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); entry(&c); double elapsed=now_ns()-start;
emit_result(&c,elapsed); return c.fault ? 1 : 0; }
