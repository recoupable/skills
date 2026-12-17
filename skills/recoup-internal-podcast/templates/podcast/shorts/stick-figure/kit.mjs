// Stick-figure short kit (references/podcast-shorts-stick-figure.md).
// A clip's beat sheet imports these helpers, draws one SVG scene per beat, and calls buildComp(), which writes
// comp/index.html for HyperFrames. Every visual is a pure function of t; the GSAP timeline only drives a clock.
import fs from "node:fs";

export const W = 1080, H = 1920, FPS = 30;
export const GY = 1580;  // ground line: the black band below it is only the platform-UI zone (bottom 17%)
export const CAPY = 1012; // caption line top: the 51 to 58% band (marketing references/screen-layout.md)
export const P = {
  white: "#ffffff", cap: "#e04a3a", glow: "#ffcf4a", paper: "#f3ecdc", stamp: "#d6453a", match: "#2f9a5f",
  chip: "#0d0f14", chipLine: "#cfd6e6", chipText: "#e8ecf5", mint: "#8fe3b0", led: "#6ee38f", red: "#ff5a47",
  ink: "#1d1b24", band: "#07070b", blue: "#5aa8ff", gold: "#ffd166",
};
// background hues: pick by mood (status quo, explanation, danger/owner reveal, fix, verdict)
export const HUE = {
  night: ["#2a3a8a", "#0b1030"], crimson: ["#8a1a30", "#1c040a"], amber: ["#8a5524", "#1e1006"],
  teal: ["#16614b", "#03110c"], steel: ["#3a4f78", "#0c1220"], gold: ["#7a560c", "#120c02"],
};

export function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
export const MONO = `font-family="Plex" font-weight="600"`;
export const txt = (x, y, s, size, fill, extra = "", anchor = "middle") => `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" text-anchor="${anchor}" ${extra}>${s}</text>`;
// pop wrapper: shows from `at` until `out` (or the beat end). kind: pop | hold | fade | drop | rise | stamp
export const pop = (at, cx, cy, inner, { out, kind = "pop" } = {}) =>
  `<g class="el" data-at="${at}" ${out ? `data-out="${out}"` : ""} data-cx="${cx}" data-cy="${cy}" data-k="${kind}" opacity="0">${inner}</g>`;
