/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, bool *result, int64_t a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, bool *result, int64_t a0);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, bool *result, int64_t a0) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    bool r2 = 0;
    bool r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    int64_t r6 = 0;
    bool r7 = 0;
    int64_t s0 = 0;
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,48,49); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,53,54); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,48,49); goto cleanup; }
    r2 = r0 == r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r2) goto b1; else goto b2;
b1: ;
    if(!tick(c)) { MARK_SPAN(c,71,75); goto cleanup; }
    r3 = true;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r3;
    goto cleanup;
b2: ;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b3;
b3: ;
    if(!tick(c)) { MARK_SPAN(c,91,92); goto cleanup; }
    r4 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,95,96); goto cleanup; }
    r5 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,91,92); goto cleanup; }
    MARK_SPAN(c,91,92);
    r6 = sub_i64(c,r4,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,87,90); goto cleanup; }
    bool returned7 = 0;
    bool ok7 = fn1(c,depth+1,87,90,&returned7,r6);
    if(!ok7) { trace_site(c,87,90); goto cleanup; }
    r7 = returned7;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r7;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, bool *result, int64_t a0) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    bool r2 = 0;
    bool r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    int64_t r6 = 0;
    bool r7 = 0;
    int64_t s0 = 0;
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,129,130); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,134,135); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,129,130); goto cleanup; }
    r2 = r0 == r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r2) goto b1; else goto b2;
b1: ;
    if(!tick(c)) { MARK_SPAN(c,152,157); goto cleanup; }
    r3 = false;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r3;
    goto cleanup;
b2: ;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b3;
b3: ;
    if(!tick(c)) { MARK_SPAN(c,174,175); goto cleanup; }
    r4 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,178,179); goto cleanup; }
    r5 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,174,175); goto cleanup; }
    MARK_SPAN(c,174,175);
    r6 = sub_i64(c,r4,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,169,173); goto cleanup; }
    bool returned7 = 0;
    bool ok7 = fn0(c,depth+1,169,173,&returned7,r6);
    if(!ok7) { trace_site(c,169,173); goto cleanup; }
    r7 = returned7;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r7;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    bool r1 = 0;
    uint8_t r2 = 0;
    int64_t r3 = 0;
    bool r4 = 0;
    uint8_t r5 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,207,208); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(6));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,202,206); goto cleanup; }
    bool returned1 = 0;
    bool ok1 = fn0(c,depth+1,202,206,&returned1,r0);
    if(!ok1) { trace_site(c,202,206); goto cleanup; }
    r1 = returned1;
    if(!tick(c)) { MARK_SPAN(c,196,201); goto cleanup; }
    MARK_SPAN(c,196,201);
    print_bool(c,r1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,196,201); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,225,226); goto cleanup; }
    r3 = from_i64_bits(UINT64_C(6));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,221,224); goto cleanup; }
    bool returned4 = 0;
    bool ok4 = fn1(c,depth+1,221,224,&returned4,r3);
    if(!ok4) { trace_site(c,221,224); goto cleanup; }
    r4 = returned4;
    if(!tick(c)) { MARK_SPAN(c,215,220); goto cleanup; }
    MARK_SPAN(c,215,220);
    print_bool(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,220); goto cleanup; }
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
