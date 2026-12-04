/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0, int64_t a1);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0) {
    Ref r0 = {NULL,false};
    int64_t r1 = 0;
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,66,70); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,62,65); goto cleanup; }
    MARK_SPAN(c,62,65);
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
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0, int64_t a1) {
    Ref r0 = {NULL,false};
    int64_t r1 = 0;
    int64_t r2 = 0;
    int64_t r3 = 0;
    Ref s0 = {NULL,false};
    int64_t s1 = 0;
    s0=a0;
    s1=a1;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,129,130); goto cleanup; }
    put_ref(c,&r0,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,125,128); goto cleanup; }
    MARK_SPAN(c,125,128);
    r1 = sum_ref(c,r0);
    drop_ref(c,&r0);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,134,135); goto cleanup; }
    r2 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,125,128); goto cleanup; }
    MARK_SPAN(c,125,128);
    r3 = add_i64(c,r1,r2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r3;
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
    Ref r5 = {NULL,false};
    int64_t r6 = 0;
    int64_t r7 = 0;
    uint8_t r8 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,160,161); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,162,163); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,164,165); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,159,160); goto cleanup; }
    MARK_SPAN(c,159,160);
    put_ref(c,&r3,allocate_ref(c,3));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r0;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[2]=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,151,154); goto cleanup; }
    put_ref(c,&s0,move_ref(&r3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,185,186); goto cleanup; }
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,194,195); goto cleanup; }
    put_ref(c,&r5,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,188,193); goto cleanup; }
    int64_t returned6 = 0;
    bool ok6 = fn0(c,depth+1,188,193,&returned6,borrow_ref(r5));
    drop_ref(c,&r5);
    if(!ok6) { trace_site(c,188,193); goto cleanup; }
    r6 = returned6;
    if(!tick(c)) { MARK_SPAN(c,177,184); goto cleanup; }
    int64_t returned7 = 0;
    bool ok7 = fn1(c,depth+1,177,184,&returned7,borrow_ref(r4),r6);
    drop_ref(c,&r4);
    if(!ok7) { trace_site(c,177,184); goto cleanup; }
    r7 = returned7;
    if(!tick(c)) { MARK_SPAN(c,171,176); goto cleanup; }
    MARK_SPAN(c,171,176);
    print_i64(c,r7);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,171,176); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,171,176); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r4,&r5,&s0},4);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
