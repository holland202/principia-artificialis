// C++17. A single thread transposes exactly the same matrix in every trial.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <random>
#include <utility>
#include <vector>

using namespace std;
constexpr int n = 1024;
using Word = uint32_t;

void transpose(const Word* in, Word* out, int h, int w) {
    for (int row = 0; row < n; row += h)
        for (int col = 0; col < n; col += w)
            for (int i = row; i < min(n, row+h); ++i)
                for (int j = col; j < min(n, col+w); ++j)
                    out[j*n+i] = in[i*n+j];
}

int main() {
    vector<Word> in(n*n), out(n*n);
    for (int k=0; k<n*n; ++k) in[k] = Word(k)*2654435761u + 7u;
    vector<pair<int,int>> tiles;
    const int grid[] = {4,8,12,16,24,32,48,64};
    for (auto h : grid) for (auto w : grid) tiles.emplace_back(h,w);
    mt19937 rng(20261222);
    cout << "split,sweep,order,rows,cols,ns,checked_elements\n";
    for (int sweep = -1; sweep < 18; ++sweep) {
        shuffle(tiles.begin(), tiles.end(), rng);
        int order = 0;
        for (auto [h,w] : tiles) {
            fill(out.begin(), out.end(), 0u);
            const auto begin = chrono::steady_clock::now();
            transpose(in.data(),out.data(),h,w);
            const auto end = chrono::steady_clock::now();
            auto ns = chrono::duration_cast<chrono::nanoseconds>(end-begin).count();
            for (int j=0; j<n; ++j) for (int i=0; i<n; ++i) {
                if (out[j*n+i] != in[i*n+j]) {
                    cerr << "Verification failed for " << h << " x " << w << "\n";
                    return 1;
                }
            }
            if (sweep >= 0)
                cout << (sweep<9?"search":"holdout") << ',' << sweep%9 << ','
                     << order++ << ',' << h << ',' << w << ',' << ns << ',' << n*n << '\n';
        }
    }
}
