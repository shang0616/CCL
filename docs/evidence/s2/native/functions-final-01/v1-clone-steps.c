/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    Ref r5 = {NULL,false};
    int64_t r6 = 0;
    uint8_t r7 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,39,40); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,42,44); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(10));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,39,40); goto cleanup; }
    MARK_SPAN(c,39,40);
    put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
    if(c->fault) goto cleanup;
    for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,34); goto cleanup; }
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,63,64); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,57,62); goto cleanup; }
    MARK_SPAN(c,57,62);
    put_ref(c,&r4,clone_ref(c,r3));
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,49,52); goto cleanup; }
    put_ref(c,&s1,move_ref(&r4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,80,81); goto cleanup; }
    put_ref(c,&r5,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,76,79); goto cleanup; }
    MARK_SPAN(c,76,79);
    r6 = sum_ref(c,r5);
    drop_ref(c,&r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,70,75); goto cleanup; }
    MARK_SPAN(c,70,75);
    print_i64(c,r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,70,75); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,70,75); goto cleanup; }
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r5,&s0,&s1},6);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
