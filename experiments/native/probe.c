/* Manual native semantics/cost probe. This is not a CCL generated program. */
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <fenv.h>
#include <limits.h>

extern int probe_checked_add(int64_t a, int64_t b, int64_t *out);
enum Error { OK, OVERFLOW, BOUNDS, DIV_ZERO };
static enum Error read_at(const int64_t *a, size_t n, int64_t i, int64_t *out) {
    if (i < 0 || (uint64_t)i >= n) return BOUNDS;
    *out = a[i]; return OK;
}
static enum Error divide(int64_t a, int64_t b, int64_t *out) {
    if (!b) return DIV_ZERO;
    if (a == INT64_MIN && b == -1) return OVERFLOW;
    *out = a / b; return OK;
}
static enum Error reduce(const int64_t *a, size_t n, int64_t *out) {
    int64_t total = 0;
    for (size_t i = 0; i < n; ++i) {
        int64_t value;
        if (read_at(a,n,(int64_t)i,&value)) return BOUNDS;
        if (probe_checked_add(total,value,&total)) return OVERFLOW;
    }
    *out = total; return OK;
}
int main(void) {
    if (fesetround(FE_TONEAREST)) return 1;
    int64_t *data = malloc(4 * sizeof(int64_t));
    if (!data) return 2;
    for (int i=0;i<4;i++) data[i]=i;
    int contiguous=((char*)&data[1]-(char*)&data[0])==8;
    int64_t mapped[4], filtered[4]; size_t count=0;
    int failed=0;
    for(int i=0;i<4;i++) {
        int64_t v, product;
        failed |= read_at(data,4,i,&v)!=OK;
        failed |= __builtin_mul_overflow(v,(int64_t)2,&product);
        failed |= probe_checked_add(product,1,&mapped[i]);
        if(mapped[i]>3) filtered[count++]=mapped[i];
    }
    int64_t result=0, sentinel=17;
    failed |= reduce(filtered,count,&result)!=OK || result!=12;
    failed |= probe_checked_add(INT64_MAX,1,&sentinel)!=1 || sentinel!=17;
    failed |= probe_checked_add(INT64_MIN,-1,&sentinel)!=1 || sentinel!=17;
    failed |= read_at(data,4,-1,&sentinel)!=BOUNDS || sentinel!=17;
    failed |= read_at(data,4,4,&sentinel)!=BOUNDS || sentinel!=17;
    failed |= divide(INT64_MIN,-1,&sentinel)!=OVERFLOW || sentinel!=17;
    failed |= divide(1,0,&sentinel)!=DIV_ZERO || sentinel!=17;
    int64_t overflow_input[]={INT64_MAX,1};
    failed |= reduce(overflow_input,2,&sentinel)!=OVERFLOW || sentinel!=17;
    volatile double inputs[]={1e16,1.0,-1e16};
    volatile double ordered=0.0;
    for(int i=0;i<3;i++) ordered=ordered+inputs[i];
    volatile double a=1.0000000000000002,b=0.9999999999999998;
    volatile double product=a*b;
    volatile double separate=product-1.0;
    volatile double minus_zero=-0.0,one=1.0,zero=0.0;
    double negative_zero=minus_zero*one,inf=one/zero,nan=zero/zero;
    int strict_fp=ordered==0.0 && separate==0.0 && signbit(negative_zero) && isinf(inf) && isnan(nan) && nan!=nan;
    failed |= !strict_fp || !contiguous;
    printf("{\"manual_ir\":true,\"array_contiguous\":%s,\"mapped\":[%lld,%lld,%lld,%lld],\"filtered_reduce\":%lld,\"checked_errors\":%s,\"strict_fp\":%s,\"passed\":%s}\n",
        contiguous?"true":"false",(long long)mapped[0],(long long)mapped[1],(long long)mapped[2],(long long)mapped[3],(long long)result,!failed?"true":"false",strict_fp?"true":"false",!failed?"true":"false");
    free(data);return failed?1:0;
}
