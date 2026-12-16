"""Card fill: every card uses its whole space (owner rule, 2026-12-15: "we want to fill every card all the way").

Two parts, both automatic for every card build.py renders:
  1. FIT_JS scales each card's text (CSS var --k) up to the largest size that still fits the card, so a short
     question or headline grows instead of sitting in the top third.
  2. A context animation fills what text cannot: viz_html() adds, per card,
       - spec viz=dict(kind='bars', rows=[(label, value, shown, highlight), ...], note='source') - animated bars,
         any card type; values must come from the card's checked sources;
       - versus cards: the two figures as proportional bars when both parse as money ("~$7B", "$815M");
       - quote cards: a speaker band (live waveform + name) along the bottom;
     and viz_js() animates it on the card's own timeline.
"""
import html as H
import random
import re

e = H.escape

FILL_CSS = """
  .card { --k: 1; }
  .card .viz { flex: 1 1 auto; min-height: 150px; margin-top: 14px; display: flex; flex-direction: column; justify-content: flex-end; gap: 18px; }
  .quote blockquote { font-size: calc(70px * var(--k)); }
  .bcard.quote blockquote { font-size: calc(58px * var(--k)); }
  .quote .qmark { --qs: calc(220px * min(var(--k), 1.4)); font-size: var(--qs); line-height: 1; height: calc(var(--qs) * var(--qink, .45)); flex: 0 0 auto; overflow: visible; }
  .quote .qmark span { display: block; margin-top: calc(var(--qs) * var(--qoff, 0) * -1); }  /* box = the glyph's ink (measured in FIT_JS), so centring is optical */
  .headline h2 { font-size: calc(84px * var(--k)); max-width: none; }
  .bcard.headline h2 { font-size: calc(70px * var(--k)); }
  .headline p { font-size: calc(40px * min(var(--k), 1.35)); }
  .card h3 { font-size: calc(64px * var(--k)); }
  .list .chips { display: flex; flex-direction: column; gap: 18px; flex: 1 1 auto; }
  .list .chip { flex: 1 0 auto; font-size: calc(34px * var(--k)); padding: 18px 40px; position: relative; line-height: 1.1; }
  .list .chip span { font-size: calc(22px * min(var(--k), 1.5)); }
  .list .chip::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 10px; border-radius: 18px 0 0 18px; background: var(--sky); transform: scaleY(var(--grow, 0)); transform-origin: top; }
  .versus .cols { flex: 0 0 auto; }
  .versus .col .v { font-size: calc(88px * var(--k)); }
  .versus .col p { font-size: calc(30px * min(var(--k), 1.3)); }
  .stat .num { font-size: calc(260px * min(var(--k), 1.25)); }
  .stat:not(.has-viz) .num { font-size: calc(260px * min(var(--k), 1.6)); }  /* bars below need the room */
  .stat .unit { font-size: calc(58px * var(--k)); }
  .tline .rows { flex: 1 1 auto; }
  .tline .row { flex: 1 0 auto; align-items: center; }
  .tline .row .d { font-size: calc(24px * min(var(--k), 1.8)); }
  .tline .row .e { font-size: calc(34px * var(--k)); line-height: 1.15; }
  .viz .vrow { display: grid; grid-template-columns: 250px 1fr 160px; align-items: center; gap: 28px; }
  .viz .vrow .l { font-size: 24px; color: var(--muted); }
  .viz .vrow.hl .l { color: var(--sky-text); }
  .viz .vrow .track { height: 46px; border-radius: 12px; background: rgba(21,46,55,.06); overflow: hidden; }
  .viz .vrow .track i { display: block; height: 100%; width: var(--w); border-radius: 12px; background: #B9C9CE; transform-origin: left; }
  .viz .vrow.hl .track i { background: var(--sky); }
  .viz .vrow b { font-size: 40px; font-weight: 800; letter-spacing: -.02em; text-align: right; }
  .viz .vnote { font-size: 18px; color: var(--muted); }
  .viz.spk { flex: 0 0 auto; min-height: 0; flex-direction: row; align-items: flex-end; justify-content: space-between; gap: 40px; }
  .quote blockquote { margin-block: auto; }
  .headline:not(.has-viz), .stat:not(.has-viz) { justify-content: center; }
  .viz.bars { margin-top: 30px; flex: 1 0 auto; }  /* never shorter than its rows: flex-end would push them up over the text */
  .card > *:not(.viz) { flex-shrink: 0; }  /* text never squeezes under the bars; FIT_JS shrinks --k instead */
  blockquote, .card h2, .card h3 { isolation: isolate; }
  em { background: linear-gradient(transparent 12%, var(--lime) 12%); position: relative; z-index: -1; -webkit-box-decoration-break: clone; box-decoration-break: clone; }  /* highlight behind every line's descenders */
  .versus:not(.has-viz) .cols { flex: 1 0 auto; }  /* never shorter than its columns, so FIT_JS sees an overflow */
  .versus:not(.has-viz) .col { justify-content: center; }
  .viz.spk .wave { flex: 1; height: 120px; display: flex; align-items: center; gap: 9px; }
  .viz.spk .wave i { flex: 1; height: 100%; border-radius: 6px; background: var(--sky); opacity: .28; transform: scaleY(.15); }
  .viz.spk .who { font-size: 22px; color: var(--sky-text); white-space: nowrap; padding-bottom: 6px; }
"""

