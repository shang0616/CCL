/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#define CCL_HOST_INPUT 1
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    Ref r0 = {NULL,false};
    Ref r1 = {NULL,false};
    Ref r2 = {NULL,false};
    int64_t r3 = 0;
    int64_t r4 = 0;
    uint8_t r5 = 0;
    Ref r6 = {NULL,false};
    int64_t r7 = 0;
    uint8_t r8 = 0;
    Ref r9 = {NULL,false};
    int64_t r10 = 0;
    uint8_t r11 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    MARK_SPAN(c,39,48); if(!tick(c)) goto cleanup;
    put_ref(c,&r0,read_bound_i64(c));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,31,34); if(!tick(c)) goto cleanup;
    put_ref(c,&s0,move_ref(&r0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,63,72); if(!tick(c)) goto cleanup;
    put_ref(c,&r1,read_bound_i64(c));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,55,58); if(!tick(c)) goto cleanup;
    put_ref(c,&s1,move_ref(&r1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,83,86); if(!tick(c)) goto cleanup;
    put_ref(c,&r2,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,90,91); if(!tick(c)) goto cleanup;
    r3 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,93,95); if(!tick(c)) goto cleanup;
    r4 = from_i64_bits(UINT64_C(99));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,79,82); if(!tick(c)) goto cleanup;
    set_i64(c,r2,r3,r4);
    drop_ref(c,&r2);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,79,82); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,111,112); if(!tick(c)) goto cleanup;
    put_ref(c,&r6,borrow_ref(s1));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,107,110); if(!tick(c)) goto cleanup;
    r7 = sum_ref(c,r6);
    drop_ref(c,&r6);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,101,106); if(!tick(c)) goto cleanup;
    print_i64(c,r7);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,101,106); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,129,130); if(!tick(c)) goto cleanup;
    put_ref(c,&r9,borrow_ref(s0));
    if(c->fault) goto cleanup;
    MARK_SPAN(c,125,128); if(!tick(c)) goto cleanup;
    r10 = sum_ref(c,r9);
    drop_ref(c,&r9);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,119,124); if(!tick(c)) goto cleanup;
    print_i64(c,r10);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,119,124); if(!tick(c)) goto cleanup;
    if(c->fault) goto cleanup;
    MARK_SPAN(c,119,124); if(!tick(c)) goto cleanup;
    clear_refs(c,(Ref*[]){&s1,&s0},2);
    if(c->fault) goto cleanup;
    MARK_SPAN(c,0,0); if(!tick(c)) goto cleanup;
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r0,&r1,&r2,&r6,&r9,&s0,&s1},7);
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
