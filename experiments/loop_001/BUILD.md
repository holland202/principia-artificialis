# LOOP-001 · CPU build record

**2026-12-31 · owner-reported compilation only · development evidence.** An initial copy failed because the source file could not be found. No build ran in that attempt. On retry both checks printed OK and the build reached the link step. Failed optional feature checks and the warning about the default CPU flags remain relevant to later portability checks.

## Identity

- [Probe](LOOP-001-Termux.sh) as transferred, MD5 `07f48461073a51dd417afd78bd7faf36` and SHA-256 `f8d38245ba61fd177bf57e1a18a101372e5462176bb34e7d3f3eb74b8407ea44`.
- [Source commit](https://github.com/shan18/llama.cpp/commit/98738892f86939ae07284cf42bee617f5e3fa748). CPU backend, Release build.
- The operator used `bash "$f" build` with `f=LOOP-001-Termux.sh` in Termux home after checking the transfer.

## Selected verbatim output

These are nonconsecutive excerpts. The complete terminal history, local paths, system inventory, binary and local build manifest are excluded.

```text
LOOP-001-Termux.sh: OK
LOOP-001-Termux.sh: OK
HEAD is now at 9873889 Merge branch 'rectangular-gdn' into nemotron-academia
-- Including CPU backend
-- Performing Test HAVE_SVE - Failed
-- Performing Test HAVE_FP16_VECTOR_ARITHMETIC - Failed
-- Performing Test HAVE_SME - Failed
[ 97%] Built target llama
[100%] Linking CXX executable loop_probe
[100%] Built target loop_probe
Build completed. Only the weights action can fetch the checkpoint.
```

The last line comes after the script checks that the executable exists and writes a local manifest. A numeric exit status and an independent binary digest were not provided. No model load, device inference, repeatability measurement or study verdict follows from the build. Preserve any runtime error separately.

## Local development replay

The host checks used Python 3.12.16, GCC 14.2.0, the pinned headers and the test double in this directory. Shell syntax, both Python commands and the byte comparison with [the synthetic output](dev/RESULTS.txt) exited 0. No phone logs enter that file.

The operator controls local retention and deletion. Only selected build lines and checks on public source files are recorded here. No personal data from participants are needed for the planned measurement.

ChatGPT (OpenAI GPT-6) selected the excerpts from Chad Holland’s supplied output. Human direction only. Chad ran the build, with no claim of independent human code validation or editorial review. Chad retains release responsibility.
