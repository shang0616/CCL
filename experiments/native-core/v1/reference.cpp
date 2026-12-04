// Independent algorithm reference, std::vector ownership, checked compiler builtins.
#include "runtime.h"
#include <vector>
#include <stdexcept>
#ifndef CCL_BENCH_N
#define CCL_BENCH_N 1000
#endif
#ifndef CCL_BENCH_TASK
#define CCL_BENCH_TASK 0
#endif
struct Fault {};
static void check(Context &c) { if(c.fault) throw Fault{}; }
struct Data {
    Context &c; std::vector<int64_t> values; bool live=false;
    Data(Context &ctx,size_t n):c(ctx) {
        ++c.attempts;
        if(n>SIZE_MAX/8 || n*8>c.quota-c.live_bytes) {fail(&c,"E_QUOTA");throw Fault{};}
        if(c.fail_allocation==c.attempts) {fail(&c,"E_ALLOC");throw Fault{};}
        try { values.resize(n,0); } catch(const std::bad_alloc&) {fail(&c,"E_ALLOC");throw Fault{};}
        live=true; ++c.allocations; ++c.live_buffers;c.live_bytes+=n*8;
        if(c.peak_bytes<c.live_bytes)c.peak_bytes=c.live_bytes;
    }
    ~Data() { if(live) {--c.live_buffers;c.live_bytes-=values.size()*8;++c.freed;} }
    Data(const Data&)=delete;
    int64_t get(size_t n) const { return values.at(n); }
    void set(size_t n,int64_t v) { values.at(n)=v; }
};
static int64_t add(Context &c,int64_t a,int64_t b) { auto r=add_i64(&c,a,b);check(c);return r; }
static int64_t mul(Context &c,int64_t a,int64_t b) { auto r=mul_i64(&c,a,b);check(c);return r; }
static void step(Context &c) {tick(&c);check(c);}
static void print(Context &c,int64_t value) {print_i64(&c,value);check(c);}
static int64_t total(Context &c,const Data &d) {int64_t r=0;for(size_t i=0;i<d.values.size();++i){step(c);r=add(c,r,d.get(i));}return r;}
static void work(Context &c,const char *which) {
    if(!strcmp(which,"strict-f64")) {
        double a=1e16+1.0,x=1.0000000074505806,y=0.9999999925494194;
        volatile double product=x*y; volatile double zero=0.0;
        print_bool(&c,a-1e16==0.0);print_bool(&c,product-1.0==0.0);
        double nan=zero/zero;print_bool(&c,nan!=nan);print_bool(&c,1.0/-zero<0.0);return;
    }
    if(strcmp(which,"normal")) {
        Data a(c,1);a.set(0,1);print(c,7);
        if(!strcmp(which,"overflow")) print(c,add(c,INT64_MAX,1));
        else if(!strcmp(which,"divzero")) {auto v=div_i64(&c,1,0,false);check(c);print(c,v);}
        else if(!strcmp(which,"bounds")) print(c,a.get(1));
        else if(!strcmp(which,"allocate")) {Data b(c,1);step(c);b.set(0,a.get(0));++c.copied;print(c,total(c,b));}
        else {fail(&c,"E_NATIVE_CASE");throw Fault{};}
        return;
    }
    Data a(c,CCL_BENCH_N);
    for(size_t i=0;i<CCL_BENCH_N;++i){step(c);a.set(i,(int64_t)i);}
    if(CCL_BENCH_TASK==0) {print(c,total(c,a));return;}
    Data b(c,CCL_BENCH_N);
    for(size_t i=0;i<CCL_BENCH_N;++i){step(c);b.set(i,a.get(i));++c.copied;}
    if(CCL_BENCH_TASK==2){print(c,total(c,b));print(c,total(c,a));return;}
    for(size_t i=0;i<CCL_BENCH_N;++i){step(c);b.set(i,add(c,mul(c,b.get(i),2),1));}
    Data filtered(c,CCL_BENCH_N);
    for(size_t i=0;i<CCL_BENCH_N;++i){step(c);filtered.set(i,(int64_t)i);}
    int64_t count=0;
    for(size_t i=0;i<CCL_BENCH_N;++i){step(c);int64_t v=b.get(i);if(v%3==0){filtered.set((size_t)count,v);count=add(c,count,1);}}
    int64_t sum=0;
    for(int64_t i=0;i<count;i=add(c,i,1)){step(c);sum=add(c,sum,filtered.get((size_t)i));}
    print(c,sum);print(c,count);
}
int main(int argc,char **argv) {
    Context c=new_context(); const char *which="normal";
    if(argc>=3 && !strcmp(argv[1],"--case")){which=argv[2];argc-=2;argv+=2;}
    if(!options(&c,argc,argv))return 2;
    fesetround(FE_TONEAREST);double start=now_ns();
    try {work(c,which);} catch(const std::out_of_range&) {fail(&c,"E_BOUNDS");} catch(const Fault&) {}
    double elapsed=now_ns()-start;emit_result(&c,elapsed);return c.fault?1:0;
}
