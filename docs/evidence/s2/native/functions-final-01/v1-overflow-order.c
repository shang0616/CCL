/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    int64_t r3 = 0;
    int64_t r4 = 0;
    uint8_t r5 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,37,56); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(9223372036854775807));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,59,60); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,37,56); goto cleanup; }
    MARK_SPAN(c,37,56);
    r2 = add_i64(c,r0,r1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,63,64); goto cleanup; }
    r3 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,37,56); goto cleanup; }
    MARK_SPAN(c,37,56);
    r4 = sub_i64(c,r2,r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,36); goto cleanup; }
    MARK_SPAN(c,31,36);
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,36); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
