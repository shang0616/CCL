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
    int64_t r7 = 0;
    uint8_t r8 = 0;
    Ref r9 = {NULL,false};
    int64_t r10 = 0;
    uint8_t r11 = 0;
    Ref r12 = {NULL,false};
    int64_t r13 = 0;
    uint8_t r14 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,39,40); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,42,46); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(1000));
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
    if(!tick(c)) { MARK_SPAN(c,65,66); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,59,64); goto cleanup; }
    MARK_SPAN(c,59,64);
    put_ref(c,&r4,clone_ref(c,r3));
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,51,54); goto cleanup; }
    put_ref(c,&s1,move_ref(&r4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,76,79); goto cleanup; }
    put_ref(c,&r5,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,84); goto cleanup; }
    r6 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,86,87); goto cleanup; }
    r7 = from_i64_bits(UINT64_C(9));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,72,75); goto cleanup; }
    MARK_SPAN(c,72,75);
    set_i64(c,r5,r6,r7);
    drop_ref(c,&r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,72,75); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,103,104); goto cleanup; }
    put_ref(c,&r9,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,99,102); goto cleanup; }
    MARK_SPAN(c,99,102);
    r10 = sum_ref(c,r9);
    drop_ref(c,&r9);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,93,98); goto cleanup; }
    MARK_SPAN(c,93,98);
    print_i64(c,r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,93,98); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,121,122); goto cleanup; }
    put_ref(c,&r12,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,117,120); goto cleanup; }
    MARK_SPAN(c,117,120);
    r13 = sum_ref(c,r12);
    drop_ref(c,&r12);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,111,116); goto cleanup; }
    MARK_SPAN(c,111,116);
    print_i64(c,r13);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,111,116); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,111,116); goto cleanup; }
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r5,&r9,&r12,&s0,&s1},8);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
