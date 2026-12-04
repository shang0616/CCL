/* AUTOMATIC Core IR subset lowering; runtime helpers are handwritten. */
#include "runtime.h"
static void entry(Context *c) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    int64_t r5 = 0;
    uint8_t r6 = 0;
    Ref s0 = {NULL,false};
    goto b0;
b0: ;
    c->span_start=42; c->span_end=43; if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    c->span_start=45; c->span_end=46; if(!tick(c)) goto cleanup;
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    c->span_start=41; c->span_end=42; if(!tick(c)) goto cleanup;
    put_ref(c,&r2,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r2.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r2.buffer->data[1]=r1;
    if(c->fault) goto cleanup;
    c->span_start=33; c->span_end=36; if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    c->span_start=59; c->span_end=60; if(!tick(c)) goto cleanup;
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    c->span_start=61; c->span_end=62; if(!tick(c)) goto cleanup;
    r4 = from_i64_bits(UINT64_C(18446744073709551615));
    if(c->fault) goto cleanup;
    c->span_start=59; c->span_end=60; if(!tick(c)) goto cleanup;
    r5 = get_i64(c,r3,r4);
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    c->span_start=53; c->span_end=58; if(!tick(c)) goto cleanup;
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    c->span_start=53; c->span_end=58; if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    c->span_start=53; c->span_end=58; if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    c->span_start=0; c->span_end=0; if(!tick(c)) goto cleanup;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&s0},3);
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); entry(&c); double elapsed=now_ns()-start;
emit_result(&c,elapsed); return c.fault ? 1 : 0; }
