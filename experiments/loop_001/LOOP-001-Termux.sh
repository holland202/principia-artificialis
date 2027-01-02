#!/data/data/com.termux/files/usr/bin/bash
# LOOP-001 | phone preflight, not an experiment. Written by ChatGPT (OpenAI GPT-6)
# at Chad Edward Holland's direction. Human review pending. No telemetry or upload.
# Inspect this file first. Each action is separate. No MMLU data are accepted.
set -euo pipefail
umask 077
export LC_ALL=C
root="$HOME/loop001-preflight"
src="$root/llama.cpp"
pin=98738892f86939ae07284cf42bee617f5e3fa748
revision=c79ffdd62924c4dd80f1dd3bb3533280125e1920
file=NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4.gguf
model="$root/$file"
url="https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4-GGUF/resolve/$revision/$file"
digest=aaead52ec3c5552a924b49994b89ed8b94c36cdec750f08582c03bc1a4551715
bytes=4640014912
case $# in 0) set -- check;; 1) :;; *) echo 'Use one action only.'; exit 2;; esac
stop() { echo "STOP  $*" >&2; exit 1; }
space() { df -Pk "$HOME" | awk 'END {print $4}'; }
check_file() {
    [[ -f "$1" && ! -L "$1" ]] || stop "No regular model file"
    [[ $(wc -c < "$1") -eq "$bytes" ]] || stop "File has wrong size"
    printf '%s  %s\n' "$digest" "$1" | sha256sum -c - || stop "Wrong model SHA-256. Keep this file separate."
}
if [[ "$1" == check ]]; then
    echo 'LOOP-001 • read-only check • no network or installation'
    printf 'Machine  '; uname -m
    printf 'Free KiB  '; space
    if [[ -r /proc/meminfo ]]; then grep -E '^(MemTotal|MemAvailable):' /proc/meminfo || :; fi
    if [[ $(space) -lt 8000000 && ! -f "$model" && ! -f "$HOME/dory-nvfp4.gguf" ]]; then echo 'Consider freeing space before a new download (about 8 GB free recommended).'; fi
    for tool in git cmake clang++ make curl sha256sum md5sum; do
        if command -v "$tool" >/dev/null 2>&1; then printf 'Found   %s\n' "$tool"; else printf 'Missing %s\n' "$tool"; fi
    done
    echo 'Packages if needed in Termux: pkg install -y git cmake clang make libandroid-spawn openssl curl'
    echo 'Other actions in order: build, weights, smoke. The weights action can download 4.64 GB. No study command.'
    exit 0
fi
case "$1" in build|weights|smoke) ;; *) stop 'Expected check, build, weights or smoke';; esac
[[ "$(uname -m)" == aarch64 && ( -n "${TERMUX_VERSION:-}" || "${PREFIX:-}" == */com.termux/files/usr ) ]] || stop 'Expected aarch64 Termux'
[[ ! -L "$root" ]] || stop 'Unexpected symlink'
mkdir -p "$root"
if [[ ! -e "$root/.loop001" ]]; then
    [[ -z "$(ls -A "$root")" ]] || stop 'Existing directory is not managed by this preflight'
    printf '%s\n' "$pin" > "$root/.loop001"
fi
[[ $(cat "$root/.loop001") == "$pin" ]] || stop 'Directory belongs to another build'
if [[ "$1" == build ]]; then
    for tool in git cmake clang++ make; do command -v "$tool" >/dev/null || stop "Missing $tool"; done
    if [[ ! -d "$src/.git" ]]; then
        [[ ! -e "$src" ]] || stop 'Existing non-Git source path'
        git init -q "$src"
    fi
    if ! git -C "$src" rev-parse --verify HEAD >/dev/null 2>&1; then
        git -C "$src" fetch --depth 1 https://github.com/shan18/llama.cpp.git "$pin"
        git -C "$src" checkout --detach "$pin"
    fi
    [[ $(git -C "$src" rev-parse HEAD) == "$pin" && -z $(git -C "$src" status --porcelain) ]] || stop 'Wrong revision or local changes'
    mkdir -p "$root/probe"
    cat > "$root/probe/CMakeLists.txt" <<'CMAKE_EOF'
