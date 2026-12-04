/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    int64_t r1 = 0;
    int64_t r2 = 0;
    uint8_t r3 = 0;
    Ref r4 = {NULL,false};
    int64_t r5 = 0;
    uint8_t r6 = 0;
    Ref r7 = {NULL,false};
    int64_t r8 = 0;
    int64_t r9 = 0;
    uint8_t r10 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,57,60); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,67,68); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,70,72); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(10));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,53,56); goto cleanup; }
    MARK_SPAN(c,53,56);
    set_i64(c,r0,r1,r2);
    drop_ref(c,&r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,53,56); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,88,92); goto cleanup; }
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,84,87); goto cleanup; }
    MARK_SPAN(c,84,87);
    r5 = sum_ref(c,r4);
    drop_ref(c,&r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,78,83); goto cleanup; }
    MARK_SPAN(c,78,83);
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,78,83); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,103,106); goto cleanup; }
    put_ref(c,&r7,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,113,114); goto cleanup; }
    r8 = from_i64_bits(UINT64_C(9));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,116,117); goto cleanup; }
    r9 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,99,102); goto cleanup; }
    MARK_SPAN(c,99,102);
    set_i64(c,r7,r8,r9);
    drop_ref(c,&r7);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,99,102); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&r4,&r7,&s0},4);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    uint8_t r4 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,143,144); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,145,146); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,142,143); goto cleanup; }
    MARK_SPAN(c,142,143);
    put_ref(c,&r2,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r2.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r2.buffer->data[1]=r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,134,137); goto cleanup; }
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,159,162); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,152,158); goto cleanup; }
    uint8_t returned4 = 0;
    bool ok4 = fn0(c,depth+1,152,158,&returned4,borrow_ref(r3));
    drop_ref(c,&r3);
    if(!ok4) { trace_site(c,152,158); goto cleanup; }
    r4 = returned4;
    if(!tick(c)) { MARK_SPAN(c,152,158); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,152,158); goto cleanup; }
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
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
