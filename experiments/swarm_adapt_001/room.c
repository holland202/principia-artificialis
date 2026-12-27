/* SWARM-ADAPT-001, how much room a switch has. EXPLORATORY. The rule Call stays frozen in explore.c, this file only starts it later.
   Every walker walks the written plan of SWARM-PLAN-001, knowing its position, up to tick `turn`. From then on it follows Call, with all it has visited and taken.
   turn 0 is Call, turn T is the plan: room.py checks both against explore.c.   cc -O3 -shared -fPIC -o room.so room.c */
#include <string.h>
#include <stdint.h>
#define CELLS 3600
#define WALKERS 64
#define FINDS 512
#define FADE 20
#define NEVER -9999
#define OUT 6
static int n, start, step[CELLS][4], way[WALKERS][256];
static uint8_t apart[CELLS][CELLS];

void field(int side) {
  static const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
  n = side; start = (n / 2) * n + n / 2;
  for (int i = 0; i < n * n; i++) {
    for (int d = 0; d < 4; d++) step[i][d] = ((i / n + dx[d] + n) % n) * n + (i % n + dy[d] + n) % n;
    for (int j = 0; j < n * n; j++) { int a = i / n - j / n, b = i % n - j % n; if (a < 0) a = -a; if (b < 0) b = -b; apart[i][j] = (a < n - a ? a : n - a) + (b < n - b ? b : n - b); }
  }
}

static void written(int K, int T) {
  int high = (T + n - 1) / n, half = (K + 1) / 2;
  for (int a = 0; a < K; a++) {
    int out = a < half ? 0 : 1, go = a < half ? high * a : high * (a - half) + 1, along = 0; way[a][0] = start;
    for (int t = 0; t < T; t++) { int d = t < go ? out : along == n - 1 ? out : 2; if (t >= go) along = along == n - 1 ? 0 : along + 1; way[a][t + 1] = step[way[a][t]][d]; }
  }
}

static int choose(const int *o, int m, const int *nose, int head, double u) {
  int best = 0, p[4], k = 0;
  for (int q = 0; q < m; q++) if (nose[o[q]] > best) best = nose[o[q]];
  if (best > 0) { for (int q = 0; q < m; q++) if (nose[o[q]] == best) p[k++] = o[q]; return p[(int)(u * k)]; }
  if (m > 1) for (int q = 0; q < m; q++) if (o[q] == head) return u < 0.9 ? head : o[(int)((u - 0.9) / (1 - 0.9) * m)];
  return o[(int)(u * m)];
}

/* early: 1 = visits are told from the first tick, 0 = nobody says anything before the turn. out: targets found, messages sent, and what the group has seen when
   it could turn, for ChatGPT's cue: cells visited, targets found, neighbouring pairs of visited cells, pairs with a find in both */
static void run(const uint8_t *targets, int K, int T, const double *lot, const int8_t *slip, int turn, int early, int32_t *out) {
  static int own[WALKERS][CELLS], heard[CELLS]; static uint8_t left[CELLS], seen[CELLS];
  int pos[WALKERS], head[WALKERS], told[WALKERS], item[WALKERS], fc[FINDS], ft[FINDS], fw[FINDS], guest[FINDS], nf = 0, old = 0, found = 0, sent = 0;
  memcpy(left, targets, n * n); memset(seen, 0, n * n); seen[start] = 1; for (int q = 2; q < OUT; q++) out[q] = 0;
  for (int i = 0; i < n * n; i++) { heard[i] = NEVER; for (int a = 0; a < K; a++) own[a][i] = NEVER; }
  heard[start] = 0; for (int a = 0; a < K; a++) { pos[a] = told[a] = start; head[a] = -1; item[a] = 1; own[a][start] = 0; }
  if (left[start]) { left[start] = 0; found++; fc[nf] = start; ft[nf] = 0; fw[nf] = guest[nf] = -1; nf++; }
  for (int t = 1; t <= T; t++) {
    int to[WALKERS]; while (old < nf && ft[old] < t - FADE) old++;
    for (int a = 0; a < K; a++) {
      int i = pos[a], d = 0;
      if (t <= turn) {
        while (item[a] < T && own[a][way[a][item[a]]] >= 0) item[a]++;
        for (int q = 0, z = 999; q < 4; q++) { int w = apart[step[i][q]][way[a][item[a]]]; if (w < z) { z = w; d = q; } }
      } else {
        int o[4], m = 0, p[4], k = 0, nose[4] = {0, 0, 0, 0}, free = 1;
        for (int b = 0; b < K; b++) if (b != a && apart[i][told[b]] <= 4) free = 0;
        for (int f = old; f < nf; f++) {
          int r = fw[f] < 0 || fw[f] == a ? 8 : guest[f] == a && free ? 12 : 0;
          if (r) for (int q = 0; q < 4; q++) { int w = r + 1 - apart[step[i][q]][fc[f]]; if (w > 0) nose[q] += w; }
        }
        for (int q = 0; q < 4; q++) if (t - own[a][step[i][q]] > FADE) o[m++] = q;
        if (!m) for (; m < 4; m++) o[m] = m;
        for (int q = 0; q < m; q++) { int j = step[i][o[q]]; if (t - heard[j] > FADE && t - own[a][j] > FADE) p[k++] = o[q]; }
        d = choose(k ? p : o, k ? k : m, nose, head[a], lot[(t - 1) * K + a]);
      }
      head[a] = d; to[a] = step[i][slip ? (d + slip[(t - 1) * K + a]) % 4 : d];
    }
    for (int a = 0; a < K; a++) { int i = pos[a] = to[a]; own[a][i] = t; seen[i] = 1; if (early || t > turn) { heard[i] = t; told[a] = i; sent++; } }
    for (int a = 0; a < K; a++) {
      int i = pos[a]; if (!left[i]) continue;
      left[i] = 0; found++; fc[nf] = i; ft[nf] = t; fw[nf] = a; guest[nf] = -1;
      if (t > turn) {
        int c = 0, g = -1; for (int f = nf; f >= 0 && ft[f] >= t - FADE; f--) c += (fw[f] == a || fw[f] < 0) && apart[i][fc[f]] <= 4;
        if (c >= 2) { for (int b = 0; b < K; b++) if (b != a && (g < 0 || apart[i][told[b]] < apart[i][told[g]])) g = b; guest[nf] = g; sent++; }
      }
      nf++;
    }
    if (t == turn) {
      out[3] = found;
      for (int i = 0; i < n * n; i++) if (seen[i]) { out[2]++; for (int d = 0; d < 4; d += 2) { int j = step[i][d]; if (seen[j]) { out[4]++; out[5] += targets[i] && !left[i] && targets[j] && !left[j]; } } }
    }
  }
  out[0] = found; out[1] = sent;
}

void batch(const uint8_t *targets, const double *lot, const int8_t *slip, int maps, int K, int T, const int *turn, const int *early, int arms, int32_t *out) {
  written(K, T);
  for (int m = 0; m < maps; m++) for (int r = 0; r < arms; r++)
    run(targets + (size_t)m * n * n, K, T, lot + (size_t)m * T * K, slip ? slip + (size_t)m * T * K : 0, turn[r], early[r], out + ((size_t)m * arms + r) * OUT);
}
