/* SWARM-SHARE-001, exploration engine. EXPLORATORY: its output is not a finding (METHOD.md M7).
   experiments/swarm_plan_001/explore.c with three additions, marked NEW; explore.py checks it on all 600 pilot rows.
   cc -O3 -shared -fPIC -o explore.so explore.c */
#include <string.h>
#include <stdint.h>
#define N 40
#define CELLS 1600
#define K 8
#define T 160
static int adj[CELLS][4], dist_[CELLS][CELLS], plan[K][T], way[K][T + 1];
static int cell(int x, int y) { return ((x % N + N) % N) * N + (y % N + N) % N; }
static int wrap(int a) { a = (a % N + N) % N; return a < N - a ? a : N - a; }

void init(void) {
  static const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
  for (int i = 0; i < CELLS; i++) {
    for (int d = 0; d < 4; d++) adj[i][d] = cell(i / N + dx[d], i % N + dy[d]);
    for (int j = 0; j < CELLS; j++) dist_[i][j] = wrap(i / N - j / N) + wrap(i % N - j % N);
  }
  /* The written plan: walkers 0-3 go 0, 4, 8, 12 rows down, walkers 4-7 go 1, 5, 9, 13 rows up. Then 39 steps along the row, one step outward, again. */
  for (int a = 0; a < K; a++) {
    int out = a < 4 ? 0 : 1, go = a < 4 ? 4 * a : 4 * (a - 4) + 1, c = 0;
    way[a][0] = cell(20, 20);
    for (int t = 0; t < T; t++) {
      if (t < go) plan[a][t] = out;
      else { plan[a][t] = c == 39 ? out : 2; c = c == 39 ? 0 : c + 1; }
      way[a][t + 1] = adj[way[a][t]][plan[a][t]];
    }
  }
}

/* shared: keep off cells the group marked in the last `life` ticks. scent: 1 always follow, 2 only with >= k finds within r.
   plan: 1 a list of steps, 2 the same list by a walker that knows its position. keep: chance of going on in the same direction. */
/* NEW  when: 1 = straight on only while no allowed cell smells. lone: 1 = a walker smells only its own finds.
   jitter / through: chance of a random step among the allowed cells / among all four, marks or not. */
typedef struct { int shared, scent, k, r, life, plan; double keep; int when, lone; double jitter, through; } Rule;

/* stop[a]: last tick walker a moves. slip[t*K+a]: -1, or 0..2 for one of the three wrong directions. */
static void run(const uint8_t *targets, const double *lot, const int32_t *stop, const int8_t *slip, const double *more, const Rule *R, int32_t *out) {
  static int own[K][CELLS]; int last[CELLS], fc[256], ft[256], fw[256], pos[K], head[K], ptr[K], nf = 0, left = 80, seen = 1, first = 0, early = 0;
  uint8_t rem[CELLS]; memcpy(rem, targets, CELLS);
  for (int i = 0; i < CELLS; i++) { last[i] = -1000; for (int a = 0; a < K; a++) own[a][i] = -1000; }
  int s = cell(20, 20); last[s] = 0;
  for (int a = 0; a < K; a++) { pos[a] = s; own[a][s] = 0; head[a] = -1; ptr[a] = 1; }
  if (rem[s]) { rem[s] = 0; left--; fw[nf] = -1; fc[nf] = s; ft[nf++] = 0; }
  for (int t = 1; t <= T; t++) {
    int nw[K];
    while (first < nf && ft[first] < t - 20) first++;
    for (int a = 0; a < K; a++) {
      int i = pos[a], d = -1; nw[a] = -1;
      if (t > stop[a]) continue;
      if (R->plan == 1) d = plan[a][t - 1];
      else if (R->plan == 2) {
        while (ptr[a] < T && own[a][way[a][ptr[a]]] >= 0) ptr[a]++;
        for (int q = 0, b = 999; q < 4; q++) { int w = dist_[adj[i][q]][way[a][ptr[a]]]; if (w < b) { b = w; d = q; } }
      } else {
        int o[4], n = 0;
        for (int q = 0; q < 4; q++) if (t - own[a][adj[i][q]] > 20) o[n++] = q;
        if (!n) for (; n < 4; n++) o[n] = n;
        if (R->shared) { int p[4], m = 0; for (int q = 0; q < n; q++) if (t - last[adj[i][o[q]]] > R->life) p[m++] = o[q]; if (m) { memcpy(o, p, sizeof p); n = m; } }
        int use = R->scent == 1, smells = 0, all[4], nn = n; memcpy(all, o, sizeof o);
        if (R->scent == 2) { int c = 0; for (int f = first; f < nf; f++) c += dist_[i][fc[f]] <= R->r; use = c >= R->k; }
        if (use) { int sc[4], best = -1, m = 0;
          for (int q = 0; q < n; q++) { sc[q] = 0; for (int f = first; f < nf; f++) { if (R->lone && fw[f] >= 0 && fw[f] != a) continue; int w = 5 - dist_[adj[i][o[q]]][fc[f]]; if (w > 0) sc[q] += w; } if (sc[q] > best) best = sc[q]; } smells = best > 0;
          for (int q = 0; q < n; q++) if (sc[q] == best) o[m++] = o[q]; n = m; }
        double u = lot[(t - 1) * K + a];
        double w = more[(t - 1) * K + a];
        if (w < R->jitter) { memcpy(o, all, sizeof o); n = nn; }
        else if (w < R->jitter + R->through) { n = 4; for (int q = 0; q < 4; q++) o[q] = q; }
        else if (R->keep > 0 && n > 1 && !(R->when && smells)) for (int q = 0; q < n; q++) if (o[q] == head[a]) { if (u < R->keep) d = head[a]; else u = (u - R->keep) / (1 - R->keep); break; }
        if (d < 0) d = o[(int)(u * n)];
      }
      head[a] = d; int z = slip ? slip[(t - 1) * K + a] : -1;
      nw[a] = adj[i][z >= 0 ? (d + 1 + z) % 4 : d];
    }
    for (int a = 0; a < K; a++) {
      if (nw[a] < 0) continue;
      int i = pos[a] = nw[a]; if (last[i] == -1000) seen++;
      own[a][i] = last[i] = t;
      if (rem[i]) { rem[i] = 0; left--; fw[nf] = a; fc[nf] = i; ft[nf++] = t; }
    }
    if (t == 40) early = 80 - left;
  }
  out[0] = 80 - left; out[1] = seen; out[2] = early;
}

void batch(const uint8_t *targets, const double *lot, const int32_t *stop, const int8_t *slip, const double *more, int maps, const Rule *R, int rules, int32_t *out) {
  init();
  for (int m = 0; m < maps; m++) for (int r = 0; r < rules; r++)
    run(targets + (size_t)m * CELLS, lot + (size_t)m * T * K, stop + (size_t)m * K, slip ? slip + (size_t)m * T * K : 0, more + (size_t)m * T * K, R + r, out + ((size_t)m * rules + r) * 3);
}
