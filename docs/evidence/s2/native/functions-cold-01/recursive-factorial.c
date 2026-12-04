/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, int64_t a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, int64_t a0) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    bool r2 = 0;
    int64_t r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    int64_t r6 = 0;
    int64_t r7 = 0;
    int64_t r8 = 0;
    int64_t r9 = 0;
    int64_t s0 = 0;
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,47,48); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,52,53); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,47,48); goto cleanup; }
    r2 = r0 == r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r2) goto b1; else goto b2;
b1: ;
    if(!tick(c)) { MARK_SPAN(c,70,71); goto cleanup; }
    r3 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r3;
    goto cleanup;
b2: ;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b3;
b3: ;
    if(!tick(c)) { MARK_SPAN(c,83,84); goto cleanup; }
    r4 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,92,93); goto cleanup; }
    r5 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,96,97); goto cleanup; }
    r6 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,92,93); goto cleanup; }
    MARK_SPAN(c,92,93);
    r7 = sub_i64(c,r5,r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,87,91); goto cleanup; }
    int64_t returned8 = 0;
    bool ok8 = fn0(c,depth+1,87,91,&returned8,r7);
    if(!ok8) { trace_site(c,87,91); goto cleanup; }
    r8 = returned8;
    if(!tick(c)) { MARK_SPAN(c,83,84); goto cleanup; }
    MARK_SPAN(c,83,84);
    r9 = mul_i64(c,r4,r8);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r9;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    uint8_t r2 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,125,126); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(6));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,120,124); goto cleanup; }
    int64_t returned1 = 0;
    bool ok1 = fn0(c,depth+1,120,124,&returned1,r0);
    if(!ok1) { trace_site(c,120,124); goto cleanup; }
    r1 = returned1;
    if(!tick(c)) { MARK_SPAN(c,114,119); goto cleanup; }
    MARK_SPAN(c,114,119);
    print_i64(c,r1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,114,119); goto cleanup; }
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
