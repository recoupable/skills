// One sandbox for look tests and the final join. Run from the film folder:
//   E="node --env-file=<env file with VERCEL_TOKEN, VERCEL_TEAM_ID, VERCEL_PROJECT_ID> gen/sbx.mjs"
//   $E up                        create it and install Blender (45 min limit)
//   $E stills NAME 20 95 140     half-size frames -> stills/NAME.jpg (one contact sheet)
//   $E join NAME                 segments/seg*.mp4 + audio.py -> NAME.mp4 and sheet.jpg
//   $E sh "<cmd>"                run anything in /work/run
//   $E down                      stop it and log the cost to ledger.jsonl
import fs from "node:fs"; import path from "node:path";
import { create, get, install, ledger, pull, push, sh } from "./lib.mjs";
const STATE = "gen/.sbx.json", t0 = Date.now(), log = (m) => console.log(`[${((Date.now() - t0) / 1000).toFixed(0).padStart(4)}s] ${m}`);
const [cmd, ...rest] = process.argv.slice(2);
if (!["up", "stills", "join", "sh", "down"].includes(cmd)) { console.log("usage: up | stills NAME FRAMES... | join NAME | sh <cmd> | down"); process.exit(1); }
if (cmd === "up") {
  if (fs.existsSync(STATE)) throw new Error("a sandbox is already up: run down first");
  const sbx = await create();
  fs.writeFileSync(STATE, JSON.stringify({ name: sbx.name ?? sbx.sandboxId, started: t0 }));
  await install(sbx, log);
} else {
  const st = JSON.parse(fs.readFileSync(STATE, "utf8"));
  if (cmd === "down") {
    await get(st.name).then((s) => s.stop()).catch((e) => log(`could not stop: ${e.message}`));
    log(`stopped: ${ledger("stills + join", st.started)}`); fs.unlinkSync(STATE);
  } else {
    const sbx = await get(st.name);
    if (cmd === "sh") await sh(sbx, `cd /work/run && ${rest[0]}`, { tail: 40, ok: false, log });
    if (cmd === "stills") {
      const [name, ...frames] = rest;
      if (!frames.length) throw new Error("name the frames: stills NAME 20 95 140");
      await push(sbx, log);
      await sh(sbx, `cd /work/run && rm -rf raw out && (/work/blender/blender -b --python-exit-code 1 --python scene.py -- raw 50 20 ${frames.join(" ")} > r.log 2>&1 || { tail -15 r.log; exit 1; }) && grep -E '^\\[(frame|done)' r.log && python3 post.py raw out && ffmpeg -v error -y -pattern_type glob -i 'out/*.png' -vf scale=540:-1,tile=$(ls out | wc -l)x1 -frames:v 1 stills.jpg`, { log });
      await pull(sbx, "stills.jpg", `stills/${name}.jpg`); log(`stills/${name}.jpg`);
    }
    if (cmd === "join") {
      const name = rest[0] ?? "film", segs = fs.readdirSync("segments").filter((f) => /^seg\d+\.mp4$/.test(f)).sort((a, b) => +a.slice(3, -4) - +b.slice(3, -4));
      await push(sbx, log);
      for (const s of segs) await sbx.writeFiles([{ path: `/work/run/${s}`, content: fs.readFileSync(path.join("segments", s)) }]);
      await sbx.writeFiles([{ path: "/work/run/join.txt", content: Buffer.from(segs.map((s) => `file '${s}'`).join("\n") + "\n") }]);
      const out = await sh(sbx, `cd /work/run && python3 audio.py score.wav && ffmpeg -v error -y -f concat -safe 0 -i join.txt -i score.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -preset slow -crf 18 -maxrate 14M -bufsize 24M -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -movflags +faststart -shortest film.mp4 && ffmpeg -v error -y -i film.mp4 -vf "fps=2,scale=216:-1,tile=8x4" -frames:v 1 sheet.jpg && python3 -c "import perf; print('want', perf.NF)" && echo "got $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 film.mp4)" && ffmpeg -nostats -i film.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):'`, { log });
      if (out.match(/want (\d+)/)?.[1] !== out.match(/got (\d+)/)?.[1]) throw new Error("frame count is wrong: a segment is missing or short");
      await pull(sbx, "film.mp4", `${name}.mp4`); await pull(sbx, "sheet.jpg", "sheet.jpg"); log(`${name}.mp4, sheet.jpg`);
    }
  }
}
