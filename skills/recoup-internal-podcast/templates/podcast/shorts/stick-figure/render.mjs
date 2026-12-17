// Stick-figure short on Vercel Sandbox: snapshots (--hfsnap t1,t2,...) and/or the full render (--full).
// Run from the clip folder (it holds comp/ and gen/sheet.py):
//   node --env-file=<env file with VERCEL_TOKEN, VERCEL_TEAM_ID, VERCEL_PROJECT_ID> gen/render.mjs [--hfsnap 0,5,10] [--full]
// Uses the podcast runner's SDK install and base snapshot (references/podcast-sandbox.md, one-time setup).
// --full renders silent, muxes comp/assets/mix.m4a unchanged (it is already at loudness), and pulls back
// video.mp4, a 16-frame video_sheet.jpg and cover.png (the frame at 0.6 s).
// --audio-from <kinetic export .mp4>: take the twin's audio from the approved kinetic short instead (loudness pass
// and last-word fade included), trimmed in the sandbox to the comp's duration so the kinetic end card is left off.
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { pathToFileURL } from "node:url";
const SDK = path.join(os.homedir(), ".cache/recoup/podcast-sandbox");
const { Sandbox } = await import(pathToFileURL(createRequire(path.join(SDK, "package.json")).resolve("@vercel/sandbox")));
const { snapshotId, hyperframes: HF } = JSON.parse(fs.readFileSync(path.join(os.homedir(), ".config/recoup/podcast-sandbox.json"), "utf8"));
const auth = { token: process.env.VERCEL_TOKEN, teamId: process.env.VERCEL_TEAM_ID, projectId: process.env.VERCEL_PROJECT_ID };
const full = process.argv.includes("--full");
const hi = process.argv.indexOf("--hfsnap"); const snaps = hi > 0 ? process.argv[hi + 1] : "";
const ai = process.argv.indexOf("--audio-from"); const audioFrom = ai > 0 ? process.argv[ai + 1] : "";
const dur = +fs.readFileSync("comp/index.html", "utf8").match(/data-duration="([\d.]+)"/)[1];
const t0 = Date.now(), log = (m) => console.log(`[${((Date.now() - t0) / 1000).toFixed(0).padStart(4)}s] ${m}`);
const tar = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "stick-")), "run.tgz");
execFileSync("tar", ["--no-xattrs", "-czf", tar, "comp", "gen/sheet.py"]);
const sbx = await Sandbox.create({ ...auth, source: { type: "snapshot", snapshotId }, resources: { vcpus: 8 }, timeout: 30 * 60e3, persistent: false });
log(`sandbox ${sbx.sandboxId ?? sbx.name}`);
async function sh(script, sudo = false, tail = 12) {
  const r = await sbx.runCommand({ cmd: "bash", args: ["-lc", script], sudo });
  const out = (await r.stdout()) + (await r.stderr());
  out.trim().split("\n").slice(-tail).forEach((l) => l && log(l));
  if (r.exitCode !== 0) throw new Error(`exit ${r.exitCode}`);
  return out;
}
const pull = async (f, to = f) => { const ok = await sbx.downloadFile({ path: `/work/run/${f}` }, { path: path.resolve(to) }, { mkdirRecursive: true }); if (!ok) throw new Error(`no ${f}`); log(`pulled ${to}`); };
try {
  await sbx.writeFiles([{ path: "/work/run.tgz", content: fs.readFileSync(tar) }, ...(audioFrom ? [{ path: "/work/source.mp4", content: fs.readFileSync(audioFrom) }] : [])]);
  await sh("mkdir -p /work/run && tar -xzf /work/run.tgz -C /work/run && chmod -R a+rwX /work && (python3 -c 'import PIL' 2>/dev/null || python3 -m pip install -q pillow 2>&1 | tail -1)", true);
  if (audioFrom) await sh(`cd /work/run && ffmpeg -v error -y -i /work/source.mp4 -vn -t ${dur} -c:a copy comp/assets/mix.m4a && ffprobe -v error -show_entries format=duration -of csv=p=0 comp/assets/mix.m4a`);
  if (snaps) {
    await sh(`cd /work/run/comp && npx --yes ${HF} snapshot --at ${snaps} -o /work/run/hfsnap 2>&1 | tail -2; cd /work/run && mkdir -p hs qa && i=0; for f in $(ls hfsnap/*.png | sort -V); do cp "$f" hs/snap_$(printf %02d $i).png; i=$((i+1)); done; python3 gen/sheet.py qa/snaps.jpg hs/snap_*.png`, false, 6);
    await pull("qa/snaps.jpg");
  }
  if (full) {
    await sh(`cd /work/run/comp && (npx --yes ${HF} render -o /work/run/silent.mp4 --fps 30 --quality high > /work/run/render.log 2>&1; tail -3 /work/run/render.log); grep -q "Render complete" /work/run/render.log`);
    await sh(`cd /work/run && ffmpeg -v error -y -i silent.mp4 -i comp/assets/mix.m4a -map 0:v -map 1:a -c:v copy -c:a copy -shortest -movflags +faststart video.mp4 && ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of compact video.mp4 && python3 gen/sheet.py video_sheet.jpg video.mp4 16 && ffmpeg -v error -y -ss 0.6 -i video.mp4 -frames:v 1 cover.png`);
    await pull("video.mp4"); await pull("video_sheet.jpg"); await pull("cover.png");
  }
} finally {
  await sbx.stop().catch((e) => log(`could not stop: ${e.message}`));
  log(`sandbox stopped; ${((Date.now() - t0) / 60e3).toFixed(2)} min`);
}
