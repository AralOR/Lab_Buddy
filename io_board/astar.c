/* Grid-based A* maze router core (2+ layers, 8 directions, vias).
 * Python (router.py) prepares the masks; this function only finds the path.
 * Build: gcc -O2 -shared -fPIC -o libastar.so astar.c
 */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int32_t f; int32_t idx; } node_t;

static node_t *heap = NULL;
static int heap_n = 0, heap_cap = 0;

static void hpush(int32_t f, int32_t idx) {
    if (heap_n >= heap_cap) {
        heap_cap = heap_cap ? heap_cap * 2 : 1 << 16;
        heap = (node_t *)realloc(heap, sizeof(node_t) * heap_cap);
    }
    int i = heap_n++;
    while (i > 0) {
        int p = (i - 1) >> 1;
        if (heap[p].f <= f) break;
        heap[i] = heap[p];
        i = p;
    }
    heap[i].f = f; heap[i].idx = idx;
}

static node_t hpop(void) {
    node_t top = heap[0];
    node_t last = heap[--heap_n];
    int i = 0;
    for (;;) {
        int c = 2 * i + 1;
        if (c >= heap_n) break;
        if (c + 1 < heap_n && heap[c + 1].f < heap[c].f) c++;
        if (heap[c].f >= last.f) break;
        heap[i] = heap[c];
        i = c;
    }
    if (heap_n > 0) heap[i] = last;
    return top;
}

static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1};
static const int DY[8] = {0, 0, 1, -1, 1, -1, 1, -1};

/* returns: path length (number of cells), -1 if no path is found.  out_path[0] is the target, the last entry the source. */
int astar(int W, int H, int L,
          const uint8_t *cellok, const uint8_t *viaok,
          const uint8_t *src, const uint8_t *dst, const uint16_t *extra,
          int tx0, int ty0, int tx1, int ty1,
          int via_cost, int bend_cost, int pref_cost, int max_expand,
          int32_t *out_path, int max_path)
{
    const int N = W * H * L;
    const int WH = W * H;
    int32_t *g = (int32_t *)malloc(sizeof(int32_t) * N);
    int32_t *par = (int32_t *)malloc(sizeof(int32_t) * N);
    int8_t *dir = (int8_t *)malloc(N);
    uint8_t *closed = (uint8_t *)calloc(N, 1);
    for (int i = 0; i < N; i++) { g[i] = 0x7fffffff; par[i] = -1; dir[i] = -1; }
    heap_n = 0;
    for (int i = 0; i < N; i++) {
        if (src[i] && cellok[i]) {
            g[i] = 0;
            int x = i % W, y = (i / W) % H;
            int dx = x < tx0 ? tx0 - x : (x > tx1 ? x - tx1 : 0);
            int dy = y < ty0 ? ty0 - y : (y > ty1 ? y - ty1 : 0);
            int h = dx > dy ? 10 * dx + 4 * dy : 10 * dy + 4 * dx;
            hpush(h, i);
        }
    }
    int found = -1, expanded = 0;
    while (heap_n > 0) {
        node_t nd = hpop();
        int i = nd.idx;
        if (closed[i]) continue;
        closed[i] = 1;
        if (dst[i]) { found = i; break; }
        if (++expanded > max_expand) break;
        int l = i / WH, rem = i % WH, y = rem / W, x = rem % W;
        int gi = g[i];
        /* 8 directions in the plane */
        for (int d = 0; d < 8; d++) {
            int nx = x + DX[d], ny = y + DY[d];
            if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
            int j = l * WH + ny * W + nx;
            if (!cellok[j] || closed[j]) continue;
            if (d >= 4) {   /* prevent corner cutting */
                if (!cellok[l * WH + y * W + nx] || !cellok[l * WH + ny * W + x]) continue;
            }
            int c = d >= 4 ? 15 : 10;
            c += extra[j];
            if (d < 4) {
                int vertical = (d >= 2);
                if ((l % 2 == 0 && vertical) || (l % 2 == 1 && !vertical)) c += pref_cost;
            }
            if (dir[i] >= 0 && dir[i] != d) c += bend_cost;
            int ng = gi + c;
            if (ng < g[j]) {
                g[j] = ng; par[j] = i; dir[j] = (int8_t)d;
                int ddx = nx < tx0 ? tx0 - nx : (nx > tx1 ? nx - tx1 : 0);
                int ddy = ny < ty0 ? ty0 - ny : (ny > ty1 ? ny - ty1 : 0);
                int h = ddx > ddy ? 10 * ddx + 4 * ddy : 10 * ddy + 4 * ddx;
                hpush(ng + h, j);
            }
        }
        /* via */
        if (viaok[rem]) {
            for (int nl = 0; nl < L; nl++) {
                if (nl == l) continue;
                int j = nl * WH + rem;
                if (!cellok[j] || closed[j]) continue;
                int ng = gi + via_cost + extra[j];
                if (ng < g[j]) {
                    g[j] = ng; par[j] = i; dir[j] = -1;
                    int ddx = x < tx0 ? tx0 - x : (x > tx1 ? x - tx1 : 0);
                    int ddy = y < ty0 ? ty0 - y : (y > ty1 ? y - ty1 : 0);
                    int h = ddx > ddy ? 10 * ddx + 4 * ddy : 10 * ddy + 4 * ddx;
                    hpush(ng + h, j);
                }
            }
        }
    }
    int n = -1;
    if (found >= 0) {
        n = 0;
        for (int c = found; c >= 0 && n < max_path; c = par[c]) out_path[n++] = c;
    }
    free(g); free(par); free(dir); free(closed);
    return n;
}
