/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    int64_t r5 = 0;
    uint8_t r6 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,40,41); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,43,44); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,39,40); goto cleanup; }
    MARK_SPAN(c,39,40);
    put_ref(c,&r2,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r2.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r2.buffer->data[1]=r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,34); goto cleanup; }
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,56,57); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,58,59); goto cleanup; }
    r4 = from_i64_bits(UINT64_C(18446744073709551615));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,56,57); goto cleanup; }
    MARK_SPAN(c,56,57);
    r5 = get_i64(c,r3,r4);
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,50,55); goto cleanup; }
    MARK_SPAN(c,50,55);
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,50,55); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,50,55); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&s0},3);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
