// TEST DOUBLE ONLY. ChatGPT (OpenAI GPT-6) for Chad Holland. No weights or inference.
// This translation unit is used only by test_probe.py. Never link it into a phone build.
#include "llama.h"
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

static int loops, count, passes, clears, output;
static std::string issue() { const char *s=std::getenv("LOOP_FIXTURE"); return s ? s : ""; }
static bool fault(const char *s) {return issue()==s;}
struct llama_model {};
struct llama_context {};
struct llama_vocab {};
struct llama_batch_ext {};
struct llama_memory_i {};
static llama_model model;
static llama_context ctx;
static llama_vocab vocab;
static llama_batch_ext batch;
static llama_memory_i mem;
void llama_backend_init() {}
void llama_backend_free() {}
llama_model_params llama_model_default_params() { return {}; }
llama_context_params llama_context_default_params() { return {}; }
llama_model *llama_model_load_from_file(const char *path,llama_model_params p) {
    if(std::string(path)!="SYNTHETIC" || !p.kv_overrides || p.n_gpu_layers) return nullptr;
    auto *k=p.kv_overrides;
    if(std::string(k[0].key)!="dory2.num_loops" || k[0].tag!=LLAMA_KV_OVERRIDE_TYPE_INT ||
       std::string(k[1].key)!="dory2.recurrent_kv_cache_mode" ||
       k[1].tag!=LLAMA_KV_OVERRIDE_TYPE_STR || std::string(k[1].val_str)!="last_loop" ||
       k[2].key[0]) return nullptr;
    loops=int(k[0].val_i64);
    if(!fault("missing_loop")) std::fprintf(stderr,"fixture: Using metadata override (  int) 'dory2.num_loops' = %d\n",loops);
    if(!fault("missing_kv")) std::fprintf(stderr,"fixture: Using metadata override (  str) 'dory2.recurrent_kv_cache_mode' = last_loop\n");
    std::fprintf(stderr,"fixture: n_layer_all           = %d\n",4+loops*3+int(fault("bad_depth")));
    return &model;
}
void llama_model_free(llama_model *) {}
int32_t llama_model_meta_val_str(const llama_model*,const char *k,char *b,size_t size) {
    std::string key(k);
    if(key=="general.architecture") return std::snprintf(b,size,"%s",fault("arch")?"other":"dory2");
    if(key=="dory2.recurrent_layer_count") return std::snprintf(b,size,"%d",fault("empty")?0:3);
    if(key=="dory2.input_layer_count" || key=="dory2.output_layer_count") return std::snprintf(b,size,"2");
    return -1;
}
const llama_vocab *llama_model_get_vocab(const llama_model *) { return &vocab; }
int32_t llama_vocab_n_tokens(const llama_vocab *) {return 7;}
int32_t llama_tokenize(const llama_vocab *,const char *p,int32_t n,llama_token *t,int32_t limit,bool add,bool parse) {
    if(!add || !parse || limit<4 || n<2) return -1;
    t[0]=0; t[1]=1;
    if(p[n-1]==':') return 2;
    if(p[n-2]!=' ' || p[n-1]<'A' || p[n-1]>'D') return -1;
    t[2]=fault("duplicate")?2:p[n-1]-'A'+2;
    if(fault("tail")) t[0]=1;
    if(fault("multiple")) {t[3]=2; return 4;}
    return 3;
}
llama_context *llama_init_from_model(llama_model *,llama_context_params c) {
    if(c.n_ctx!=4096 || c.n_threads!=6 || c.n_threads_batch!=6 || c.offload_kqv || c.op_offload) return nullptr;
    return &ctx;
}
uint32_t llama_n_ctx(const llama_context *) {return fault("context")?2048:4096;}
llama_memory_t llama_get_memory(const llama_context *) {return &mem;}
void llama_memory_clear(llama_memory_t,bool data) {if(data) ++clears;}
void llama_free(llama_context *) {}
llama_batch_ext *llama_batch_ext_init(llama_context *) {return &batch;}
void llama_batch_ext_free(llama_batch_ext *) {}
void llama_batch_ext_clear(llama_batch_ext *) {count=0; output=-1;}
int32_t llama_batch_ext_add_token(llama_batch_ext *,llama_seq_id s,llama_token t) {
    if(s!=0 || t!=count) return -1;
    return count++;
}
bool llama_batch_ext_set_pos(llama_batch_ext *,int32_t j,const llama_pos *pos) {return j==*pos;}
bool llama_batch_ext_set_output_logits(llama_batch_ext *,int32_t j,bool on) {output=j; return on;}
int32_t llama_process(llama_context *,llama_process_type tp,llama_batch_ext *) {
    ++passes;
    return (tp==LLAMA_PROCESS_TYPE_DECODE && count==2 && clears==passes && output==1 && !fault("decode"))?0:1;
}
float *llama_get_logits_ith(llama_context *,int32_t j) {
    if(j!=-1 || fault("null")) return nullptr;
    static float a[]={1,0,-2,0,1,-1,0};
    a[4]=fault("flat")?1:float(loops);
    if(fault("tie")) a[3]=a[4];
    if(fault("noise") && passes==2) a[2]=0.01f;
    if(fault("nonfinite")) a[0]=NAN;
    if(fault("lowmass")) a[6]=20;
    return a;
}
