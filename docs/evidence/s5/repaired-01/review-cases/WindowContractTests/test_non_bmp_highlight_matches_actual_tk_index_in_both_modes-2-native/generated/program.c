/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    uint8_t r5 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,43,44); if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,42,43); if(!tick(c)) goto cleanup;
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,31,34); if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,56,60); if(!tick(c)) goto cleanup;
    put_ref(c,&r2,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,61,62); if(!tick(c)) goto cleanup;
    r3 = from_i64_bits(UINT64_C(9));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,56,60); if(!tick(c)) goto cleanup;
    r4 = get_i64(c,r2,r3);
    drop_ref(c,&r2);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,50,55); if(!tick(c)) goto cleanup;
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,50,55); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,50,55); if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&s0},3);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
