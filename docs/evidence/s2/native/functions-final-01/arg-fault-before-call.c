/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0, int64_t a1);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0, int64_t a1) {
    int64_t r0 = 0;
    uint8_t r1 = 0;
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    Ref s0 = {NULL,false};
    int64_t s1 = 0;
    s0=a0;
    s1=a1;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,64,66); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(99));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,58,63); goto cleanup; }
    MARK_SPAN(c,58,63);
    print_i64(c,r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,58,63); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,84); goto cleanup; }
    put_ref(c,&r2,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,79,82); goto cleanup; }
    MARK_SPAN(c,79,82);
    r3 = sum_ref(c,r2);
    drop_ref(c,&r2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,88,89); goto cleanup; }
    r4 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,79,82); goto cleanup; }
    MARK_SPAN(c,79,82);
    r5 = add_i64(c,r3,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r5;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&s0},2);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,119,120); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,123,124); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,119,120); goto cleanup; }
    MARK_SPAN(c,119,120);
    r2 = div_i64(c,r0,r1,false);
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
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    uint8_t r5 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,151,152); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,153,154); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,150,151); goto cleanup; }
    MARK_SPAN(c,150,151);
    put_ref(c,&r2,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r2.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r2.buffer->data[1]=r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,157,161); goto cleanup; }
    int64_t returned3 = 0;
    bool ok3 = fn1(c,depth+1,157,161,&returned3);
    if(!ok3) { trace_site(c,157,161); goto cleanup; }
    r3 = returned3;
    if(!tick(c)) { MARK_SPAN(c,146,149); goto cleanup; }
    int64_t returned4 = 0;
    bool ok4 = fn0(c,depth+1,146,149,&returned4,borrow_ref(r2),r3);
    drop_ref(c,&r2);
    if(!ok4) { trace_site(c,146,149); goto cleanup; }
    r4 = returned4;
    if(!tick(c)) { MARK_SPAN(c,140,145); goto cleanup; }
    MARK_SPAN(c,140,145);
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,140,145); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2},1);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
