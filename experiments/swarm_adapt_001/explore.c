/* SWARM-ADAPT-001, exploration engine. EXPLORATORY: its output is not a finding (METHOD.md M7).
   The walker of SWARM-SHARE-001 (search() in experiments/swarm_share_001/run.py) with gates on who tells what, when, and who listens.
   With the gates open it must give the registered numbers; explore.py checks that on all 40,960 registered walks first.
   cc -O3 -shared -fPIC -o explore.so explore.c */
#include <string.h>
#include <stdint.h>
#define CELLS 3600
#define WALKERS 64
#define FINDS 512
#define FADE 20
#define NEVER -9999
static int n, start, step[CELLS][4];
static uint8_t apart[CELLS][CELLS];
static int way[WALKERS][256];

typedef struct {
  int visits;          /* "I have been here": 0 never sent, 1 every step, 2 only in the first `until` ticks, 3 only while somebody was last heard within `near` cells, and after `beat` silent ticks */
  int until, near, beat;
  int finds;           /* "I found one here": 0 never sent, 1 sent */
  int dense;           /* sent only if the finder has this many own finds within 4 cells in the last 20 ticks, this one included (1: every find) */
  int answer;          /* only this many others react, the nearest to the find when it was made (0: all) */
  int crowd;           /* a walker reacts only while fewer than this many others are within 4 cells of it (0: always) */
  int range;           /* others smell the find this far (4: as registered) */
  int learn;           /* 1: a walker stops reacting while its own record says that reacting finds less per step */
  int mine;            /* a walker smells its own finds this far (4: as registered). The rival that needs no message */
  int plan;            /* 1: while nothing smells, walk the written plan of SWARM-PLAN-001, knowing the position (Plan+position there) */
  int react;           /* own finds smell only if there were this many within 4 cells in the last 20 ticks, this one included (1: every find) */
} Rule;

void field(int side) {
  static const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
  n = side; start = (n / 2) * n + n / 2;
  for (int i = 0; i < n * n; i++) {
    for (int d = 0; d < 4; d++) step[i][d] = ((i / n + dx[d] + n) % n) * n + (i % n + dy[d] + n) % n;
    for (int j = 0; j < n * n; j++) {
      int a = i / n - j / n, b = i % n - j % n; if (a < 0) a = -a; if (b < 0) b = -b;
      apart[i][j] = (a < n - a ? a : n - a) + (b < n - b ? b : n - b);
    }
  }
}

void written(int K, int T) {
  int high = (T + n - 1) / n, half = (K + 1) / 2;
  for (int a = 0; a < K; a++) {
    int out = a < half ? 0 : 1, go = a < half ? high * a : high * (a - half) + 1, along = 0; way[a][0] = start;
    for (int t = 0; t < T; t++) {
      int d = t < go ? out : along == n - 1 ? out : 2;
      if (t >= go) along = along == n - 1 ? 0 : along + 1;
      way[a][t + 1] = step[way[a][t]][d];
    }
  }
}

/* the registered choice: the strongest smell; nothing smells: 9 times out of 10 straight on; else any */
static int choose(const int *o, int m, const int *nose, int head, double u) {
  int best = 0, p[4], k = 0;
  for (int q = 0; q < m; q++) if (nose[o[q]] > best) best = nose[o[q]];
  if (best > 0) { for (int q = 0; q < m; q++) if (nose[o[q]] == best) p[k++] = o[q]; return p[(int)(u * k)]; }
  if (m > 1) for (int q = 0; q < m; q++) if (o[q] == head) return u < 0.9 ? head : o[(int)((u - 0.9) / (1 - 0.9) * m)];
  return o[(int)(u * m)];
}

