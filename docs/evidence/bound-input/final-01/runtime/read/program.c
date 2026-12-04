/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#define CCL_HOST_INPUT 1
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    Ref r0 = {NULL,false};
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
    MARK_SPAN(c,42,51); if(!tick(c)) goto cleanup;
    put_ref(c,&r0,read_bound_i64(c));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,31,34); if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,68,72); if(!tick(c)) goto cleanup;
    put_ref(c,&r1,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,64,67); if(!tick(c)) goto cleanup;
    r2 = sum_ref(c,r1);
    drop_ref(c,&r1);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,58,63); if(!tick(c)) goto cleanup;
    print_i64(c,r2);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,58,63); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,89,93); if(!tick(c)) goto cleanup;
    put_ref(c,&r4,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,85,88); if(!tick(c)) goto cleanup;
    r5 = (int64_t)r4.buffer->len;
    drop_ref(c,&r4);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,79,84); if(!tick(c)) goto cleanup;
    print_i64(c,r5);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,79,84); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,79,84); if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s0},1);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&r1,&r4,&s0},4);
    return !c->fault;
}
static int host_run(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; release_input(&c); emit_result(&c,elapsed); return c.fault ? 1 : 0; }
#ifdef _WIN32
int wmain(int argc,wchar_t **argv) { return input_windows_entry(argc,argv,host_run); }
#else
int main(int argc,char **argv) { return host_run(argc,argv); }
#endif
