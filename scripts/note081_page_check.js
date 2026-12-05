// note081 P11 check: runs receipt.html's OWN worker source under Node + Pyodide 0.29.0,
// the build the page loads, and checks the note's corpus fingerprint against RECORDED.
// Not a browser run: the page's DOM and the Web Worker host are stand-ins here (M4).
// Usage: npm i pyodide@0.29.0 && node scripts/note081_page_check.js receipt.html .
// Exit 0 only if every example prints and the corpus digest equals RECORDED.
const fs = require("fs"), path = require("path");
const html = fs.readFileSync(process.argv[2], "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
const main = scripts[scripts.length - 1];
new Function(main);                                   // syntax check of the page script
console.log("page script parses");
const a = main.indexOf("const WORKER = `") + "const WORKER = ".length;
const b = main.indexOf("`;", a);
const workerSrc = eval(main.slice(a, b + 1));         // the template literal, as the page builds it
const msgs = [];
const self = { postMessage: (m) => msgs.push(m) };
const importScripts = () => { globalThis.loadPyodide = require("pyodide").loadPyodide; };
eval(workerSrc);                                       // defines self.onmessage
const S = path.join(process.argv[3], "scripts");
const files = Object.fromEntries(["receipt.py", "note081_corpus.py", "note081_reference.py"].map((f) => [f, fs.readFileSync(path.join(S, f), "utf8")]));
if (process.argv.includes("--sabotage")) {
  // sabotage: one mutation operator made a no-op (< stays <). A changed engine must not reproduce RECORDED.
  const before = files["receipt.py"];
  files["receipt.py"] = before.replace("ast.Lt: ast.LtE", "ast.Lt: ast.Lt");
  if (files["receipt.py"] === before) { console.error("sabotage site not found"); process.exit(2); }
  console.log("SABOTAGE: COMPARE < -> <= disabled in the engine passed to the page worker");
}
const wait = async (type) => { for (let i = 0; i < 600; i++) { const m = msgs.find((x) => x.type === type || x.type === "fail"); if (m) { msgs.splice(msgs.indexOf(m), 1); return m; } await new Promise((r) => setTimeout(r, 100)); } throw new Error("timeout " + type); };
(async () => {
  await self.onmessage({ data: { type: "init", base: path.dirname(require.resolve("pyodide")) + "/", files } });
  console.log("ready:", JSON.stringify(await wait("ready")));
  const CODE = main.match(/const CODE = `([\s\S]*?)`;/)[1];
  for (const ex of ["ai", "happy", "edge"]) {
    const tests = main.match(new RegExp(ex + ": \\[CODE, `([\\s\\S]*?)`\\]"))[1];
    await self.onmessage({ data: { type: "receipt", code: CODE, tests } });
    const m = await wait("receipt"); const o = JSON.parse(m.out);
    console.log(ex, o.r.status, o.r.killed + "/" + o.r.mutants, o.r.ci95, "text lines:", o.text.split("\n").length);
  }
  await self.onmessage({ data: { type: "receipt", code: "def f(x):\n    return x\n", tests: "def helper():\n    pass\n" } });
  console.log("no tests:", JSON.parse((await wait("receipt")).out).r.status);
  await self.onmessage({ data: { type: "repro" } });
  const r = await wait("repro"); const o = JSON.parse(r.out || "{}");
  console.log("repro:", r.type, o.digest, o.digest === o.recorded ? "MATCHES RECORDED" : "DIFFERS", JSON.stringify(o.controls));
  if (r.type !== "repro" || o.digest !== o.recorded) process.exit(1);
})().catch((e) => { console.error("FAILED", e); process.exit(1); });