cmake_minimum_required(VERSION 3.18)
project(Loop001Probe LANGUAGES C CXX)
add_subdirectory("../llama.cpp" dory EXCLUDE_FROM_ALL)
add_executable(loop_probe probe.cpp)
target_compile_features(loop_probe PRIVATE cxx_std_17)
target_link_libraries(loop_probe PRIVATE llama)
CMAKE_EOF
    cat > "$root/probe/probe.cpp" <<'CPP_EOF'
// LOOP-001 DEV ONLY. No external prompts, dataset, labels, sampling, or study verdicts.
#include "llama.h"
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

static void require(bool b, const char *s) {
    if (!b) throw std::runtime_error(s);
}
static std::vector<llama_token> encode(const llama_vocab *v,const std::string &s) {
    std::vector<llama_token> a(1024);
    int n = llama_tokenize(v,s.data(),int(s.size()),a.data(),int(a.size()),true,true);
    require(n>0 && n<=int(a.size()),"tokenize failed");
    a.resize(n);
    return a;
}
static int meta(const llama_model *m, const char *key) {
    char s[64]={};
    int n=llama_model_meta_val_str(m,key,s,sizeof(s));
    require(n>0 && n<64,"Dory layer metadata missing");
    size_t end=0;
    const int a=std::stoi(s,&end);
    require(end==std::strlen(s) && a>=0 && a<1024,"invalid Dory layer count");
    return a;
}
static void probe(const char *file,int k) {
    llama_model_kv_override kv[3]{};
    kv[0].tag=LLAMA_KV_OVERRIDE_TYPE_INT;
    std::strcpy(kv[0].key,"dory2.num_loops"); kv[0].val_i64=k;
    kv[1].tag=LLAMA_KV_OVERRIDE_TYPE_STR;
    std::strcpy(kv[1].key,"dory2.recurrent_kv_cache_mode");
    std::strcpy(kv[1].val_str,"last_loop");
    auto mp=llama_model_default_params();
    mp.n_gpu_layers=0; mp.kv_overrides=kv;
    using M=std::unique_ptr<llama_model,decltype(&llama_model_free)>;
    M model(llama_model_load_from_file(file,mp),llama_model_free);
    require(bool(model),"model load failed");
    const auto *m=model.get();
    char arch[64]={};
    require(llama_model_meta_val_str(m,"general.architecture",arch,sizeof(arch))==5 &&
            std::string(arch)=="dory2","wrong model architecture");
    int rec=meta(m,"dory2.recurrent_layer_count");
    require(rec>0,"no recurrent block");
    int expected=meta(m,"dory2.input_layer_count")+k*rec+meta(m,"dory2.output_layer_count");
    std::printf("\nDEV_ONLY loops=%d expected_n_layer_all=%d cache=last_loop\n",k,expected);
    std::fflush(stdout);
    const auto *v=llama_model_get_vocab(m);
    require(v!=nullptr,"no vocabulary");
    const std::string p="<|im_start|>system\nAnswer the question with exactly one letter: A, B, C or D.<|im_end|>\n"
        "<|im_start|>user\nWhich number is two plus two?\nA. 1\nB. 2\nC. 4\nD. 7<|im_end|>\n"
        "<|im_start|>assistant\n<think></think>\nAnswer:";
    auto tokens=encode(v,p);
    require(tokens.size()<256,"toy prompt longer than expected");
    std::array<llama_token,4> ids{};
    std::set<llama_token> used;
    const int n=llama_vocab_n_tokens(v);
    for(int i=0;i<4;++i) {
        auto t=encode(v,p+" "+char('A'+i));
        require(t.size()==tokens.size()+1 && std::equal(tokens.begin(),tokens.end(),t.begin()),
                "letter is not one extra token with this prefix");
        ids[i]=t.back();
        require(ids[i]>=0 && ids[i]<n && used.insert(ids[i]).second,"bad or duplicate option ID");
    }
    std::printf("prefix_tokens=%zu ids_ABCD=%d,%d,%d,%d\n",tokens.size(),ids[0],ids[1],ids[2],ids[3]);
    std::fflush(stdout);
    auto cp=llama_context_default_params();
    cp.n_ctx=4096; cp.n_batch=512; cp.n_ubatch=256; cp.n_seq_max=1;
    cp.n_threads=6; cp.n_threads_batch=6; cp.offload_kqv=false; cp.op_offload=false;
    using C=std::unique_ptr<llama_context,decltype(&llama_free)>;
    C ctx(llama_init_from_model(model.get(),cp),llama_free);
    require(bool(ctx),"context allocation failed");
    auto *c=ctx.get();
    require(llama_n_ctx(c)==4096 && llama_get_memory(c)!=nullptr,"context mismatch");
    using B=std::unique_ptr<llama_batch_ext,decltype(&llama_batch_ext_free)>;
    B batch(llama_batch_ext_init(c),llama_batch_ext_free);
    require(bool(batch),"batch allocation failed");
    std::array<double,4> base{};
    bool same=true;
    for(int trial=1;trial<=3;++trial) {
        llama_memory_clear(llama_get_memory(c),true);
        auto *b=batch.get();
        llama_batch_ext_clear(b);
        for(int i=0;i<int(tokens.size());++i) {
            int row=llama_batch_ext_add_token(b,0,tokens[i]);
            llama_pos pos=i;
            require(row==i && llama_batch_ext_set_pos(b,row,&pos),"batch position failed");
        }
        require(llama_batch_ext_set_output_logits(b,int(tokens.size())-1,true),"no output requested");
        const auto start=std::chrono::steady_clock::now();
        require(llama_process(c,LLAMA_PROCESS_TYPE_DECODE,b)==0,"decode failed");
        const float *z=llama_get_logits_ith(c,-1);
        require(z!=nullptr,"no logits returned");
        const double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        for(int i=0;i<n;++i) require(std::isfinite(z[i]),"nonfinite vocabulary score");
        std::array<double,4> a{};
        for(int i=0;i<4;++i) a[i]=z[ids[i]];
        if (trial==1) base=a;
        same=same && base==a;
        const double mx=*std::max_element(a.begin(),a.end());
        const double vx=*std::max_element(z,z+n);
        double sum=0,total=0;
        for(double x:a) sum+=std::exp(x-mx);
        for(int i=0;i<n;++i) total+=std::exp(double(z[i])-vx);
        std::printf("trial=%d logits_ABCD=",trial);
        for(double x:a) std::printf(" %.9g",x);
        std::printf(" conditional_ABCD=");
        for(double x:a) std::printf(" %.9g",std::exp(x-mx)/sum);
        std::printf(" mass=%.10g max=%c tie=%d seconds=%.4f\n",sum*std::exp(mx-vx)/total,
            char('A'+std::distance(a.begin(),std::max_element(a.begin(),a.end()))),
            int(std::count(a.begin(),a.end(),mx)>1),sec);
        std::fflush(stdout);
    }
    require(same,"the three raw four-choice vectors differ; preserve log and review noise");
    std::puts("DEV_ONLY three vectors identical");
}
int main(int argc,char **argv) {
    if(argc!=3 || std::strlen(argv[2])!=1 || argv[2][0]<'1' || argv[2][0]>'4') return 2;
    llama_backend_init();
    int rc=0;
    try {probe(argv[1],argv[2][0]-'0');}
    catch(const std::exception&e) {std::fprintf(stderr,"STOP %s\n",e.what());rc=1;}
    llama_backend_free();
    return rc;
}
CPP_EOF
    cmake -S "$root/probe" -B "$root/build" -G "Unix Makefiles" \
       -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
       -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=OFF \
       -DLLAMA_BUILD_TOOLS=OFF -DLLAMA_BUILD_COMMON=OFF -DLLAMA_BUILD_APP=OFF \
       -DGGML_CPU=ON -DGGML_OPENMP=OFF -DGGML_VULKAN=OFF -DGGML_CUDA=OFF \
       -DGGML_METAL=OFF -DGGML_OPENCL=OFF -DGGML_HEXAGON=OFF \
       -DGGML_BACKEND_DL=OFF -DGGML_BLAS=OFF -DBUILD_SHARED_LIBS=OFF
    cmake --build "$root/build" --target loop_probe -j 2
    [[ -x "$root/build/loop_probe" ]] || stop 'No executable in expected location'
    sha256sum "$(realpath "$0")" "$root/probe/probe.cpp" "$root/probe/CMakeLists.txt" "$root/build/loop_probe" > "$root/build-manifest.sha256"
    echo 'Build completed. Only the weights action can fetch the checkpoint.'
    exit 0
