/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,67,68); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(8));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,66,67); goto cleanup; }
    MARK_SPAN(c,66,67);
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,54,57); goto cleanup; }
    put_ref(c,&s1,move_ref(&r1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,81,85); goto cleanup; }
    put_ref(c,&r2,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,86,87); goto cleanup; }
    r3 = from_i64_bits(UINT64_C(9));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,81,85); goto cleanup; }
    MARK_SPAN(c,81,85);
    r4 = get_i64(c,r2,r3);
    drop_ref(c,&r2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r4;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&s0,&s1},4);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    uint8_t r5 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,116,117); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,118,119); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,120,121); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,115,116); goto cleanup; }
    MARK_SPAN(c,115,116);
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,110,114); goto cleanup; }
    int64_t returned4 = 0;
    bool ok4 = fn0(c,depth+1,110,114,&returned4,borrow_ref(r3));
    drop_ref(c,&r3);
    if(!ok4) { trace_site(c,110,114); goto cleanup; }
    r4 = returned4;
    if(!tick(c)) { MARK_SPAN(c,104,109); goto cleanup; }
    MARK_SPAN(c,104,109);
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,104,109); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3},1);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