/* out: targets found, cells visited, visits sent, visits that changed somebody's step, finds sent */
static void run(const uint8_t *targets, int K, int T, const double *lot, const int8_t *slip, const Rule *R, int32_t *out) {
  static int own[WALKERS][CELLS], heard[CELLS], by[CELLS]; static uint8_t left[CELLS], seen[CELLS], useful[CELLS * 2];
  int pos[WALKERS], head[WALKERS], told[WALKERS], when[WALKERS], fc[FINDS], ft[FINDS], fw[FINDS], sent[FINDS], weak[FINDS], item[WALKERS], nf = 0, old = 0;
  int yes[WALKERS], hits[2][WALKERS], tries[2][WALKERS]; uint64_t who[FINDS];
  int found = 0, cells = 1, visits = 0, finds = 0, C = n * n;
  memcpy(left, targets, C); memset(seen, 0, C); memset(useful, 0, K * T); memset(hits, 0, sizeof hits); memset(tries, 0, sizeof tries);
  for (int i = 0; i < C; i++) { heard[i] = NEVER; by[i] = -1; for (int a = 0; a < K; a++) own[a][i] = NEVER; }
  heard[start] = 0; seen[start] = 1;
  for (int a = 0; a < K; a++) { pos[a] = told[a] = start; head[a] = -1; own[a][start] = 0; when[a] = 0; item[a] = 1; }
  if (left[start]) { left[start] = 0; found++; fc[nf] = start; ft[nf] = 0; fw[nf] = -1; sent[nf] = 1; weak[nf] = R->react > 1; who[nf++] = ~0ull; }     /* the first cell belongs to everybody */
  for (int t = 1; t <= T; t++) {
    int to[WALKERS], was[WALKERS];
    while (old < nf && ft[old] < t - FADE) old++;
    for (int a = 0; a < K; a++) {
      int i = pos[a], o[4], m = 0, p[4], k = 0, nose[4] = {0, 0, 0, 0}, theirs[4] = {0, 0, 0, 0}, listen = R->finds;
      double u = lot[(t - 1) * K + a];
      if (listen && R->crowd) { int c = 0; for (int b = 0; b < K; b++) c += b != a && apart[i][told[b]] <= 4; listen = c < R->crowd; }
      if (listen && R->learn) listen = (hits[1][a] + 1) * (tries[0][a] + 20) >= (hits[0][a] + 1) * (tries[1][a] + 20);
      for (int f = old; f < nf; f++) {
        int mine = fw[f] < 0 || fw[f] == a, r = mine ? R->mine : R->range;
        if (mine ? weak[f] : !(listen && sent[f] && (who[f] >> a & 1))) continue;
        for (int q = 0; q < 4; q++) { int w = r + 1 - apart[step[i][q]][fc[f]]; if (w > 0) { nose[q] += w; if (!mine) theirs[q] += w; } }
      }
      for (int q = 0; q < 4; q++) if (t - own[a][step[i][q]] > FADE) o[m++] = q;
      if (!m) for (; m < 4; m++) o[m] = m;
      if (R->visits) for (int q = 0; q < m; q++) { int j = step[i][o[q]]; if (t - heard[j] > FADE && t - own[a][j] > FADE) p[k++] = o[q]; }
      int d = choose(k ? p : o, k ? k : m, nose, head[a], u);
      if (k && k < m && choose(o, m, nose, head[a], u) != d)
        for (int q = 0; q < m; q++) { int j = step[i][o[q]]; if (t - heard[j] <= FADE && by[j] >= 0) useful[by[j]] = 1; }
      int smells = 0; for (int q = 0; q < (k ? k : m); q++) smells |= nose[(k ? p : o)[q]] > 0;
      if (R->plan && !smells) {
        while (item[a] < T && (own[a][way[a][item[a]]] >= 0 || (R->visits && heard[way[a][item[a]]] >= 0))) item[a]++;
        for (int q = 0, z = 999; q < 4; q++) if (apart[step[i][q]][way[a][item[a]]] < z) { z = apart[step[i][q]][way[a][item[a]]]; d = q; }
      }
      yes[a] = theirs[d] > 0; head[a] = d;
      to[a] = step[i][slip ? (d + slip[(t - 1) * K + a]) % 4 : d];
    }
    memcpy(was, told, sizeof was);
    for (int a = 0; a < K; a++) {
      int i = pos[a] = to[a], say = R->visits == 1 || (R->visits == 2 && t <= R->until);
      if (R->visits == 3) { say = R->beat && t - when[a] >= R->beat; for (int b = 0; b < K && !say; b++) say = b != a && apart[i][was[b]] <= R->near; }
      if (!seen[i]) { seen[i] = 1; cells++; }
      own[a][i] = t;
      if (say) { visits++; heard[i] = t; by[i] = (t - 1) * K + a; told[a] = i; when[a] = t; }
    }
    for (int a = 0; a < K; a++) {
      int i = pos[a], got = left[i]; tries[yes[a]][a]++; hits[yes[a]][a] += got;
      if (!got) continue;
      left[i] = 0; found++; fc[nf] = i; ft[nf] = t; fw[nf] = a; who[nf] = ~0ull;
      int c = 0; for (int f = nf; f >= 0 && ft[f] >= t - FADE; f--) c += (fw[f] == a || fw[f] < 0) && apart[i][fc[f]] <= 4;
      weak[nf] = c < R->react; sent[nf] = R->finds && c >= R->dense; finds += sent[nf];
      if (R->answer) {
        who[nf] = 0;
        for (int z = 0; z < R->answer; z++) { int b0 = -1; for (int b = 0; b < K; b++) if (b != a && !(who[nf] >> b & 1) && (b0 < 0 || apart[i][told[b]] < apart[i][told[b0]])) b0 = b; if (b0 >= 0) who[nf] |= 1ull << b0; }
      }
      nf++;
    }
  }
  out[0] = found; out[1] = cells; out[2] = visits; out[3] = 0; out[4] = finds;
  for (int i = 0; i < K * T; i++) out[3] += useful[i];
}

void batch(const uint8_t *targets, const double *lot, const int8_t *slip, int maps, int K, int T, const Rule *R, int rules, int32_t *out) {
  written(K, T);
  for (int m = 0; m < maps; m++) for (int r = 0; r < rules; r++)
    run(targets + (size_t)m * n * n, K, T, lot + (size_t)m * T * K, slip ? slip + (size_t)m * T * K : 0, R + r, out + ((size_t)m * rules + r) * 5);
}
