/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, Ref a0) {
    Ref r0 = {NULL,false};
    Ref r1 = {NULL,false};
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,74,78); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,68,73); goto cleanup; }
    MARK_SPAN(c,68,73);
    put_ref(c,&r1,clone_ref(c,r0));
    drop_ref(c,&r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = move_ref(&r1);
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&r1,&s0},3);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    Ref r5 = {NULL,false};
    Ref r6 = {NULL,false};
    int64_t r7 = 0;
    int64_t r8 = 0;
    uint8_t r9 = 0;
    Ref r10 = {NULL,false};
    int64_t r11 = 0;
    uint8_t r12 = 0;
    Ref r13 = {NULL,false};
    int64_t r14 = 0;
    uint8_t r15 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,104,105); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,106,107); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,108,109); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,103,104); goto cleanup; }
    MARK_SPAN(c,103,104);
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,95,98); goto cleanup; }
    put_ref(c,&s0,move_ref(&r3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,128,129); goto cleanup; }
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,123,127); goto cleanup; }
    Ref returned5 = {NULL,false};
    bool ok5 = fn0(c,depth+1,123,127,&returned5,borrow_ref(r4));
    drop_ref(c,&r4);
    if(!ok5) { trace_site(c,123,127); goto cleanup; }
    put_ref(c,&r5,returned5);
    if(!tick(c)) { MARK_SPAN(c,115,118); goto cleanup; }
    put_ref(c,&s1,move_ref(&r5));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,139,142); goto cleanup; }
    put_ref(c,&r6,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,146,147); goto cleanup; }
    r7 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,149,151); goto cleanup; }
    r8 = from_i64_bits(UINT64_C(10));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,135,138); goto cleanup; }
    MARK_SPAN(c,135,138);
    set_i64(c,r6,r7,r8);
    drop_ref(c,&r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,135,138); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,167,168); goto cleanup; }
    put_ref(c,&r10,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,163,166); goto cleanup; }
    MARK_SPAN(c,163,166);
    r11 = sum_ref(c,r10);
    drop_ref(c,&r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,157,162); goto cleanup; }
    MARK_SPAN(c,157,162);
    print_i64(c,r11);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,157,162); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,185,186); goto cleanup; }
    put_ref(c,&r13,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,181,184); goto cleanup; }
    MARK_SPAN(c,181,184);
    r14 = sum_ref(c,r13);
    drop_ref(c,&r13);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
    MARK_SPAN(c,175,180);
    print_i64(c,r14);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r4,&r5,&r6,&r10,&r13,&s0,&s1},8);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
