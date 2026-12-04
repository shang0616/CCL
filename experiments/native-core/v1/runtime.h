/* Runtime helpers for the finite automatic Core IR -> C experiment.
 * GCC/Clang checked builtins are borrowed compiler facilities, not CCL inventions.
 * Payload quota excludes these metadata allocations and process working set. */
#ifndef CCL_PROBE_RUNTIME_H
#define CCL_PROBE_RUNTIME_H
#include <stdint.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <math.h>
#include <fenv.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <time.h>
#endif
typedef struct { int64_t *data; size_t len; uint64_t id; } Buffer;
typedef struct { Buffer *buffer; bool owns; } Ref;
typedef struct {
    const char *fault; size_t span_start, span_end;
    uint64_t steps, step_limit, next_id;
    size_t quota, attempts, fail_allocation, allocations, live_buffers, live_bytes;
    size_t peak_bytes, freed, copied, output_limit, output_len;
    char output[65536];
} Context;
static double now_ns(void) {
#ifdef _WIN32
    LARGE_INTEGER n, f; QueryPerformanceCounter(&n); QueryPerformanceFrequency(&f);
    return (double)n.QuadPart * 1e9 / (double)f.QuadPart;
#else
    struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1e9+t.tv_nsec;
#endif
}
static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
static bool tick(Context *c) {
    if (c->steps>=c->step_limit) { fail(c,"E_STEPS"); return false; }
    ++c->steps; return true;
}
static void drop_ref(Context *c, Ref *r) {
    if (r->owns && r->buffer) {
        c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
        free(r->buffer->data); free(r->buffer);
    }
    r->buffer=NULL; r->owns=false;
}
static void clear_refs(Context *c, Ref **refs, size_t n) {
    for (;;) {
        size_t best=n; uint64_t id=0;
        for (size_t i=0;i<n;++i) if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
            id=refs[i]->buffer->id; best=i;
        }
        if (best==n) break;
        drop_ref(c,refs[best]);
    }
    for (size_t i=0;i<n;++i) { refs[i]->buffer=NULL; refs[i]->owns=false; }
}
static void put_ref(Context *c, Ref *to, Ref value) {
    if(c->fault) { drop_ref(c,&value); return; }
    drop_ref(c,to); *to=value;
}
static Ref move_ref(Ref *from) { Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
static Ref borrow_ref(Ref from) { from.owns=false; return from; }
static Ref allocate_ref(Context *c, uint64_t n) {
    Ref none={NULL,false}; ++c->attempts;
    if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
    if (c->fail_allocation==c->attempts) { fail(c,"E_ALLOC"); return none; }
    Buffer *b=(Buffer*)malloc(sizeof(Buffer));
    if (!b) { fail(c,"E_ALLOC"); return none; }
    b->data=n ? (int64_t*)calloc((size_t)n,8) : NULL;
    if (n && !b->data) { free(b); fail(c,"E_ALLOC"); return none; }
    b->len=(size_t)n; b->id=++c->next_id;
    ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
    if (c->peak_bytes<c->live_bytes) c->peak_bytes=c->live_bytes;
    Ref r={b,true}; return r;
}
static int64_t from_i64_bits(uint64_t bits) { int64_t n; memcpy(&n,&bits,8); return n; }
static double from_f64_bits(uint64_t bits) { double n; memcpy(&n,&bits,8); return n; }
static int64_t add_i64(Context *c,int64_t a,int64_t b) {
    int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
}
static int64_t sub_i64(Context *c,int64_t a,int64_t b) {
    int64_t out; if (__builtin_sub_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
}
static int64_t mul_i64(Context *c,int64_t a,int64_t b) {
    int64_t out; if (__builtin_mul_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
}
static int64_t div_i64(Context *c,int64_t a,int64_t b,bool remainder) {
    if (!b) {fail(c,"E_DIV_ZERO");return 0;}
    if (a==INT64_MIN && b==-1) {fail(c,"E_OVERFLOW");return 0;}
    return remainder ? a%b : a/b;
}
static bool index_ok(Context *c,Ref r,int64_t index) {
    if (index<0 || (uint64_t)index>=r.buffer->len) {fail(c,"E_BOUNDS");return false;} return true;
}
static int64_t get_i64(Context *c,Ref r,int64_t index) { return index_ok(c,r,index) ? r.buffer->data[index] : 0; }
static void set_i64(Context *c,Ref r,int64_t index,int64_t value) { if(index_ok(c,r,index)) r.buffer->data[index]=value; }
static Ref clone_ref(Context *c,Ref original) {
    Ref r=allocate_ref(c,original.buffer->len);
    if(c->fault) return r;
    for(size_t i=0;i<original.buffer->len;++i) {
        if(!tick(c)) break;
        r.buffer->data[i]=original.buffer->data[i]; ++c->copied;
    }
    return r;
}
static int64_t sum_ref(Context *c,Ref r) {
    int64_t total=0;
    for(size_t i=0;i<r.buffer->len;++i) {
        if(!tick(c)) break;
        total=add_i64(c,total,r.buffer->data[i]); if(c->fault) break;
    }
    return total;
}
static void append_line(Context *c,const char *line) {
    size_t n=strlen(line);
    if(n+1>c->output_limit-c->output_len) {fail(c,"E_OUTPUT");return;}
    memcpy(c->output+c->output_len,line,n); c->output_len+=n; c->output[c->output_len++]='\n';
}
static void print_i64(Context *c,int64_t n) { char line[32]; snprintf(line,sizeof(line),"%" PRId64,n); append_line(c,line); }
static void print_bool(Context *c,bool n) { append_line(c,n?"true":"false"); }
static Context new_context(void) {
    Context c={0}; c.step_limit=1000000; c.quota=8000000; c.output_limit=65536; return c;
}
static bool options(Context *c,int argc,char **argv) {
    for(int i=1;i<argc;i+=2) {
        if(i+1==argc) return false;
        char *end=NULL; unsigned long long n=strtoull(argv[i+1],&end,10);
        if(!*argv[i+1] || *end || argv[i+1][0]=='-') return false;
        if(!strcmp(argv[i],"--steps")) c->step_limit=n;
        else if(!strcmp(argv[i],"--quota-bytes")) c->quota=(size_t)n;
        else if(!strcmp(argv[i],"--fail-allocation")) c->fail_allocation=(size_t)n;
        else if(!strcmp(argv[i],"--output-bytes") && n<=65536) c->output_limit=(size_t)n;
        else return false;
    }
    return true;
}
static void emit_result(Context *c,double elapsed) {
    printf("{\"output\":["); bool comma=false;
    for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
        if(comma) putchar(','); comma=true; putchar('"');
        fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
    }
    printf("],\"kernel_ns\":%.0f,\"stats\":{\"steps\":%" PRIu64 ",\"allocation_attempts\":%zu,\"allocations\":%zu,\"live_buffers\":%zu,\"live_bytes\":%zu,\"peak_bytes\":%zu,\"freed_buffers\":%zu,\"explicit_copy_elements\":%zu},\"fault\":",elapsed,c->steps,c->attempts,c->allocations,c->live_buffers,c->live_bytes,c->peak_bytes,c->freed,c->copied);
    if(c->fault) printf("{\"code\":\"%s\",\"span\":{\"start\":%zu,\"end\":%zu}}",c->fault,c->span_start,c->span_end);
    else printf("null");
    printf("}\n");
}
#endif
