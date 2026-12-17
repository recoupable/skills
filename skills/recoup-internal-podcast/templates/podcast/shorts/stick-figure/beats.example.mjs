// Example beat sheet (synthetic line, not from any guest): "Every time your song plays, the money takes a
// trip. It goes to your distributor first. They keep their cut. Then what's left finally reaches you."
// One beat per idea, a hard cut and a new background hue each time; every element pops on its word.
import fs from "node:fs";
import { GY, P, HUE, MONO, txt, pop, chip, glowBox, tick, fig, skyline, lamp, moon, paper, kiosk, songCard, coin, captionChunks, buildComp } from "./kit.mjs";

const DUR = 9.6;
// beat 1 (night, status quo): frame 0 is already the full picture, hero glowing, the question chip up
const b1 = `
  ${moon(880, 440)}${skyline(3)}
  ${pop(0, 540, 300, chip(540, 300, "WHERE DOES IT GO?", { size: 40, color: P.gold, stroke: P.gold }), { kind: "hold" })}
  ${pop(0, 690, GY - 300, glowBox(540, GY - 470, 300, 470) + kiosk(690, "PLAYS"), { kind: "hold" })}
  ${pop(0, 250, GY - 120, fig(250, 1.15, { pose: "hold", cap: true }), { kind: "hold" })}`;
// beat 2 (amber, explanation): the distributor's paper, its cut struck through and stamped
const b2 = `
  ${lamp(540, 90)}
  ${pop(2.9, 560, 600, paper(560, 600, 560, 600, "STATEMENT", "#b3263d", `
    ${txt(330, 460, "FEE:", 30, "#6b6252", `${MONO} letter-spacing="3"`, "start")}
    <text x="600" y="464" font-size="44" fill="#6b6252" ${MONO} text-anchor="middle">?</text>
    <line class="strike" data-at="4.6" x1="560" y1="450" x2="640" y2="450" stroke="${P.stamp}" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>`), { kind: "drop" })}
  ${pop(4.8, 560, 1200, chip(560, 1200, "DISTRIBUTOR CUT", { size: 30, color: P.red, stroke: P.red }))}
  ${pop(3.0, 150, GY - 120, fig(150, 0.95, { pose: "shrug", cap: true }))}`;
// beat 3 (teal, the fix): what's left lands with the artist
const b3 = `
  ${pop(6.4, 540, 1200, chip(510, 1200, "WHAT'S LEFT", { size: 36, color: P.mint, stroke: P.mint }) + tick(760, 1200, 1.2, P.mint))}
  ${pop(6.3, 540, GY - 160, fig(540, 1.1, { pose: "cheer", cap: true }), { kind: "hold" })}
  <g id="c3" opacity="0">${coin("a")}</g>`;

const beats = [
  { a: 0, b: 2.8, hue: HUE.night, svg: b1 + `<g id="song1" opacity="0">${songCard}</g>` },
  { a: 2.8, b: 6.2, hue: HUE.amber, svg: b2 },
  { a: 6.2, b: DUR, hue: HUE.teal, svg: b3 },
];
const words = JSON.parse(fs.readFileSync("gen/words.json", "utf8"));
// chunk starts (1 to 4 words each) and the words to leave out, both by start time
const chunks = captionChunks(words, [0.1, 1.2, 2.9, 3.9, 4.9, 6.9, 7.4], [6.3], DUR);
buildComp({
  title: "Stick short example", dur: DUR, beats, chunks, watermark: "RECOUP PODCAST · GUEST NAME, COMPANY",
  init: `const song1=$("song1"), c3=$("c3");`,
  // custom motion: the song card leaves the phone for the kiosk; a coin drops into the cheering hand
  script: `
  if(t>=0.6&&t<2.8){const u=eo((t-0.6)/0.8); song1.setAttribute("opacity",(t<1.4?1:1-clamp((t-1.4)/0.25)).toFixed(3)); song1.setAttribute("transform","translate("+lerp(330,690,u).toFixed(1)+" "+(lerp(1350,1360,u)-140*Math.sin(Math.PI*u)).toFixed(1)+") scale(.85)");} else song1.setAttribute("opacity",0);
  if(t>=7.6&&t<DUR){const u=eo((t-7.6)/0.6); c3.setAttribute("opacity","1"); c3.setAttribute("transform","translate(586 "+lerp(1140,1320,u).toFixed(1)+")");} else c3.setAttribute("opacity",0);`,
});
