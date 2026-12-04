/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, int64_t a0, int64_t a1);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    uint8_t r3 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,41,42); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,44,45); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,37,40); goto cleanup; }
    int64_t returned2 = 0;
    bool ok2 = fn1(c,depth+1,37,40,&returned2,r0,r1);
    if(!ok2) { trace_site(c,37,40); goto cleanup; }
    r2 = returned2;
    if(!tick(c)) { MARK_SPAN(c,31,36); goto cleanup; }
    MARK_SPAN(c,31,36);
    print_i64(c,r2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,36); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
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
    if(!tick(c)) { MARK_SPAN(c,90,91); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,94,95); goto cleanup; }
    r1 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,90,91); goto cleanup; }
    MARK_SPAN(c,90,91);
    r2 = add_i64(c,r0,r1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r2;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
