/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,104,110); if(!tick(c)) goto cleanup;
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,97,103); if(!tick(c)) goto cleanup;
    put_ref(c,&r1,clone_ref(c,r0));
    drop_ref(c,&r0);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,78,81); if(!tick(c)) goto cleanup;
    put_ref(c,&s1,move_ref(&r1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,130,142); if(!tick(c)) goto cleanup;
    put_ref(c,&r2,borrow_ref(s1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,123,129); if(!tick(c)) goto cleanup;
    r3 = sum_ref(c,r2);
    drop_ref(c,&r2);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,146,147); if(!tick(c)) goto cleanup;
    r4 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,123,129); if(!tick(c)) goto cleanup;
    r5 = div_i64(c,r3,r4,false);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = r5;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&r1,&r2,&s0,&s1},5);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    int64_t r1 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,228,234); if(!tick(c)) goto cleanup;
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,215,227); if(!tick(c)) goto cleanup;
    int64_t returned1 = 0;
    bool ok1 = fn0(c,depth+1,215,227,&returned1,borrow_ref(r0));
    drop_ref(c,&r0);
    if(!ok1) { trace_site(c,215,227); goto cleanup; }
    r1 = returned1;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = r1;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&s0},2);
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
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,275,276); if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,278,279); if(!tick(c)) goto cleanup;
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,281,282); if(!tick(c)) goto cleanup;
    r2 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,274,275); if(!tick(c)) goto cleanup;
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,261,264); if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r3));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,308,314); if(!tick(c)) goto cleanup;
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,295,307); if(!tick(c)) goto cleanup;
    int64_t returned5 = 0;
    bool ok5 = fn1(c,depth+1,295,307,&returned5,borrow_ref(r4));
    drop_ref(c,&r4);
    if(!ok5) { trace_site(c,295,307); goto cleanup; }
    r5 = returned5;
    MARK_SPAN(c,288,294); if(!tick(c)) goto cleanup;
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,288,294); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,288,294); if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r4,&s0},3);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
