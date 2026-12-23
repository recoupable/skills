// Full render on parallel 8-vCPU sandboxes. Run from the film folder:
//   node --env-file=<env file> gen/render.mjs [--workers 8] [--samples 16] [--res 75] [--only 3,5]
// Writes segments/segK.mp4 and logs each worker's cost. --only re-renders the named segments with the same split.
import fs from "node:fs";
import { create, install, ledger, pull, push, sh } from "./lib.mjs";
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const N = +arg("--workers", 8), SAMPLES = +arg("--samples", 16), RES = +arg("--res", 75), only = arg("--only", "");
const NF = +fs.readFileSync("perf.py", "utf8").match(/^FPS, NF, END = \d+, (\d+)/m)[1], per = Math.ceil(NF / N);
const t0 = Date.now(), wait = (ms) => new Promise((r) => setTimeout(r, ms));
const rt = async (fn, n = 5) => { for (let i = 1; ; i++) try { return await fn(); } catch (e) { if (i >= n) throw e; await wait(5e3 * i); } };
fs.mkdirSync("segments", { recursive: true });

async function worker(k) {
  const first = k * per, last = Math.min(NF, first + per) - 1, started = Date.now();
  const log = (m) => console.log(`[${((Date.now() - t0) / 1000).toFixed(0).padStart(4)}s w${k}] ${m}`);
  const sbx = await create();
  try {
    log(`frames ${first}-${last}`);
    await install(sbx, log); await push(sbx, log);
    await sh(sbx, `cd /work/run; nohup /work/blender/blender -b --python scene.py -- frames ${RES} ${SAMPLES} ${first}-${last} > render.log 2>&1 < /dev/null & echo started`, { log });
    for (;;) {
      await wait(30e3);
      const out = await rt(() => sh(sbx, "cd /work/run && pgrep -f 'blender -b' >/dev/null && echo RUNNING || echo STOPPED; grep -c '^\\[frame\\]' render.log; grep -E '^\\[done\\]|Traceback|Error:' render.log | tail -2", { ok: false, log: () => {} }));
      if (/Traceback|Error:/.test(out)) throw new Error(`render error: ${out}`);
      if (/\[done\]/.test(out)) { log(out.trim().split("\n").at(-1)); break; }
      if (/STOPPED/.test(out)) throw new Error("blender exited early");
      log(`${out.split("\n")[1]}/${last - first + 1} frames`);
    }
    await sh(sbx, `cd /work/run && python3 post.py frames framesc && ffmpeg -v error -y -framerate 30 -start_number ${first} -i framesc/f_%04d.png -frames:v ${last - first + 1} -c:v libx264 -preset slow -crf 10 -pix_fmt yuv420p seg.mp4`, { log });
    await rt(() => pull(sbx, "seg.mp4", `segments/seg${k}.mp4`));
  } finally {
    await sbx.stop().catch((e) => log(`could not stop: ${e.message}`));
    log(`stopped: ${ledger(`segment ${k}, frames ${first}-${last} @${RES}% ${SAMPLES} samples`, started)}`);
  }
}
const ks = only ? only.split(",").map(Number) : [...Array(Math.ceil(NF / per)).keys()];
const res = await Promise.allSettled(ks.map(worker));
res.forEach((r, i) => r.status === "rejected" && console.log(`segment ${ks[i]} FAILED: ${r.reason?.message}. Re-run with --only ${ks[i]}`));
console.log(`wall ${((Date.now() - t0) / 60e3).toFixed(1)} min`);
process.exitCode = res.some((r) => r.status === "rejected") ? 1 : 0;
