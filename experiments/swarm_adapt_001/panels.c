/* SWARM-ADAPT-001, panel B of docs/SWARM-ADAPT-001_PREREG.md: the walk of room.c (silent before the turn), written out once more so that it also says what
   happened before the turn and counts visits and calls apart. room.c is frozen and compiled in unchanged; panels.py compares every walk of every map with it.
   cc -O3 -shared -fPIC -o panels.so panels.c */
#include "room.c"
#define WALK 8

/* cut: the tick at which the group could turn. out: targets found, visits told, calls, and at the cut: cells visited, targets found, neighbouring pairs of visited
   cells, pairs with a find in both, cells in the reports of all walkers together. went, headed, took: one entry per tick and walker up to the cut: the direction
   it moved, the direction it meant, whether it took a target. at: where each walker stood at the cut */
static void walked(const uint8_t *targets, int K, int T, const double *lot, const int8_t *slip, int turn, int cut, int32_t *out, int8_t *went, int8_t *headed, int8_t *took, int16_t *at) {
  static int own[WALKERS][CELLS], heard[CELLS]; static uint8_t left[CELLS], seen[CELLS];
  int pos[WALKERS], head[WALKERS], told[WALKERS], item[WALKERS], fc[FINDS], ft[FINDS], fw[FINDS], guest[FINDS], nf = 0, old = 0;
  memcpy(left, targets, n * n); memset(seen, 0, n * n); seen[start] = 1; for (int q = 0; q < WALK; q++) out[q] = 0;
  for (int i = 0; i < n * n; i++) { heard[i] = NEVER; for (int a = 0; a < K; a++) own[a][i] = NEVER; }
  heard[start] = 0; for (int a = 0; a < K; a++) { pos[a] = told[a] = start; head[a] = -1; item[a] = 1; own[a][start] = 0; }
  out[7] = K;                                                                                      /* the start stands in every report */
  if (left[start]) { left[start] = 0; out[0]++; fc[nf] = start; ft[nf] = 0; fw[nf] = guest[nf] = -1; nf++; }
  for (int t = 1; t <= T; t++) {
    int to[WALKERS]; while (old < nf && ft[old] < t - FADE) old++;
    for (int a = 0; a < K; a++) {
      int i = pos[a], d = 0, z0 = (t - 1) * K + a;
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
        d = choose(k ? p : o, k ? k : m, nose, head[a], lot[z0]);
      }
      int end = slip ? (d + slip[z0]) % 4 : d;
      head[a] = d; to[a] = step[i][end]; if (t <= cut) { headed[z0] = d; went[z0] = end; }
    }
    for (int a = 0; a < K; a++) {
      int i = pos[a] = to[a]; if (t <= cut && own[a][i] < 0) out[7]++;
      own[a][i] = t; seen[i] = 1; if (t > turn) { heard[i] = t; told[a] = i; out[1]++; }
    }
    for (int a = 0; a < K; a++) {
      int i = pos[a]; if (t <= cut) took[(t - 1) * K + a] = left[i];
      if (!left[i]) continue;
      left[i] = 0; out[0]++; fc[nf] = i; ft[nf] = t; fw[nf] = a; guest[nf] = -1;
      if (t > turn) {
        int c = 0, g = -1; for (int f = nf; f >= 0 && ft[f] >= t - FADE; f--) c += (fw[f] == a || fw[f] < 0) && apart[i][fc[f]] <= 4;
        if (c >= 2) { for (int b = 0; b < K; b++) if (b != a && (g < 0 || apart[i][told[b]] < apart[i][told[g]])) g = b; guest[nf] = g; out[2]++; }
      }
      nf++;
    }
    if (t == cut) {
      out[4] = out[0]; for (int a = 0; a < K; a++) at[a] = pos[a];
      for (int i = 0; i < n * n; i++) if (seen[i]) { out[3]++; for (int d = 0; d < 4; d += 2) { int j = step[i][d]; if (seen[j]) { out[5]++; out[6] += targets[i] && !left[i] && targets[j] && !left[j]; } } }
    }
  }
}

void record(const uint8_t *targets, const double *lot, const int8_t *slip, int maps, int K, int T, const int *turn, int arms, int cut, int32_t *out, int8_t *went, int8_t *headed, int8_t *took, int16_t *at) {
  written(K, T);
  for (int m = 0; m < maps; m++) for (int r = 0; r < arms; r++) {
    size_t z = (size_t)m * arms + r, q = z * cut * K;
    walked(targets + (size_t)m * n * n, K, T, lot + (size_t)m * T * K, slip ? slip + (size_t)m * T * K : 0, turn[r], cut, out + z * WALK, went + q, headed + q, took + q, at + z * K);
  }
}