export function chip(cx, cy, text, { size = 34, color = P.chipText, stroke = P.chipLine, bg = P.chip, ls = 4, pad = 22 } = {}) {
  const w = Math.round(text.length * (0.6 * size + ls) - ls + 2 * pad), h = Math.round(size * 1.7);
  return `<rect x="${cx - w / 2}" y="${cy - h / 2}" width="${w}" height="${h}" rx="12" fill="${bg}" fill-opacity=".92" stroke="${stroke}" stroke-opacity=".7" stroke-width="2.5"/>
    ${txt(cx + ls / 2, cy + size * 0.36, text, size, color, `${MONO} letter-spacing="${ls}"`)}`;
}
export const glowBox = (x, y, w, h, extra = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="22" fill="none" stroke="${P.glow}" stroke-width="16" opacity=".25" filter="url(#blur)"/><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="22" fill="${P.glow}" fill-opacity=".07" stroke="${P.glow}" stroke-width="6" ${extra}/>`;
export const halo = (cx, cy, r, color, o = 0.5) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${color}" opacity="${o}" filter="url(#soft)"/>`;
export const tick = (x, y, s = 1, color = P.match) => `<path d="M${x - 16 * s} ${y} L${x - 4 * s} ${y + 13 * s} L${x + 20 * s} ${y - 15 * s}" stroke="${color}" stroke-width="${8 * s}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;

// stick figure. pose: stand | point | hold | shrug | cheer. dir 1 = facing right. cap = the protagonist
export function fig(x, s, { pose = "stand", accent = P.gold, cap = false, dir = 1, y = GY } = {}) {
  const L = `stroke="#fff" stroke-width="11" stroke-linecap="round" fill="none"`;
  const arms = {
    stand: [[-8, -150, -22, -78], [8, -150, 22, -78]],
    point: [[-8, -150, -22, -78], [8, -150, 96, -150]],
    hold: [[-8, -150, -22, -78], [8, -150, 50, -120, 58, -170]],
    shrug: [[-8, -150, -48, -128, -60, -168], [8, -150, 48, -128, 60, -168]],
    cheer: [[-8, -150, -40, -200, -46, -248], [8, -150, 40, -200, 46, -248]],
  }[pose];
  const path = (a) => a.length === 4 ? `M${a[0]} ${a[1]} L${a[2]} ${a[3]}` : `M${a[0]} ${a[1]} L${a[2]} ${a[3]} L${a[4]} ${a[5]}`;
  return `<g transform="translate(${x} ${y}) scale(${s * dir} ${s})">
    <ellipse cx="0" cy="4" rx="46" ry="8" fill="#000" opacity=".35"/>
    <path d="M-2 -96 L-16 0 M2 -96 L16 0" ${L}/>
    <path d="M0 -168 L0 -94" stroke="#fff" stroke-width="13" stroke-linecap="round"/>
    <path d="${path(arms[0])}" ${L}/><path d="${path(arms[1])}" ${L}/>
    <rect x="-7" y="-150" width="14" height="22" rx="4" fill="${accent}"/>
    <circle cx="0" cy="-200" r="30" fill="#fff"/>
    ${cap ? `<path d="M-30 -208 A30 30 0 0 1 30 -208 Z" fill="${P.cap}"/><rect x="${18}" y="-212" width="30" height="8" rx="4" fill="${P.cap}"/>` : ""}
    ${pose === "hold" ? `<g transform="translate(58 -200)"><rect x="-16" y="-30" width="32" height="56" rx="7" fill="#1b1e2a" stroke="#cfd6e6" stroke-width="3"/><rect x="-11" y="-23" width="22" height="40" rx="3" fill="${P.blue}"/></g>` : ""}
  </g>`;
}
export function skyline(seed, y = GY) {
  const R = rng(seed); let s = "", x = -20;
  while (x < W + 20) {
    const w = 70 + R() * 120, h = 120 + R() * 280;
    s += `<rect x="${x.toFixed(0)}" y="${(y - h).toFixed(0)}" width="${w.toFixed(0)}" height="${h.toFixed(0)}" fill="#141a3c" opacity=".9"/>`;
    for (let wy = y - h + 20; wy < y - 20; wy += 34) for (let wx = x + 12; wx < x + w - 16; wx += 26) if (R() < 0.13) s += `<rect x="${wx.toFixed(0)}" y="${wy.toFixed(0)}" width="11" height="14" fill="#ffd97a" opacity="${(0.35 + R() * 0.5).toFixed(2)}"/>`;
    x += w + 6;
  }
  return s;
}
export const specks = (seed, n, y0 = 80, y1 = GY - 40) => { const R = rng(seed); let s = ""; for (let i = 0; i < n; i++) s += `<circle cx="${(R() * W).toFixed(0)}" cy="${(y0 + R() * (y1 - y0)).toFixed(0)}" r="${(1 + R() * 2.4).toFixed(1)}" fill="#fff" opacity="${(0.12 + R() * 0.4).toFixed(2)}"/>`; return s; };
export const lamp = (x, y = 150) => `<line x1="${x}" y1="0" x2="${x}" y2="${y}" stroke="#2a2018" stroke-width="5"/><path d="M${x - 48} ${y + 34} Q${x} ${y - 14} ${x + 48} ${y + 34} Z" fill="#c9a24a"/>
  <polygon points="${x - 40},${y + 34} ${x + 40},${y + 34} ${x + 260},${GY} ${x - 260},${GY}" fill="#ffd98a" opacity=".07"/>${halo(x, y + 40, 90, "#ffd98a", 0.45)}`;
export const moon = (x, y) => `<circle cx="${x}" cy="${y}" r="56" fill="#e9ecf5"/>${halo(x, y, 170, "#c8d2ff", 0.35)}`;
export const windowNight = (x, y, w = 230, h = 280) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#0c1430" stroke="#d8c7a0" stroke-width="10"/><line x1="${x + w / 2}" y1="${y}" x2="${x + w / 2}" y2="${y + h}" stroke="#d8c7a0" stroke-width="8"/>
  ${[...Array(9)].map((_, i) => `<rect x="${x + 20 + ((i * 53) % (w - 40))}" y="${y + 40 + ((i * 71) % (h - 70))}" width="9" height="12" fill="#ffd97a" opacity=".8"/>`).join("")}`;
export const table = (cx, w = 300) => `<rect x="${cx - w / 2}" y="${GY - 120}" width="${w}" height="16" rx="3" fill="#5b3a24"/><rect x="${cx - w / 2 + 18}" y="${GY - 104}" width="12" height="104" fill="#4a2f1d"/><rect x="${cx + w / 2 - 30}" y="${GY - 104}" width="12" height="104" fill="#4a2f1d"/>`;
// paper document: cream sheet, coloured header bar, monospace title. Put a red strike on the old value with
// <line class="strike" data-at=".." pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" .../>
export function paper(cx, cy, w, h, title, bar, body = "", rot = 0) {
  const x = cx - w / 2, y = cy - h / 2;
  return `<g transform="rotate(${rot} ${cx} ${cy})"><rect x="${x + 10}" y="${y + 14}" width="${w}" height="${h}" rx="6" fill="#000" opacity=".35"/>
    <path d="M${x} ${y} H${x + w - 44} L${x + w} ${y + 44} V${y + h} H${x} Z" fill="${P.paper}"/><path d="M${x + w - 44} ${y} V${y + 44} H${x + w} Z" fill="#d9ceb4"/>
    <rect x="${x + 26}" y="${y + 30}" width="${w - 90}" height="16" fill="${bar}"/>
    ${txt(cx - 20, y + 92, title, 40, P.ink, `${MONO} letter-spacing="6"`)}${body}
    ${[0, 1, 2].map((i) => `<rect x="${x + 40}" y="${y + h - 120 + i * 32}" width="${w - 80 - i * 60}" height="6" rx="3" fill="#cfc4ab"/>`).join("")}</g>`;
}
export const stamp = (cx, cy, text, { w = 460, size = 50, rot = -6 } = {}) => `<g transform="rotate(${rot} ${cx} ${cy})"><rect x="${cx - w / 2}" y="${cy - 54}" width="${w}" height="108" rx="12" fill="none" stroke="${P.stamp}" stroke-width="8"/>${txt(cx, cy + 20, text, size, P.stamp, `${MONO} letter-spacing="4"`)}</g>`;
// a phone-shaped upload screen standing on the ground; label chip sits just under the caption band
export const kiosk = (cx, label) => `
  ${halo(cx, GY - 230, 190, P.blue, 0.35)}
  <rect x="${cx - 110}" y="${GY - 400}" width="220" height="400" rx="34" fill="#1b1a30"/>
  <rect x="${cx - 92}" y="${GY - 366}" width="184" height="310" rx="18" fill="#2f6fb5"/>
  <path d="M${cx - 22} ${GY - 260} L${cx - 22} ${GY - 180} L${cx + 40} ${GY - 220} Z" fill="#fff" opacity=".9"/>
  <rect x="${cx - 70}" y="${GY - 110}" width="140" height="12" rx="6" fill="#9cc3ef"/>
  ${chip(cx, GY - 440, label, { size: 30 })}`;
// office tower; windows (class tw) brighten when frame() sets their opacity (see `script` in buildComp)
export function tower(cx, w = 300, top = 300) {
  const R = rng(9); let win = "";
  for (let r = 0; r < Math.floor((GY - top - 120) / 64); r++) for (let c = 0; c < 4; c++) win += `<rect class="tw" x="${cx - w / 2 + 30 + c * ((w - 60) / 4) + 6}" y="${top + 40 + r * 64}" width="${(w - 60) / 4 - 14}" height="40" fill="#ffd97a" data-o="${(0.1 + R() * 0.3).toFixed(2)}" opacity="0.2"/>`;
  return `<rect x="${cx - w / 2 - 14}" y="${top - 18}" width="${w + 28}" height="22" fill="#151a2e"/><rect x="${cx - w / 2}" y="${top}" width="${w}" height="${GY - top}" fill="#222a48"/>${win}
    <rect x="${cx - 34}" y="${GY - 96}" width="68" height="96" fill="#10142a"/>`;
}
export const songCard = `<g><rect x="-62" y="-44" width="124" height="88" rx="10" fill="${P.paper}"/><text x="-28" y="18" font-size="54" fill="${P.ink}" text-anchor="middle" font-family="Nunito" font-weight="900">♪</text>
  <rect x="2" y="-12" width="44" height="7" rx="3" fill="#b9ad92"/><rect x="2" y="6" width="34" height="7" rx="3" fill="#b9ad92"/></g>`;
export const coin = (k) => `<g class="coin${k}"><circle r="30" fill="#c98a1e"/><circle r="25" cy="-2" fill="${P.gold}"/><text y="10" font-size="30" font-weight="900" fill="#a86f12" text-anchor="middle" font-family="Nunito">$</text></g>`;
// balance scale; frame() can tip #beam (rotate about 540 556) and counter-rotate #panL / #panR
export const scales = (left, right) => `
  <g id="scale">
    <rect x="530" y="560" width="20" height="${GY - 560}" fill="#e3b84a"/><path d="M440 ${GY} L640 ${GY} L540 ${GY - 70} Z" fill="#e3b84a"/>
    <g id="beam"><rect x="230" y="548" width="620" height="16" rx="8" fill="#ffd166"/>
      <g id="panL"><line x1="250" y1="556" x2="200" y2="760" stroke="#e3b84a" stroke-width="4"/><line x1="250" y1="556" x2="300" y2="760" stroke="#e3b84a" stroke-width="4"/><path d="M170 760 H330 Q250 820 170 760Z" fill="#ffd166"/>${chip(250, 860, left, { size: 32, color: P.led, stroke: P.led })}</g>
      <g id="panR"><line x1="830" y1="556" x2="780" y2="760" stroke="#e3b84a" stroke-width="4"/><line x1="830" y1="556" x2="880" y2="760" stroke="#e3b84a" stroke-width="4"/><path d="M750 760 H910 Q830 820 750 760Z" fill="#ffd166"/>${chip(830, 860, right, { size: 32, color: P.red, stroke: P.red })}</g>
    </g></g>`;

// Captions from word timings. words: [[start, end, word], ...] on the short's own timeline.
// starts: the start time of the word that opens each 1 to 4 word chunk. drop: start times of words left out
// (fillers, stutters, doubled words). Hyphen-cut stutters and "Um," are dropped automatically.
export function captionChunks(words, starts, drop, dur) {
  const D = new Set(drop);
  const toks = words.filter(([s, , w]) => !D.has(s) && !/-$/.test(w) && !/^(um|uh),?$/i.test(w)).map(([s, e, w]) => ({ w: w.replace(/,/g, ""), s, e }));
  const chunks = [];
  for (const t of toks) { if (!chunks.length || starts.some((x) => Math.abs(x - t.s) < 0.005)) chunks.push([]); chunks.at(-1).push(t); }
  chunks.forEach((c, k) => { c.s = c[0].s - 0.06; c.e = k + 1 < chunks.length ? Math.min(chunks[k + 1][0].s - 0.06, c.at(-1).e + 0.9) : dur; });
  return chunks;
}

// Writes comp/index.html. beats: [{ a, b, hue: [inner, outer], svg }]. script: extra JS run inside frame(t)
// with clamp, eo (ease out), bo (back out), lerp and $ (getElementById) in scope; init runs once before it.
export function buildComp({ title, dur, beats, chunks, watermark, init = "", script = "", out = "comp/index.html" }) {
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const capHTML = chunks.map((c, k) => `<div class="cap" id="cap${k}" data-s="${c.s.toFixed(3)}" data-e="${c.e.toFixed(3)}"><span class="t">${esc(c.map((t) => t.w).join(" ").replace(/[,.]$/, ""))}</span></div>`).join("\n");
  const bgs = beats.map(({ hue: [i, o] }, k) => `<radialGradient id="bg${k}" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="${i}"/><stop offset="1" stop-color="${o}"/></radialGradient>`).join("");
  const beatSVG = beats.map((x, k) => `<g class="beat" data-a="${x.a}" data-b="${x.b}" opacity="${k ? 0 : 1}"><rect width="${W}" height="${GY}" fill="url(#bg${k})"/>${specks(20 + k, 70)}${x.svg}</g>`).join("\n");
  const html = `<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=${W}, height=${H}"/>
<title>${esc(title)}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
@font-face{font-family:"Nunito";src:url("assets/Nunito.ttf") format("truetype");font-weight:200 1000;}
@font-face{font-family:"Plex";src:url("assets/IBMPlexMono-600.woff2") format("woff2");font-weight:600;}
html,body{margin:0;padding:0;background:${P.band};}
#root{position:relative;width:${W}px;height:${H}px;overflow:hidden;background:${P.band};}
.layer{position:absolute;inset:0;width:${W}px;height:${H}px;}
.layer svg{position:absolute;inset:0;width:${W}px;height:${H}px;}
svg text{font-family:"Nunito",sans-serif;}
#caps{position:absolute;left:0;top:${CAPY}px;width:${W}px;height:110px;}
.cap{position:absolute;left:50px;right:50px;top:0;text-align:center;opacity:0;font:800 58px/1.25 "Nunito",sans-serif;color:#fff;letter-spacing:.2px;text-shadow:0 0 10px rgba(0,0,0,.85),3px 3px 0 #000,-3px -3px 0 #000,3px -3px 0 #000,-3px 3px 0 #000,0 3px 0 #000,0 -3px 0 #000,3px 0 0 #000,-3px 0 0 #000;}
/* feathered shade behind each caption so it reads over busy scenery; no box edges */
.cap .t{position:relative;display:inline-block;z-index:0;}
.cap .t::before{content:"";position:absolute;left:-110px;right:-110px;top:-62px;bottom:-62px;z-index:-1;background:radial-gradient(closest-side,rgba(0,0,0,.8),rgba(0,0,0,.62) 50%,rgba(0,0,0,0));}
</style></head>
<body>
<div id="root" data-composition-id="main" data-width="${W}" data-height="${H}" data-duration="${dur}" data-fps="${FPS}">
  <div id="sc" class="clip layer" data-start="0" data-duration="${dur}" data-track-index="0">
    <svg viewBox="0 0 ${W} ${H}"><defs>${bgs}<filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter><filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter></defs>
    ${beatSVG}
    <rect x="0" y="${GY}" width="${W}" height="${H - GY}" fill="${P.band}"/><rect x="0" y="${GY}" width="${W}" height="4" fill="#2a2a38"/>
    ${txt(540, GY + 56, esc(watermark), 20, "#6c6f80", `${MONO} letter-spacing="5"`)}
    </svg></div>
  <div id="caps" class="clip" data-start="0" data-duration="${dur}" data-track-index="9">
${capHTML}
  </div>
  <audio id="vo" class="clip" data-start="0" data-duration="${dur}" data-track-index="5" src="assets/mix.m4a"></audio>
</div>
<script>
(function(){
const DUR=${dur};
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=(u)=>1-Math.pow(1-clamp(u),3);
const bo=(u)=>{u=clamp(u);const c1=2.2,c3=c1+1;return 1+c3*Math.pow(u-1,3)+c1*Math.pow(u-1,2);};
const lerp=(a,b,u)=>a+(b-a)*u;
const $=(id)=>document.getElementById(id);
const $$=(q)=>Array.from(document.querySelectorAll(q));
const beats=$$(".beat").map(g=>({g,a:+g.dataset.a,b:+g.dataset.b}));
const els=$$(".el").map(e=>({e,at:+e.dataset.at,out:e.dataset.out?+e.dataset.out:1e9,cx:+e.dataset.cx,cy:+e.dataset.cy,k:e.dataset.k,beat:beats.find(b=>b.g.contains(e))}));
const strikes=$$(".strike").map(e=>({e,at:+e.dataset.at}));
const caps=$$(".cap").map(e=>({e,s:+e.dataset.s,e2:+e.dataset.e}));
${init}
function frame(t){
  beats.forEach(b=>b.g.setAttribute("opacity", t>=b.a&&t<b.b?1:0));
  for(const x of els){
    const inBeat = x.beat? (t>=x.beat.a&&t<x.beat.b):true;
    const u=(t-x.at)/(x.k==="drop"?0.45:0.32);
    let o=0,tr="";
    if(inBeat && t>=x.at-0.0001 && t<x.out){
      if(x.k==="hold"){o=1;}
      else if(x.k==="fade"){o=clamp(u*1.4);}
      else if(x.k==="drop"){o=clamp(u*3); tr="translate(0 "+(-260*(1-eo(u))).toFixed(1)+")";}
      else if(x.k==="rise"){o=clamp(u*2); tr="translate(0 "+(80*(1-eo(u))).toFixed(1)+")";}
      else if(x.k==="stamp"){o=clamp(u*4); const s=lerp(1.8,1,eo(u)); tr="translate("+x.cx+" "+x.cy+") scale("+s.toFixed(3)+") translate("+(-x.cx)+" "+(-x.cy)+")";}
      else {o=clamp(u*3); const s=0.6+0.4*bo(u); tr="translate("+x.cx+" "+x.cy+") scale("+s.toFixed(3)+") translate("+(-x.cx)+" "+(-x.cy)+")";}
    }
    x.e.setAttribute("opacity",o.toFixed(3)); x.e.setAttribute("transform",tr);
  }
  strikes.forEach(s=>s.e.setAttribute("stroke-dashoffset",(1-clamp((t-s.at)/0.25)).toFixed(3)));
${script}
  caps.forEach(c=>{const o=Math.min(clamp((t-c.s)/0.08),clamp((c.e2-t)/0.06)); c.e.style.opacity=o.toFixed(3);});
}
const tl=gsap.timeline({paused:true});
window.__timelines=window.__timelines||{}; window.__timelines["main"]=tl;
const clock={t:0};
tl.to(clock,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>frame(clock.t)},0);
window.__frame=frame;
frame(0);
})();
</script>
</body></html>`;
  fs.mkdirSync(out.replace(/\/[^/]+$/, ""), { recursive: true });
  fs.writeFileSync(out, html);
  console.log(`wrote ${out}`, { dur, beats: beats.length, captions: chunks.length });
  console.log(chunks.map((c) => c.map((t) => t.w).join(" ")).join(" | "));
}
