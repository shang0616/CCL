/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, int64_t a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, int64_t a0, int64_t a1);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, int64_t a0) {
    int64_t r0 = 0;
    uint8_t r1 = 0;
    int64_t r2 = 0;
    int64_t s0 = 0;
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,50,51); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,44,49); goto cleanup; }
    MARK_SPAN(c,44,49);
    print_i64(c,r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,44,49); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,64,65); goto cleanup; }
    r2 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r2;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, int64_t a0, int64_t a1) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    int64_t s0 = 0;
    int64_t s1 = 0;
    s0=a0;
    s1=a1;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,112,113); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,116,117); goto cleanup; }
    r1 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,112,113); goto cleanup; }
    MARK_SPAN(c,112,113);
    r2 = add_i64(c,r0,r1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r2;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    int64_t r3 = 0;
    int64_t r4 = 0;
    uint8_t r5 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,152,153); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,147,151); goto cleanup; }
    int64_t returned1 = 0;
    bool ok1 = fn0(c,depth+1,147,151,&returned1,r0);
    if(!ok1) { trace_site(c,147,151); goto cleanup; }
    r1 = returned1;
    if(!tick(c)) { MARK_SPAN(c,161,162); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,156,160); goto cleanup; }
    int64_t returned3 = 0;
    bool ok3 = fn0(c,depth+1,156,160,&returned3,r2);
    if(!ok3) { trace_site(c,156,160); goto cleanup; }
    r3 = returned3;
    if(!tick(c)) { MARK_SPAN(c,139,146); goto cleanup; }
    int64_t returned4 = 0;
    bool ok4 = fn1(c,depth+1,139,146,&returned4,r1,r3);
    if(!ok4) { trace_site(c,139,146); goto cleanup; }
    r4 = returned4;
    if(!tick(c)) { MARK_SPAN(c,133,138); goto cleanup; }
    MARK_SPAN(c,133,138);
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,133,138); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
