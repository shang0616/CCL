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
    MARK_SPAN(c,92,98); if(!tick(c)) goto cleanup;
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,85,91); if(!tick(c)) goto cleanup;
    r1 = sum_ref(c,r0);
    drop_ref(c,&r0);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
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
    Ref r7 = {NULL,false};
    int64_t r8 = 0;
    uint8_t r9 = 0;
    Ref r10 = {NULL,false};
    int64_t r11 = 0;
    uint8_t r12 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,139,140); if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,142,143); if(!tick(c)) goto cleanup;
    r1 = from_i64_bits(UINT64_C(4));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,145,146); if(!tick(c)) goto cleanup;
    r2 = from_i64_bits(UINT64_C(7));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,138,139); if(!tick(c)) goto cleanup;
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,125,128); if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r3));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,172,178); if(!tick(c)) goto cleanup;
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,159,171); if(!tick(c)) goto cleanup;
    int64_t returned5 = 0;
    bool ok5 = fn0(c,depth+1,159,171,&returned5,borrow_ref(r4));
    drop_ref(c,&r4);
    if(!ok5) { trace_site(c,159,171); goto cleanup; }
    r5 = returned5;
    MARK_SPAN(c,152,158); if(!tick(c)) goto cleanup;
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,152,158); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,205,211); if(!tick(c)) goto cleanup;
    put_ref(c,&r7,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,192,204); if(!tick(c)) goto cleanup;
    int64_t returned8 = 0;
    bool ok8 = fn0(c,depth+1,192,204,&returned8,borrow_ref(r7));
    drop_ref(c,&r7);
    if(!ok8) { trace_site(c,192,204); goto cleanup; }
    r8 = returned8;
    MARK_SPAN(c,185,191); if(!tick(c)) goto cleanup;
    print_i64(c,r8);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,185,191); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,232,238); if(!tick(c)) goto cleanup;
    put_ref(c,&r10,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,225,231); if(!tick(c)) goto cleanup;
    r11 = (int64_t)r10.buffer->len;
    drop_ref(c,&r10);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,218,224); if(!tick(c)) goto cleanup;
    print_i64(c,r11);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,218,224); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,218,224); if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r4,&r7,&r10,&s0},5);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