fi
[[ -f "$root/build-manifest.sha256" ]] || stop 'Run build first'
sha256sum -c "$root/build-manifest.sha256"
[[ $(git -C "$src" rev-parse HEAD) == "$pin" && -z $(git -C "$src" status --porcelain) ]] || stop 'Wrong revision or local changes'
if [[ ! -f "$model" && -f "$HOME/dory-nvfp4.gguf" ]]; then model="$HOME/dory-nvfp4.gguf"; fi
if [[ "$1" == weights ]]; then
    if [[ ! -f "$model" ]]; then
        part="$model.part"
        [[ ! -L "$part" ]] || stop 'Unexpected partial file'
        have=0
        if [[ -e "$part" ]]; then have=$(wc -c < "$part"); fi
        [[ "$have" -le "$bytes" ]] || stop 'Partial file larger than expected'
        if [[ "$have" -lt "$bytes" ]]; then
            (( $(space) * 1024 > bytes-have+536870912 )) || stop 'Insufficient free storage for model and 512 MiB reserve'
            echo 'Downloading from the NVIDIA Hugging Face repository. A failed transfer can be resumed with weights.'
            curl --fail --location --proto '=https' --proto-redir '=https' --retry 3 --continue-at - --output "$part" "$url"
        fi
        check_file "$part"
        mv -n -- "$part" "$model"
    fi
    check_file "$model"
    md5sum "$model"
    exit 0
