/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, double *result, double a0, double a1);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, double *result, double a0, double a1);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, double *result, double a0, double a1) {
    double r0 = 0;
    double r1 = 0;
    double r2 = 0;
    double s0 = 0;
    double s1 = 0;
    s0=a0;
    s1=a1;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,63,64); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,67,68); goto cleanup; }
    r1 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,63,64); goto cleanup; }
    r2 = r0 * r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r2;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, double *result, double a0, double a1) {
    double r0 = 0;
    double r1 = 0;
    double r2 = 0;
    double s0 = 0;
    double s1 = 0;
    s0=a0;
    s1=a1;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,118,119); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,122,123); goto cleanup; }
    r1 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,118,119); goto cleanup; }
    r2 = r0 - r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r2;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    double r0 = 0;
    double r1 = 0;
    double r2 = 0;
    double r3 = 0;
    double r4 = 0;
    double r5 = 0;
    bool r6 = 0;
    uint8_t r7 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,165,183); goto cleanup; }
    r0 = from_f64_bits(UINT64_C(4607182418833571840));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,185,203); goto cleanup; }
    r1 = from_f64_bits(UINT64_C(4607182418732908544));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,156,164); goto cleanup; }
    double returned2 = 0;
    bool ok2 = fn0(c,depth+1,156,164,&returned2,r0,r1);
    if(!ok2) { trace_site(c,156,164); goto cleanup; }
    r2 = returned2;
    if(!tick(c)) { MARK_SPAN(c,206,209); goto cleanup; }
    r3 = from_f64_bits(UINT64_C(4607182418800017408));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,145,155); goto cleanup; }
    double returned4 = 0;
    bool ok4 = fn1(c,depth+1,145,155,&returned4,r2,r3);
    if(!ok4) { trace_site(c,145,155); goto cleanup; }
    r4 = returned4;
    if(!tick(c)) { MARK_SPAN(c,214,217); goto cleanup; }
    r5 = from_f64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,145,155); goto cleanup; }
    r6 = r4 == r5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,139,144); goto cleanup; }
    MARK_SPAN(c,139,144);
    print_bool(c,r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,139,144); goto cleanup; }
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
