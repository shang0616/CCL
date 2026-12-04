/* AUTOMATIC Core IR subset lowering; runtime helpers are handwritten. */
#include "runtime.h"
static void entry(Context *c) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    Ref r5 = {NULL,false};
    int64_t r6 = 0;
    uint8_t r7 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    goto b0;
b0: ;
    c->span_start=41; c->span_end=42; if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    c->span_start=44; c->span_end=46; if(!tick(c)) goto cleanup;
    r1 = from_i64_bits(UINT64_C(10));
    if(c->fault) goto cleanup;
    c->span_start=41; c->span_end=42; if(!tick(c)) goto cleanup;
    put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
    if(c->fault) goto cleanup;
    for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
    if(c->fault) goto cleanup;
    c->span_start=33; c->span_end=36; if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    c->span_start=66; c->span_end=67; if(!tick(c)) goto cleanup;
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    c->span_start=60; c->span_end=65; if(!tick(c)) goto cleanup;
    put_ref(c,&r4,clone_ref(c,r3));
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    c->span_start=52; c->span_end=55; if(!tick(c)) goto cleanup;
    put_ref(c,&s1,move_ref(&r4));
    if(c->fault) goto cleanup;
    c->span_start=84; c->span_end=85; if(!tick(c)) goto cleanup;
    put_ref(c,&r5,borrow_ref(s1));
    if(c->fault) goto cleanup;
    c->span_start=80; c->span_end=83; if(!tick(c)) goto cleanup;
    r6 = sum_ref(c,r5);
    drop_ref(c,&r5);
    if(c->fault) goto cleanup;
    c->span_start=74; c->span_end=79; if(!tick(c)) goto cleanup;
    print_i64(c,r6);
    if(c->fault) goto cleanup;
    c->span_start=74; c->span_end=79; if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    c->span_start=74; c->span_end=79; if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    c->span_start=0; c->span_end=0; if(!tick(c)) goto cleanup;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r5,&s0,&s1},6);
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); entry(&c); double elapsed=now_ns()-start;
emit_result(&c,elapsed); return c.fault ? 1 : 0; }
