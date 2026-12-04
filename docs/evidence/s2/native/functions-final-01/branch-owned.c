/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, bool a0);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result, bool a0) {
    bool r0 = 0;
    int64_t r1 = 0;
    int64_t r2 = 0;
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    int64_t r5 = 0;
    Ref r6 = {NULL,false};
    bool s0 = 0;
    s0=a0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,59,62); goto cleanup; }
    r0 = s0;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r0) goto b1; else goto b2;
b1: ;
    if(!tick(c)) { MARK_SPAN(c,80,81); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,82,83); goto cleanup; }
    r2 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,79,80); goto cleanup; }
    MARK_SPAN(c,79,80);
    put_ref(c,&r3,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r3.buffer->data[0]=r1;
    if(!tick(c)) goto cleanup; r3.buffer->data[1]=r2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = move_ref(&r3);
    goto cleanup;
b2: ;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b3;
b3: ;
    if(!tick(c)) { MARK_SPAN(c,97,98); goto cleanup; }
    r4 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,99,100); goto cleanup; }
    r5 = from_i64_bits(UINT64_C(4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,96,97); goto cleanup; }
    MARK_SPAN(c,96,97);
    put_ref(c,&r6,allocate_ref(c,2));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r6.buffer->data[0]=r4;
    if(!tick(c)) goto cleanup; r6.buffer->data[1]=r5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = move_ref(&r6);
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r3,&r6},2);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    bool r0 = 0;
    Ref r1 = {NULL,false};
    bool r2 = 0;
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    int64_t r5 = 0;
    uint8_t r6 = 0;
    Ref r7 = {NULL,false};
    int64_t r8 = 0;
    uint8_t r9 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,132,136); goto cleanup; }
    r0 = true;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,125,131); goto cleanup; }
    Ref returned1 = {NULL,false};
    bool ok1 = fn0(c,depth+1,125,131,&returned1,r0);
    if(!ok1) { trace_site(c,125,131); goto cleanup; }
    put_ref(c,&r1,returned1);
    if(!tick(c)) { MARK_SPAN(c,117,120); goto cleanup; }
    put_ref(c,&s0,move_ref(&r1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,157,162); goto cleanup; }
    r2 = false;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,150,156); goto cleanup; }
    Ref returned3 = {NULL,false};
    bool ok3 = fn0(c,depth+1,150,156,&returned3,r2);
    if(!ok3) { trace_site(c,150,156); goto cleanup; }
    put_ref(c,&r3,returned3);
    if(!tick(c)) { MARK_SPAN(c,142,145); goto cleanup; }
    put_ref(c,&s1,move_ref(&r3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,178,179); goto cleanup; }
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,174,177); goto cleanup; }
    MARK_SPAN(c,174,177);
    r5 = sum_ref(c,r4);
    drop_ref(c,&r4);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,168,173); goto cleanup; }
    MARK_SPAN(c,168,173);
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,168,173); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,196,197); goto cleanup; }
    put_ref(c,&r7,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,192,195); goto cleanup; }
    MARK_SPAN(c,192,195);
    r8 = sum_ref(c,r7);
    drop_ref(c,&r7);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,186,191); goto cleanup; }
    MARK_SPAN(c,186,191);
    print_i64(c,r8);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,186,191); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,186,191); goto cleanup; }
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r3,&r4,&r7,&s0,&s1},6);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
