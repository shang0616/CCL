/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0, int64_t a1);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, int64_t *result, Ref a0, int64_t a1) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    int64_t r5 = 0;
    int64_t r6 = 0;
    Ref s0 = {NULL,false};
    int64_t s1 = 0;
    Ref s2 = {NULL,false};
    s0=a0;
    s1=a1;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,81,82); goto cleanup; }
    r0 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,80,81); goto cleanup; }
    MARK_SPAN(c,80,81);
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,68,71); goto cleanup; }
    put_ref(c,&s2,move_ref(&r1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,101,105); goto cleanup; }
    put_ref(c,&r2,move_ref(&s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,112,113); goto cleanup; }
    r3 = s1;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,116,117); goto cleanup; }
    r4 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,112,113); goto cleanup; }
    MARK_SPAN(c,112,113);
    r5 = add_i64(c,r3,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,95,100); goto cleanup; }
    int64_t returned6 = 0;
    bool ok6 = fn0(c,depth+1,95,100,&returned6,move_ref(&r2),r5);
    drop_ref(c,&r2);
    if(!ok6) { trace_site(c,95,100); goto cleanup; }
    r6 = returned6;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = r6;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&s0,&s2},4);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    uint8_t r5 = 0;
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,143,144); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,142,143); goto cleanup; }
    MARK_SPAN(c,142,143);
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,134,137); goto cleanup; }
    put_ref(c,&s0,move_ref(&r1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,162,166); goto cleanup; }
    put_ref(c,&r2,move_ref(&s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,170,171); goto cleanup; }
    r3 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,156,161); goto cleanup; }
    int64_t returned4 = 0;
    bool ok4 = fn0(c,depth+1,156,161,&returned4,move_ref(&r2),r3);
    drop_ref(c,&r2);
    if(!ok4) { trace_site(c,156,161); goto cleanup; }
    r4 = returned4;
    if(!tick(c)) { MARK_SPAN(c,150,155); goto cleanup; }
    MARK_SPAN(c,150,155);
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,150,155); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,150,155); goto cleanup; }
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&s0},3);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
