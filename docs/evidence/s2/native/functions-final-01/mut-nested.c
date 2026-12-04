/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, Ref a0);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    int64_t r1 = 0;
    int64_t r2 = 0;
    uint8_t r3 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,56,59); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,66,67); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,69,71); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(10));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,52,55); goto cleanup; }
    MARK_SPAN(c,52,55);
    set_i64(c,r0,r1,r2);
    drop_ref(c,&r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,52,55); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&s0},2);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    uint8_t r1 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,116,119); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,110,115); goto cleanup; }
    uint8_t returned1 = 0;
    bool ok1 = fn0(c,depth+1,110,115,&returned1,borrow_ref(r0));
    drop_ref(c,&r0);
    if(!ok1) { trace_site(c,110,115); goto cleanup; }
    r1 = returned1;
    if(!tick(c)) { MARK_SPAN(c,110,115); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&s0},2);
    return !c->fault;
}
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    int64_t r5 = 0;
    uint8_t r6 = 0;
    Ref r7 = {NULL,false};
    uint8_t r8 = 0;
    Ref r9 = {NULL,false};
    int64_t r10 = 0;
    uint8_t r11 = 0;
    Ref r12 = {NULL,false};
    int64_t r13 = 0;
    uint8_t r14 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,150,151); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,152,153); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,154,155); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(6));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,149,150); goto cleanup; }
    MARK_SPAN(c,149,150);
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,141,144); goto cleanup; }
    put_ref(c,&s0,move_ref(&r3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,171,172); goto cleanup; }
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,167,170); goto cleanup; }
    MARK_SPAN(c,167,170);
    r5 = sum_ref(c,r4);
    drop_ref(c,&r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,161,166); goto cleanup; }
    MARK_SPAN(c,161,166);
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,161,166); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,186,189); goto cleanup; }
    put_ref(c,&r7,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,179,185); goto cleanup; }
    uint8_t returned8 = 0;
    bool ok8 = fn1(c,depth+1,179,185,&returned8,borrow_ref(r7));
    drop_ref(c,&r7);
    if(!ok8) { trace_site(c,179,185); goto cleanup; }
    r8 = returned8;
    if(!tick(c)) { MARK_SPAN(c,179,185); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,207,208); goto cleanup; }
    put_ref(c,&r9,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,203,206); goto cleanup; }
    MARK_SPAN(c,203,206);
    r10 = sum_ref(c,r9);
    drop_ref(c,&r9);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,197,202); goto cleanup; }
    MARK_SPAN(c,197,202);
    print_i64(c,r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,197,202); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,225,226); goto cleanup; }
    put_ref(c,&r12,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,221,224); goto cleanup; }
    r13 = (int64_t)r12.buffer->len;
    drop_ref(c,&r12);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,220); goto cleanup; }
    MARK_SPAN(c,215,220);
    print_i64(c,r13);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,220); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,220); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r4,&r7,&r9,&r12,&s0},6);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
