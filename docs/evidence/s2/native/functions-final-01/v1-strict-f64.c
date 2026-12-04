/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    double r0 = 0;
    double r1 = 0;
    double r2 = 0;
    double r3 = 0;
    double r4 = 0;
    double r5 = 0;
    double r6 = 0;
    bool r7 = 0;
    uint8_t r8 = 0;
    double r9 = 0;
    double r10 = 0;
    double r11 = 0;
    double r12 = 0;
    double r13 = 0;
    double r14 = 0;
    double r15 = 0;
    double r16 = 0;
    double r17 = 0;
    bool r18 = 0;
    uint8_t r19 = 0;
    double r20 = 0;
    double r21 = 0;
    double r22 = 0;
    double r23 = 0;
    double r24 = 0;
    bool r25 = 0;
    uint8_t r26 = 0;
    double r27 = 0;
    double r28 = 0;
    double r29 = 0;
    double r30 = 0;
    bool r31 = 0;
    uint8_t r32 = 0;
    double s0 = 0;
    double s1 = 0;
    double s2 = 0;
    double s3 = 0;
    double s4 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,39,43); goto cleanup; }
    r0 = from_f64_bits(UINT64_C(4846369599423283200));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,46,49); goto cleanup; }
    r1 = from_f64_bits(UINT64_C(4607182418800017408));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,39,43); goto cleanup; }
    r2 = r0 + r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,34); goto cleanup; }
    s0=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,60,61); goto cleanup; }
    r3 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,64,68); goto cleanup; }
    r4 = from_f64_bits(UINT64_C(4846369599423283200));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,60,61); goto cleanup; }
    r5 = r3 - r4;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,72,75); goto cleanup; }
    r6 = from_f64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,60,61); goto cleanup; }
    r7 = r5 == r6;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,54,59); goto cleanup; }
    MARK_SPAN(c,54,59);
    print_bool(c,r7);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,54,59); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,89,107); goto cleanup; }
    r9 = from_f64_bits(UINT64_C(4607182418833571840));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,81,84); goto cleanup; }
    s1=r9;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,120,138); goto cleanup; }
    r10 = from_f64_bits(UINT64_C(4607182418732908544));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,112,115); goto cleanup; }
    s2=r10;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,157,158); goto cleanup; }
    r11 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,161,162); goto cleanup; }
    r12 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,157,158); goto cleanup; }
    r13 = r11 * r12;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,143,146); goto cleanup; }
    s3=r13;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,173,180); goto cleanup; }
    r14 = s3;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,183,186); goto cleanup; }
    r15 = from_f64_bits(UINT64_C(4607182418800017408));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,173,180); goto cleanup; }
    r16 = r14 - r15;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,190,193); goto cleanup; }
    r17 = from_f64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,173,180); goto cleanup; }
    r18 = r16 == r17;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,167,172); goto cleanup; }
    MARK_SPAN(c,167,172);
    print_bool(c,r18);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,167,172); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,209,212); goto cleanup; }
    r20 = from_f64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,218); goto cleanup; }
    r21 = from_f64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,209,212); goto cleanup; }
    r22 = r20 / r21;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,199,202); goto cleanup; }
    s4=r22;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    r23 = s4;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,236,239); goto cleanup; }
    r24 = s4;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    r25 = r23 != r24;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,223,228); goto cleanup; }
    MARK_SPAN(c,223,228);
    print_bool(c,r25);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,223,228); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,251,254); goto cleanup; }
    r27 = from_f64_bits(UINT64_C(4607182418800017408));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,257,258); goto cleanup; }
    r28 = from_f64_bits(UINT64_C(9223372036854775808));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,251,254); goto cleanup; }
    r29 = r27 / r28;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,264,267); goto cleanup; }
    r30 = from_f64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,251,254); goto cleanup; }
    r31 = r29 < r30;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,245,250); goto cleanup; }
    MARK_SPAN(c,245,250);
    print_bool(c,r31);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,245,250); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,245,250); goto cleanup; }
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
