/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, int64_t a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, Ref a0);
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, int64_t a0) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    int64_t s0 = 0;
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,58,59); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,61,62); goto cleanup; }
    r1 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,58,59); goto cleanup; }
    MARK_SPAN(c,58,59);
    put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
    if(c->fault) goto cleanup;
    for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = move_ref(&r2);
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2},1);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, Ref a0) {
    Ref r0 = {NULL,false};
    Ref s0 = {NULL,false};
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,123,127); goto cleanup; }
    put_ref(c,&r0,move_ref(&s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = move_ref(&r0);
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&s0},2);
    return !c->fault;
}
static bool fn2(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    uint8_t r5 = 0;
    Ref r6 = {NULL,false};
    int64_t r7 = 0;
    uint8_t r8 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,169,170); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,164,168); goto cleanup; }
    Ref returned1 = {NULL,false};
    bool ok1 = fn0(c,depth+1,164,168,&returned1,r0);
    if(!ok1) { trace_site(c,164,168); goto cleanup; }
    put_ref(c,&r1,returned1);
    if(!tick(c)) { MARK_SPAN(c,156,163); goto cleanup; }
    Ref returned2 = {NULL,false};
    bool ok2 = fn1(c,depth+1,156,163,&returned2,move_ref(&r1));
    drop_ref(c,&r1);
    if(!ok2) { trace_site(c,156,163); goto cleanup; }
    put_ref(c,&r2,returned2);
    if(!tick(c)) { MARK_SPAN(c,148,151); goto cleanup; }
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,187,188); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,183,186); goto cleanup; }
    MARK_SPAN(c,183,186);
    r4 = sum_ref(c,r3);
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,177,182); goto cleanup; }
    MARK_SPAN(c,177,182);
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,177,182); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,205,206); goto cleanup; }
    put_ref(c,&r6,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,201,204); goto cleanup; }
    r7 = (int64_t)r6.buffer->len;
    drop_ref(c,&r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,195,200); goto cleanup; }
    MARK_SPAN(c,195,200);
    print_i64(c,r7);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,195,200); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,195,200); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&r3,&r6,&s0},5);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn2(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
