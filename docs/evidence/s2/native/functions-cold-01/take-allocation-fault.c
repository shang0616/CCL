/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, Ref a0) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,79,80); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(7));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,78,79); goto cleanup; }
    MARK_SPAN(c,78,79);
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,66,69); goto cleanup; }
    put_ref(c,&s1,move_ref(&r1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,99,103); goto cleanup; }
    put_ref(c,&r2,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,93,98); goto cleanup; }
    MARK_SPAN(c,93,98);
    put_ref(c,&r3,clone_ref(c,r2));
    drop_ref(c,&r2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = move_ref(&r3);
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&r3,&s0,&s1},5);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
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
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,129,130); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,131,132); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,128,129); goto cleanup; }
    MARK_SPAN(c,128,129);
    put_ref(c,&r2,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r2.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r2.buffer->data[1]=r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,120,123); goto cleanup; }
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,151,155); goto cleanup; }
    put_ref(c,&r3,move_ref(&s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,146,150); goto cleanup; }
    Ref returned4 = {NULL,false};
    bool ok4 = fn0(c,depth+1,146,150,&returned4,move_ref(&r3));
    drop_ref(c,&r3);
    if(!ok4) { trace_site(c,146,150); goto cleanup; }
    put_ref(c,&r4,returned4);
    if(!tick(c)) { MARK_SPAN(c,138,141); goto cleanup; }
    put_ref(c,&s1,move_ref(&r4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,173,174); goto cleanup; }
    put_ref(c,&r5,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,169,172); goto cleanup; }
    MARK_SPAN(c,169,172);
    r6 = sum_ref(c,r5);
    drop_ref(c,&r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,163,168); goto cleanup; }
    MARK_SPAN(c,163,168);
    print_i64(c,r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,163,168); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,163,168); goto cleanup; }
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r5,&s0,&s1},6);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
