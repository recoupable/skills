// Shared by sbx.mjs and render.mjs: Vercel Sandbox access and the Blender install. Nothing renders on the laptop.
// Uses the podcast runner's SDK install and base snapshot (one-time setup: recoup-internal-podcast, podcast-sandbox).
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { pathToFileURL } from "node:url";
const SDK = path.join(os.homedir(), ".cache/recoup/podcast-sandbox"), CONFIG = path.join(os.homedir(), ".config/recoup/podcast-sandbox.json");
if (!fs.existsSync(CONFIG) || !fs.existsSync(path.join(SDK, "node_modules"))) throw new Error("sandbox not set up: run studio.mjs setup from recoup-internal-podcast first");
for (const k of ["VERCEL_TOKEN", "VERCEL_TEAM_ID", "VERCEL_PROJECT_ID"]) if (!process.env[k]) throw new Error(`${k} missing: run with node --env-file=<env file>`);
const { Sandbox } = await import(pathToFileURL(createRequire(path.join(SDK, "package.json")).resolve("@vercel/sandbox")));
const { snapshotId } = JSON.parse(fs.readFileSync(CONFIG, "utf8"));
// Blender already installed: `sbx.mjs snapshot` writes this once, then every sandbox starts ready to render.
const READY = path.join(os.homedir(), ".config/recoup/pov-blender.json");
const base = () => { try { const r = JSON.parse(fs.readFileSync(READY, "utf8")); return r.expires > Date.now() ? r.snapshotId : snapshotId; } catch { return snapshotId; } };
const auth = { token: process.env.VERCEL_TOKEN, teamId: process.env.VERCEL_TEAM_ID, projectId: process.env.VERCEL_PROJECT_ID };
const VER = "5.2.6", DIR = "Blender5.2";
export const USD_HOUR = 1.364; // 8 vCPU + 16 GB, Pro list price; an estimate, not the bill
export const create = () => Sandbox.create({ ...auth, source: { type: "snapshot", snapshotId: base() }, resources: { vcpus: 8 }, timeout: 45 * 60e3, persistent: false });
export async function snapshot(sbx) {
  const life = 14 * 864e5, r = await sbx.snapshot({ expiration: life });
  fs.writeFileSync(READY, JSON.stringify({ snapshotId: r.snapshotId, blender: VER, expires: Date.now() + life - 36e5 })); return r.snapshotId;
}
export const get = (name) => Sandbox.get({ ...auth, name });
export async function sh(sbx, script, { sudo = false, tail = 25, ok = true, log = console.log } = {}) {
  const r = await sbx.runCommand({ cmd: "bash", args: ["-lc", script], sudo });
  const out = (await r.stdout()) + (await r.stderr());
  out.trim().split("\n").slice(-tail).forEach((l) => l && log(l));
  if (ok && r.exitCode !== 0) throw new Error(`exit ${r.exitCode}`);
  return out;
}
export async function install(sbx, log) {
  if (base() !== snapshotId) return;
  const f = `blender-${VER}-linux-x64.tar.xz`, site = `https://download.blender.org/release/${DIR}`;
  await sh(sbx, `mkdir -p /work/run && chmod -R a+rwX /work && cd /work && curl -fsSL -o ${f} ${site}/${f} && curl -fsSL ${site}/blender-${VER}.sha256 | grep linux-x64 | sha256sum -c - && tar -xJf ${f} && mv blender-${VER}-linux-x64 blender && rm ${f} &&
    apt-get update -qq >/dev/null && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libsm6 libice6 libgl1 libxi6 libxrender1 libxxf86vm1 libxfixes3 libxkbcommon0 libx11-6 libxext6 >/dev/null 2>&1 &&
    (python3 -c 'import numpy, PIL' 2>/dev/null || python3 -m pip install -q numpy pillow >/dev/null 2>&1) && /work/blender/blender -b --version | head -1`, { sudo: true, tail: 3, log });
}
export async function push(sbx, log) {
  const tar = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "pov-")), "run.tgz");
  execFileSync("tar", ["--no-xattrs", "-czf", tar, ...fs.readdirSync(".").filter((f) => f.endsWith(".py")), "assets"]);
  await sbx.writeFiles([{ path: "/work/run.tgz", content: fs.readFileSync(tar) }]);
  await sh(sbx, "cd /work/run && tar -xzf /work/run.tgz && ls", { log, tail: 1 });
}
export async function pull(sbx, remote, local) {
  if (!(await sbx.downloadFile({ path: `/work/run/${remote}` }, { path: path.resolve(local) }, { mkdirRecursive: true }))) throw new Error(`no ${remote}`);
}
export function ledger(what, started, extra = {}) {
  const minutes = +((Date.now() - started) / 60e3).toFixed(2), usd_est = +(minutes / 60 * USD_HOUR).toFixed(4);
  fs.appendFileSync("ledger.jsonl", JSON.stringify({ what, minutes, usd_est, ...extra, at: new Date().toISOString() }) + "\n");
  return `${minutes} min, about $${usd_est.toFixed(2)}`;
}
