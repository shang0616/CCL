/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    int64_t r1 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,72,76); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,68,71); goto cleanup; }
    MARK_SPAN(c,68,71);
    r1 = sum_ref(c,r0);
    drop_ref(c,&r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r1;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&s0},2);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    int64_t r5 = 0;
    uint8_t r6 = 0;
    int64_t r7 = 0;
    int64_t r8 = 0;
    Ref r9 = {NULL,false};
    Ref r10 = {NULL,false};
    int64_t r11 = 0;
    uint8_t r12 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,102,103); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,104,105); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,106,107); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,101,102); goto cleanup; }
    MARK_SPAN(c,101,102);
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,93,96); goto cleanup; }
    put_ref(c,&s0,move_ref(&r3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,126,130); goto cleanup; }
    put_ref(c,&r4,move_ref(&s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,119,125); goto cleanup; }
    int64_t returned5 = 0;
    bool ok5 = fn0(c,depth+1,119,125,&returned5,move_ref(&r4));
    drop_ref(c,&r4);
    if(!ok5) { trace_site(c,119,125); goto cleanup; }
    r5 = returned5;
    if(!tick(c)) { MARK_SPAN(c,113,118); goto cleanup; }
    MARK_SPAN(c,113,118);
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,113,118); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,144,145); goto cleanup; }
    r7 = from_i64_bits(UINT64_C(4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,146,147); goto cleanup; }
    r8 = from_i64_bits(UINT64_C(5));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,143,144); goto cleanup; }
    MARK_SPAN(c,143,144);
    put_ref(c,&r9,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r9.buffer->data[0]=r7;
    if(!tick(c)) goto cleanup; r9.buffer->data[1]=r8;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,139,140); goto cleanup; }
    put_ref(c,&s0,move_ref(&r9));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,163,164); goto cleanup; }
    put_ref(c,&r10,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,159,162); goto cleanup; }
    MARK_SPAN(c,159,162);
    r11 = sum_ref(c,r10);
    drop_ref(c,&r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,153,158); goto cleanup; }
    MARK_SPAN(c,153,158);
    print_i64(c,r11);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,153,158); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,153,158); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r4,&r9,&r10,&s0},5);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
