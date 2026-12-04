/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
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
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    Ref r1 = {NULL,false};
    int64_t r2 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,138,142); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,133,137); goto cleanup; }
    Ref returned1 = {NULL,false};
    bool ok1 = fn0(c,depth+1,133,137,&returned1,borrow_ref(r0));
    drop_ref(c,&r0);
    if(!ok1) { trace_site(c,133,137); goto cleanup; }
    put_ref(c,&r1,returned1);
    if(!tick(c)) { MARK_SPAN(c,129,132); goto cleanup; }
    MARK_SPAN(c,129,132);
    r2 = sum_ref(c,r1);
    drop_ref(c,&r1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r2;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&r1,&s0},3);
    return !c->fault;
}
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    int64_t r5 = 0;
    uint8_t r6 = 0;
    Ref r7 = {NULL,false};
    int64_t r8 = 0;
    uint8_t r9 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,169,170); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,171,172); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,173,174); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(6));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,168,169); goto cleanup; }
    MARK_SPAN(c,168,169);
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,160,163); goto cleanup; }
    put_ref(c,&s0,move_ref(&r3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,195,196); goto cleanup; }
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,186,194); goto cleanup; }
    int64_t returned5 = 0;
    bool ok5 = fn1(c,depth+1,186,194,&returned5,borrow_ref(r4));
    drop_ref(c,&r4);
    if(!ok5) { trace_site(c,186,194); goto cleanup; }
    r5 = returned5;
    if(!tick(c)) { MARK_SPAN(c,180,185); goto cleanup; }
    MARK_SPAN(c,180,185);
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,180,185); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,213,214); goto cleanup; }
    put_ref(c,&r7,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,209,212); goto cleanup; }
    MARK_SPAN(c,209,212);
    r8 = sum_ref(c,r7);
    drop_ref(c,&r7);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,203,208); goto cleanup; }
    MARK_SPAN(c,203,208);
    print_i64(c,r8);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,203,208); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,203,208); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r4,&r7,&s0},4);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
