/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    uint8_t r5 = 0;
    Ref r6 = {NULL,false};
    int64_t r7 = 0;
    uint8_t r8 = 0;
    Ref r9 = {NULL,false};
    int64_t r10 = 0;
    uint8_t r11 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,39,40); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(18446744073709551614));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,43,44); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(3));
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
    if(!tick(c)) { MARK_SPAN(c,59,60); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,55,58); goto cleanup; }
    MARK_SPAN(c,55,58);
    r4 = sum_ref(c,r3);
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,49,54); goto cleanup; }
    MARK_SPAN(c,49,54);
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,49,54); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,77,78); goto cleanup; }
    put_ref(c,&r6,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,73,76); goto cleanup; }
    MARK_SPAN(c,73,76);
    r7 = sum_ref(c,r6);
    drop_ref(c,&r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,67,72); goto cleanup; }
    MARK_SPAN(c,67,72);
    print_i64(c,r7);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,67,72); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,95,96); goto cleanup; }
    put_ref(c,&r9,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,91,94); goto cleanup; }
    r10 = (int64_t)r9.buffer->len;
    drop_ref(c,&r9);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,90); goto cleanup; }
    MARK_SPAN(c,85,90);
    print_i64(c,r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,90); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,90); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&r6,&r9,&s0},5);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
