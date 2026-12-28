/* Static toolchain comparison only. Same numeric convention as the 'leaf' case. */
#include <stdint.h>
int64_t leaf(int32_t x, int32_t y) {
    int64_t a = (int64_t)x - y;
    if (a < INT32_MIN || a > INT32_MAX) return INT64_C(2147483649);
    a += 128;
    if (a < INT32_MIN || a > INT32_MAX) return INT64_C(2147483650);
    a -= 128;
    if (a < INT32_MIN || a > INT32_MAX) return INT64_C(2147483651);
    return a;
}
