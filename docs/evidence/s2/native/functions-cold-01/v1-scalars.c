/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    uint8_t r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    int64_t r6 = 0;
    uint8_t r7 = 0;
    int64_t r8 = 0;
    int64_t r9 = 0;
    int64_t r10 = 0;
    uint8_t r11 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,37,38); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(7));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,41,42); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(6));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,37,38); goto cleanup; }
    MARK_SPAN(c,37,38);
    r2 = mul_i64(c,r0,r1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,36); goto cleanup; }
    MARK_SPAN(c,31,36);
    print_i64(c,r2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,36); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,54,55); goto cleanup; }
    r4 = from_i64_bits(UINT64_C(18446744073709551609));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,59,60); goto cleanup; }
    r5 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,54,55); goto cleanup; }
    MARK_SPAN(c,54,55);
    r6 = div_i64(c,r4,r5,false);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,48,53); goto cleanup; }
    MARK_SPAN(c,48,53);
    print_i64(c,r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,48,53); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,72,73); goto cleanup; }
    r8 = from_i64_bits(UINT64_C(18446744073709551609));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,77,78); goto cleanup; }
    r9 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,72,73); goto cleanup; }
    MARK_SPAN(c,72,73);
    r10 = div_i64(c,r8,r9,true);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,66,71); goto cleanup; }
    MARK_SPAN(c,66,71);
    print_i64(c,r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,66,71); goto cleanup; }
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
