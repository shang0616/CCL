/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#define CCL_HOST_INPUT 1
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result);
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, Ref *result) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    Ref s0 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,58,59); if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(9));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,57,58); if(!tick(c)) goto cleanup;
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,45,48); if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,72,81); if(!tick(c)) goto cleanup;
    put_ref(c,&r2,read_bound_i64(c));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = move_ref(&r2);
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&s0},3);
    return !c->fault;
}
static bool fn1(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    int64_t r4 = 0;
    uint8_t r5 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,112,113); if(!tick(c)) goto cleanup;
    r0 = from_i64_bits(UINT64_C(8));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,111,112); if(!tick(c)) goto cleanup;
    put_ref(c,&r1,allocate_ref(c,1));
    if(c->fault) goto cleanup;
    if(!tick(c)) goto cleanup; r1.buffer->data[0]=r0;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,99,102); if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,130,134); if(!tick(c)) goto cleanup;
    Ref returned2 = {NULL,false};
    bool ok2 = fn0(c,depth+1,130,134,&returned2);
    if(!ok2) { trace_site(c,130,134); goto cleanup; }
    put_ref(c,&r2,returned2);
    MARK_SPAN(c,119,122); if(!tick(c)) goto cleanup;
    put_ref(c,&s1,move_ref(&r2));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,151,155); if(!tick(c)) goto cleanup;
    put_ref(c,&r3,borrow_ref(s1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,147,150); if(!tick(c)) goto cleanup;
    r4 = sum_ref(c,r3);
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,141,146); if(!tick(c)) goto cleanup;
    print_i64(c,r4);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,141,146); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,141,146); if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r1,&r2,&r3,&s0,&s1},5);
    return !c->fault;
}
static int host_run(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn1(&c,0,0,0,&unit);
double elapsed=now_ns()-start; release_input(&c); emit_result(&c,elapsed); return c.fault ? 1 : 0; }
#ifdef _WIN32
int wmain(int argc,wchar_t **argv) { return input_windows_entry(argc,argv,host_run); }
#else
int main(int argc,char **argv) { return host_run(argc,argv); }
#endif