fi
check_file "$model"
out=$(mktemp -d "$root/smoke.XXXXXXXX")
echo "Local log directory  $out"
{
  printf 'Source %s\nModel %s\nSHA256 %s\n' "$pin" "$revision" "$digest"
  date -u '+%FT%TZ'
  uname -m
  clang++ --version | head -n 1
  sha256sum "$root/build/loop_probe" | cut -d' ' -f1
} > "$out/metadata.txt"
for k in 2 1 3 4; do
    log="$out/loop-$k.log"
    echo "Checking $k loops with the same toy question three times."
    "$root/build/loop_probe" "$model" "$k" > "$log" 2>&1 || { tail -n 12 "$log"; stop "Check $log"; }
    grep -Eq "Using metadata override .*'dory2[.]num_loops' = ${k}$" "$log" || stop "No loop override evidence in $log"
    grep -Eq "Using metadata override .*'dory2[.]recurrent_kv_cache_mode' = last_loop$" "$log" || stop "No cache override evidence in $log"
    n=$(sed -n 's/^DEV_ONLY loops=[1-4] expected_n_layer_all=\([0-9][0-9]*\) cache=last_loop$/\1/p' "$log")
    [[ "$n" =~ ^[0-9]+$ ]] && grep -Eq "n_layer_all += +$n$" "$log" || stop "Effective layer count not confirmed for $k"
    [[ $(grep -c '^trial=' "$log") -eq 3 ]] && grep -q '^DEV_ONLY three vectors identical$' "$log" || stop 'Incomplete log'
    grep -E '^(DEV_ONLY|prefix_tokens|trial=)' "$log" | tee -a "$out/summary.txt"
done
[[ $(grep '^prefix_tokens=' "$out/summary.txt" | sort -u | wc -l) -eq 1 ]] || stop 'Token IDs or prompt lengths differ'
[[ $(grep '^trial=1 ' "$out/summary.txt" | cut -d' ' -f3-6 | sort -u | wc -l) -ge 2 ]] || stop 'All four settings gave identical logits. Inspect overrides.'
echo "DEV_ONLY • four loop settings completed. Check the four max letters and masses in $out/summary.txt. Expected toy letter C. No benchmark run."
