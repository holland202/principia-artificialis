# Dory2.0 4B in Termux: seven steps

**Status: NOT RUN on a phone.** I checked the commands against the source code and NVIDIA's instructions for Mac and Linux. NVIDIA doesn't describe Android.

You need Wi-Fi, about 8 GB of free storage and a charger. Paste one command at a time. If one ends with an error, stop and send me its last lines.

**1. Install the tools**

```bash
pkg install -y git cmake clang make libandroid-spawn openssl curl
```

**2. Get NVIDIA's version of llama.cpp, exactly the state that NVIDIA names**

```bash
mkdir -p ~/llama-dory && cd ~/llama-dory && git init -q && git fetch --depth 1 https://github.com/shan18/llama.cpp.git 98738892f86939ae07284cf42bee617f5e3fa748 && git checkout -q FETCH_HEAD
```

**3. Prepare the build**

```bash
cd ~/llama-dory && HF_UI_VERSION=b12110 cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_APP=OFF -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=ON
```

**4. Build it.** Leave the phone on the charger with the screen on.

```bash
cd ~/llama-dory && cmake --build build --target llama-server -j 4
```

**5. Download NVIDIA's 4-bit file, 4.64 GB.** If it breaks off, paste the same command again and it goes on.

```bash
curl -L -C - -o ~/dory-nvfp4.gguf https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4-GGUF/resolve/main/NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4.gguf
```

**6. Check the file.** It must print `OK`.

```bash
echo "aaead52ec3c5552a924b49994b89ed8b94c36cdec750f08582c03bc1a4551715  $HOME/dory-nvfp4.gguf" | sha256sum -c
```

**7. Start it with two loops**

```bash
~/llama-dory/build/bin/llama-server -m ~/dory-nvfp4.gguf --alias dory --host 127.0.0.1 --port 8080 -t 6 --ctx-size 4096 --parallel 1 --jinja --reasoning off --temp 1.0 --top-p 0.95 --top-k 0 --min-p 0 --override-kv "dory2.num_loops=int:2,dory2.recurrent_kv_cache_mode=str:last_loop"
```

When it says that the server is listening, open http://127.0.0.1:8080 in the phone's browser and write to it. The page works only on your phone.

To change the loops, press Ctrl and C in Termux, change `int:2` to `int:1` or `int:4` and start it again. More loops are slower.

If Android closes Termux in step 7, the memory ran out. Close other apps and use `--ctx-size 2048`.
