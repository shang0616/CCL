/* Independent B1 consumer. Reads the raw one-word-per-line execution frame.
   No CCL runtime, generated decoder, Python library, or candidate validator. */
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int finish(int status, int32_t value, int pc, int steps) {
    printf("%d\n%" PRId32 "\n%d\n%d\n", status, value, pc, steps);
    return 0;
}

static int reg(int32_t x) {
    return x >= 0 && x < 16;
}

static int valid(const int32_t *code, int words) {
    if (words < 4 || words > 512 || words % 4 || code[words - 4] != 4)
        return 0;
    for (int i = 0; i < words; i += 4) {
        const int32_t *q = code + i;
        if (!reg(q[1])) return 0;
        switch (q[0]) {
        case 0: if (q[3]) return 0; break;
        case 1: if (!reg(q[2]) || q[3]) return 0; break;
        case 2: if (!reg(q[2]) || !reg(q[3])) return 0; break;
        case 3: if (!reg(q[2]) || q[3] < 0 || q[3] >= words / 4) return 0; break;
        case 4: if (q[2] || q[3]) return 0; break;
        default: return 0;
        }
    }
    return 1;
}

int main(void) {
    int32_t frame[10000], r[16] = {0};
    int n = 0;
    char line[96];
    while (fgets(line, sizeof line, stdin)) {
        char *end;
        errno = 0;
        intmax_t x = strtoimax(line, &end, 10);
        if (n >= 10000 || line == end || errno || x < INT32_MIN || x > INT32_MAX
            || *end != '\n' || end[1] != '\0')
            return finish(1, 0, -1, 0);
        frame[n++] = (int32_t)x;
    }
    if (ferror(stdin) || n < 3 || frame[0] != 3 || frame[1] < 0 || frame[1] > 8192 ||
        frame[2] < 0 || frame[2] > n-3 || n-3-frame[2] > 600)
        return finish(1, 0, -1, 0);
    int32_t *code = frame+3;
    if (!valid(code, frame[2])) return finish(2, 0, -1, 0);
    int32_t *data = code+frame[2];
    int size = n-3-frame[2];
    r[0] = size;
    int pc = 0, steps = 0;
    while (steps < frame[1]) {
        int32_t *p = code + 4*pc;
        int32_t a = p[1], b = p[2], c = p[3];
        ++steps;
        printf("%d\n", pc);
        switch (*p) {
        case 0: r[a] = b; break;
        case 1: {
            int32_t index = r[b];
            if (index < 0 || index >= size) return finish(3, 0, pc, steps);
            r[a] = data[index];
            break;
        }
        case 2: {
            int32_t left = r[b], right = r[c];
            if ((right > 0 && left > INT32_MAX - right) ||
                (right < 0 && left < INT32_MIN - right))
                return finish(4, 0, pc, steps);
            r[a] = left + right;
            break;
        }
        case 3: if (r[a] < r[b]) {pc = c; continue;} break;
        case 4: return finish(0, r[a], pc, steps);
        }
        ++pc;
    }
    return finish(5, 0, pc, steps);
}
