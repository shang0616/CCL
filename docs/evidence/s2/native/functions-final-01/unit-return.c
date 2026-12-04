/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, int64_t a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, int64_t a0) {
    int64_t r0 = 0;
    uint8_t r1 = 0;
    int64_t s0 = 0;
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,43,44); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,37,42); goto cleanup; }
    MARK_SPAN(c,37,42);
    print_i64(c,r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,37,42); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    uint8_t r1 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,77,78); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(8));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,72,76); goto cleanup; }
    uint8_t returned1 = 0;
    bool ok1 = fn0(c,depth+1,72,76,&returned1,r0);
    if(!ok1) { trace_site(c,72,76); goto cleanup; }
    r1 = returned1;
    if(!tick(c)) { MARK_SPAN(c,72,76); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
