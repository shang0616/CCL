/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    Ref r5 = {NULL,false};
    int64_t r6 = 0;
    int64_t r7 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,68,69); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(7));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,70,71); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(8));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,67,68); goto cleanup; }
    MARK_SPAN(c,67,68);
    put_ref(c,&r2,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r2.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r2.buffer->data[1]=r1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,55,58); goto cleanup; }
    put_ref(c,&s1,move_ref(&r2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,88,92); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,84,87); goto cleanup; }
    MARK_SPAN(c,84,87);
    r4 = sum_ref(c,r3);
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,100,105); goto cleanup; }
    put_ref(c,&r5,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,96,99); goto cleanup; }
    MARK_SPAN(c,96,99);
    r6 = sum_ref(c,r5);
    drop_ref(c,&r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,84,87); goto cleanup; }
    MARK_SPAN(c,84,87);
    r7 = add_i64(c,r4,r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r7;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&r5,&s0,&s1},5);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    int64_t r1 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,160,164); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,154,159); goto cleanup; }
    int64_t returned1 = 0;
    bool ok1 = fn0(c,depth+1,154,159,&returned1,borrow_ref(r0));
    drop_ref(c,&r0);
    if(!ok1) { trace_site(c,154,159); goto cleanup; }
    r1 = returned1;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r1;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&s0},2);
    return !c->fault;
}
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    int64_t r2 = 0;
    uint8_t r3 = 0;
    Ref r4 = {NULL,false};
    int64_t r5 = 0;
    uint8_t r6 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,190,209); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(9223372036854775807));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,189,190); goto cleanup; }
    MARK_SPAN(c,189,190);
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,181,184); goto cleanup; }
    put_ref(c,&s0,move_ref(&r1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,221,222); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(9));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,220); goto cleanup; }
    MARK_SPAN(c,215,220);
    print_i64(c,r2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,220); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,241,242); goto cleanup; }
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,234,240); goto cleanup; }
    int64_t returned5 = 0;
    bool ok5 = fn1(c,depth+1,234,240,&returned5,borrow_ref(r4));
    drop_ref(c,&r4);
    if(!ok5) { trace_site(c,234,240); goto cleanup; }
    r5 = returned5;
    if(!tick(c)) { MARK_SPAN(c,228,233); goto cleanup; }
    MARK_SPAN(c,228,233);
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,228,233); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,228,233); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r4,&s0},3);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