# Grows --k per card until the card would overflow, then keeps the last size that fit. Runs now and again once the
# fonts are in, so the render (which waits for fonts) measures the real face.
FIT_JS = """
  // the quote mark's ink, as fractions of its font size, so the layout centres the text on what the eye sees
  function markInk() {
    const m = document.querySelector(".quote .qmark"); if (!m) return;
    const cs = getComputedStyle(m), x = document.createElement("canvas").getContext("2d");
    x.font = `${cs.fontWeight} 100px ${cs.fontFamily}`; const t = x.measureText("\u201C");
    const half = (100 - t.fontBoundingBoxAscent - t.fontBoundingBoxDescent) / 2;
    document.documentElement.style.setProperty("--qoff", (half + t.fontBoundingBoxAscent - t.actualBoundingBoxAscent) / 100);
    document.documentElement.style.setProperty("--qink", (t.actualBoundingBoxAscent + t.actualBoundingBoxDescent) / 100);
  }
  function fitCards() {
    markInk();
    document.querySelectorAll(".card:not(.evidence)").forEach((c) => {
      const max = parseFloat(c.dataset.kmax || "2.2"), cs = getComputedStyle(c), padB = parseFloat(cs.paddingBottom), padR = parseFloat(cs.paddingRight);
      // layout boxes (offset*), not transformed ones: the bottom padding must stay as clear as the top
      const fits = () => [...c.children].every((x) => x.offsetTop + x.offsetHeight <= c.clientHeight - padB + 1 && x.offsetLeft + x.scrollWidth <= c.clientWidth - padR + 1);
      let lo = 1, hi = max;
      c.style.setProperty("--k", lo);
      if (!fits()) return;
      for (let i = 0; i < 14; i++) { const m = (lo + hi) / 2; c.style.setProperty("--k", m); if (fits()) lo = m; else hi = m; }
      c.style.setProperty("--k", lo);
    });
  }
  fitCards(); if (document.fonts) document.fonts.ready.then(fitCards);
"""

KMAX = {'quote': 2.0, 'headline': 2.8, 'list': 1.9, 'versus': 1.6, 'stat': 1.6, 'tline': 2.0}


def money(s):
    """'~$7B' -> 7e9, '$815M' -> 8.15e8, else None."""
    m = re.search(r'\$([\d.,]+)\s*([BMK]?)', s or '')
    if not m:
        return None
    return float(m.group(1).replace(',', '')) * {'B': 1e9, 'M': 1e6, 'K': 1e3, '': 1}[m.group(2)]


def _bars(rows, note):
    top = max(v for _, v, _, _ in rows)
    out = ''.join(f'<div class="vrow{" hl" if hl else ""}"><span class="l mono">{e(l)}</span>'
                  f'<div class="track"><i style="--w:{max(v / top * 100, 1.5):.1f}%"></i></div><b>{e(shown)}</b></div>'
                  for l, v, shown, hl in rows)
    return out + (f'<div class="vnote mono">{e(note)}</div>' if note else '')


def viz_html(c):
    """The context animation for card spec c ('' when the card has none)."""
    v = c.get('viz')
    if v and v.get('kind') == 'bars':
        return f'<div class="viz bars">{_bars(v["rows"], v.get("note"))}</div>'
    if c['type'] == 'versus':
        (wa, va, _), (wb, vb, _) = c['a'], c['b']
        a, b = money(va), money(vb)
        if a and b:
            return f'<div class="viz bars">{_bars([(wa, a, va, a >= b), (wb, b, vb, b > a)], "")}</div>'
    if c['type'] == 'quote':
        n = 44 if c['shot'] == 'C' else 34
        return (f'<div class="viz spk"><div class="wave">{"<i></i>" * n}</div>'
                f'<div class="who mono">{e(c["src"])}</div></div>')
    return ''


def viz_js(k, c, s, en):
    """GSAP lines for the card's context animation, on its own window [s, en]."""
    kmax = 1.3 if c['type'] == 'stat' and viz_html(c) else 2.0 if c['type'] == 'versus' and not viz_html(c) else KMAX.get(c['type'], 1.6)
    out = [f'document.querySelector("{k}").dataset.kmax = "{kmax}";']
    if c['type'] == 'list':
        out.append(f'document.querySelectorAll("{k} .chip").forEach((el, i) => tl.fromTo(el, {{ "--grow": 0 }}, '
                   f'{{ "--grow": 1, duration: .6, ease: "power2.out" }}, {s + 0.5:g} + i * .35));')
    if 'class="viz bars"' in viz_html(c):
        out.append(f'tl.fromTo("{k} .viz .vrow", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: .4, stagger: .12, ease: "power2.out" }}, {s + 0.7:g});')
        out.append(f'tl.fromTo("{k} .viz .track i", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 1.4, stagger: .18, ease: "power3.out" }}, {s + 0.9:g});')
    if c['type'] == 'quote':
        rnd = random.Random(f'{k}{s}')               # seeded: the same render every time
        n = 44 if c['shot'] == 'C' else 34; step = 0.18; beats = max(1, int((en - s - 0.8) / step))
        out.append(f'tl.fromTo("{k} .viz.spk", {{ opacity: 0 }}, {{ opacity: 1, duration: .4 }}, {s + 0.5:g});')
        for i in range(n):
            seq = ','.join(f'{0.15 + 0.85 * rnd.random() ** 1.6:.2f}' for _ in range(beats))
            out.append(f'tl.to("{k} .wave i:nth-child({i + 1})", {{ keyframes: {{ scaleY: [{seq}], easeEach: "sine.inOut" }}, '
                       f'duration: {beats * step:.2f}, ease: "none" }}, {s + 0.6:g});')
    return out
