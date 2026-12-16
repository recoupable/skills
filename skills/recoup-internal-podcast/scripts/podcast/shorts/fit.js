  // FIT (shared by every kinetic short; beat generators paste this file between the FIT markers):
  // a card that fills a dashed placeholder takes the placeholder's exact box, with its ring drawn inside the edge;
  // quote text with an accent word stays one line of flowing text; a strike line spans exactly the word it strikes.
  // Balance (owner, 2026-12-16): text in a box is centred both ways, its lines balanced and grown to fill the box;
  // every card, chip and pill gets a dashed slot before it lands; a scene's few boxes grow into spare height, and its
  // rows are spread evenly between the stage top and its source line, so no band is left empty.
  (() => {
    const isGh = (el) => [...el.classList].some((c) => /-gh$/.test(c));
    const ghosts = [...document.querySelectorAll('#stage *')].filter(isGh);
    for (const g of ghosts) g.style.boxSizing = 'border-box';
    const filled = (el) => {
      const cs = getComputedStyle(el);
      return !isGh(el) && cs.position === 'absolute' && ((cs.backgroundColor !== 'rgba(0, 0, 0, 0)') || cs.boxShadow !== 'none' || parseFloat(cs.borderTopWidth) > 0);
    };
    const used = new Set();
    for (const g of ghosts) {
      const G = g.getBoundingClientRect(), ga = G.width * G.height;
      let best = null, bestA = 0;
      for (const el of g.parentElement.children) {
        if (el === g || !filled(el) || used.has(el)) continue;
        const r = el.getBoundingClientRect();
        const a = Math.max(0, Math.min(r.right, G.right) - Math.max(r.left, G.left)) * Math.max(0, Math.min(r.bottom, G.bottom) - Math.max(r.top, G.top));
        if (a > bestA && a >= 0.4 * Math.min(ga, r.width * r.height)) { best = el; bestA = a; }
      }
      if (!best) continue;
      used.add(best);
      Object.assign(best.style, { boxSizing: 'border-box', left: g.offsetLeft + 'px', top: g.offsetTop + 'px', right: 'auto', bottom: 'auto',
        width: g.offsetWidth + 'px', height: g.offsetHeight + 'px', minHeight: '0', margin: '0' });
      const bs = getComputedStyle(best).boxShadow;
      if (bs && bs !== 'none') best.style.boxShadow = bs.split(/,(?![^(]*\))/).map((p) => /inset/.test(p) ? p : p.trim() + ' inset').join(', ');
      const gr = getComputedStyle(g).borderRadius;
      best.style.borderRadius = gr;
    }
    for (const el of document.querySelectorAll('#stage *')) {
      if (!/flex|grid/.test(getComputedStyle(el).display)) continue;
      const nodes = [...el.childNodes];
      const flow = (n) => n.nodeType === 3 ? !!n.textContent.trim() : (n.nodeType === 1 && getComputedStyle(n).position !== 'absolute' && !/^(B|SMALL|DIV)$/.test(n.tagName));
      const firstT = nodes.findIndex((n) => n.nodeType === 3 && n.textContent.trim());
      let lastT = -1; nodes.forEach((n, i) => { if (n.nodeType === 3 && n.textContent.trim()) lastT = i; });
      if (firstT < 0 || lastT === firstT && !nodes.slice(firstT).some((n) => n.nodeType === 1 && flow(n))) continue;
      let a = firstT, b = lastT;
      while (a > 0 && flow(nodes[a - 1])) a--;
      while (b < nodes.length - 1 && flow(nodes[b + 1])) b++;
      if (b === a) continue;
      const w = document.createElement('span');
      el.insertBefore(w, nodes[a]);
      for (const n of nodes.slice(a, b + 1)) w.appendChild(n);
    }
    const sizeStrikes = () => {
      for (const x of document.querySelectorAll('#stage [class$="-x"]')) {
        const p = x.parentElement, t = [...p.childNodes].find((n) => n.nodeType === 3 && n.textContent.trim())
          || [...p.querySelectorAll('span')].map((s) => s.firstChild).find((n) => n && n.nodeType === 3 && n.textContent.trim());
        if (!t) continue;
        const rg = document.createRange(); rg.selectNodeContents(t);
        const R = rg.getBoundingClientRect(), P = p.getBoundingClientRect();
        const sx = P.width / p.offsetWidth || 1;
        Object.assign(x.style, { left: ((R.left - P.left) / sx - 6) + 'px', width: (R.width / sx + 12) + 'px', right: 'auto',
          top: ((R.top - P.top) / sx + R.height / sx * 0.54 - x.offsetHeight / 2) + 'px', marginTop: '0' });
      }
    };
    // a quote card that sizes to its text becomes a fixed-height centred box, so it can grow into spare stage height
    for (const sc of document.querySelectorAll('#stage .scene')) {
      for (const el of [...sc.children]) {
        if (!filled(el) || isGh(el) || el.querySelector('img') || getComputedStyle(el).display !== 'block' || !el.textContent.trim() || el.offsetWidth < 200) continue;
        Object.assign(el.style, { boxSizing: 'border-box', height: el.offsetHeight + 'px', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center' });
      }
    }
    // a box = an absolute, painted flex element with text in it (lines, steps, lanes); quote cards size to their text
    const boxes = [...document.querySelectorAll('#stage .scene *')].filter((el) => filled(el) && getComputedStyle(el).display === 'flex'
      && [...el.childNodes].some((n) => n.nodeType === 3 ? n.textContent.trim() : n.nodeType === 1 && getComputedStyle(n).position !== 'absolute' && n.tagName !== 'B'));
    for (const el of boxes) {
      // the main text is one block; a <b> step number or a <small>/<div> sub-label stays its own item
      const flow = (n) => n.nodeType === 3 ? !!n.textContent.trim() : n.nodeType === 1 && !/^(B|SMALL|DIV)$/.test(n.tagName) && getComputedStyle(n).position !== 'absolute';
      const parts = [...el.childNodes].filter(flow);
      let t = parts.length === 1 && parts[0].nodeType === 1 ? parts[0] : null;
      if (!t && parts.length) { t = document.createElement('span'); el.insertBefore(t, parts[0]); parts.forEach((n) => t.appendChild(n)); }
      const items = [...el.children].filter((c) => getComputedStyle(c).position !== 'absolute');
      for (const c of items) {
        if (c.tagName !== 'B') Object.assign(c.style, { display: 'block', textAlign: 'center', textWrap: 'balance', minWidth: '0' });
        if (c.style.fontSize || c.style.font) c.dataset.fs = parseFloat(getComputedStyle(c).fontSize);
      }
      Object.assign(el.style, { justifyContent: 'center', alignItems: 'center', textAlign: 'center' });
      el.dataset.fs = parseFloat(getComputedStyle(el).fontSize);
      el._items = items;
    }
    // every painted card that has no dashed placeholder gets one, so a slot is visible before its card lands
    for (const sc of document.querySelectorAll('#stage .scene')) {
      for (const el of [...sc.children]) {
        if (!filled(el) || used.has(el) || el.querySelector('img') || /-src$/.test(el.className) || el.offsetWidth < 200 || el.offsetHeight < 60) continue;   // tapes and stamps keep none
        const g = document.createElement('div');
        g.className = 'auto-gh';
        Object.assign(g.style, { position: 'absolute', boxSizing: 'border-box', left: el.offsetLeft + 'px', top: el.offsetTop + 'px', width: el.offsetWidth + 'px',
          height: el.offsetHeight + 'px', borderRadius: getComputedStyle(el).borderRadius, border: '5px dashed rgba(21,46,55,.22)' });
        sc.insertBefore(g, el);
        if (boxes.includes(el)) Object.assign(el.style, { boxSizing: 'border-box', left: g.style.left, width: g.style.width, right: 'auto' });
      }
    }
    const fillBoxes = () => {
      for (const el of boxes) {
        const cs = getComputedStyle(el), col = cs.flexDirection === 'column', gap = parseFloat(cs.gap) || 0, items = el._items;
        const W = el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), H = el.clientHeight * 0.8;
        const size = (r) => { el.style.fontSize = el.dataset.fs * r + 'px'; for (const c of items) if (c.dataset.fs) c.style.fontSize = c.dataset.fs * r + 'px'; };
        const fits = (r) => {
          size(r);
          if (items.some((c) => c.scrollWidth > c.offsetWidth + 1)) return false;
          const ws = items.map((c) => c.offsetWidth), hs = items.map((c) => c.offsetHeight), g = gap * (items.length - 1);
          return col ? Math.max(...ws) <= W + 1 && hs.reduce((x, y) => x + y, 0) + g <= H : ws.reduce((x, y) => x + y, 0) + g <= W + 1 && Math.max(...hs) <= H;
        };
        let lo = 1, hi = Math.min(1.6, 110 / el.dataset.fs);
        if (!items.length || !fits(lo)) { size(1); continue; }
        for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; }
        size(lo);
      }
    };
    // rows: direct children of a scene grouped by vertical overlap (a print and its tape, a placeholder and its card);
    // the source line stays put and the rows above it get equal gaps
    const spread = () => {
      for (const sc of document.querySelectorAll('#stage .scene')) {
        const kids = [...sc.children].filter((el) => el.tagName !== 'svg' && !/-src$/.test(el.className) && el.offsetHeight > 0);
        if (!kids.length) continue;
        for (const el of kids) {
          if (el.dataset.top === undefined) { el.dataset.top = el.offsetTop; el.dataset.h = el.offsetHeight; }
          el.style.top = el.dataset.top + 'px';
          if (boxes.includes(el) || isGh(el) && !(el.className === 'auto-gh' && !boxes.includes(el.nextElementSibling))) el.style.height = el.dataset.h + 'px';
        }
        const src = [...sc.children].find((el) => /-src$/.test(el.className));
        const top0 = 40, bot0 = src ? src.offsetTop - 30 : sc.clientHeight - 90;
        const rows = [];
        for (const el of [...kids].sort((a, b) => a.offsetTop - b.offsetTop)) {
          const a = el.offsetTop, b = a + el.offsetHeight, r = rows[rows.length - 1];
          if (r && a < r.b) { r.els.push(el); r.b = Math.max(r.b, b); } else rows.push({ a, b, els: [el] });
        }
        let free = bot0 - top0 - rows.reduce((s, r) => s + r.b - r.a, 0);
        if (free < 0) continue;
        // a scene with few rows grows its boxes (and their placeholders) into the spare height, up to twice as tall,
        // until the gaps are GAP: one short quote on a tall stage otherwise floats in a sea of paper
        const GAP = 90, grow = rows.filter((r) => r.els.every((el) => boxes.includes(el) || isGh(el)) && r.els.some((el) => boxes.includes(el)));
        const extra = Math.min(free - GAP * (rows.length + 1), ...grow.map((r) => (r.b - r.a) * grow.length));
        if (grow.length && extra > 0) {
          for (const r of grow) {
            const h = r.b - r.a, nh = h + extra / grow.length;
            for (const el of r.els) el.style.height = nh + 'px';
            r.b = r.a + nh;
          }
          free -= extra;
        }
        let y = top0 + free / (rows.length + 1);
        for (const r of rows) {
          for (const el of r.els) el.style.top = (+el.dataset.top + y - r.a) + 'px';
          y += r.b - r.a + free / (rows.length + 1);
        }
      }
    };
    // chips and pills that pop in one by one get a dashed slot each, so the row is centred and visible from the start
    const chipSlots = () => {
      for (const row of document.querySelectorAll('#stage [class$="-chips"], #stage [class$="-pill"]')) {
        row.style.isolation = 'isolate';
        row.querySelectorAll(':scope > .chip-slot').forEach((g) => g.remove());
        for (const c of [...row.children]) {
          const g = document.createElement('div'), r = getComputedStyle(c);
          g.className = 'chip-slot';
          Object.assign(g.style, { position: 'absolute', zIndex: '-1', boxSizing: 'border-box', left: c.offsetLeft + 'px', top: c.offsetTop + 'px',
            width: c.offsetWidth + 'px', height: c.offsetHeight + 'px', borderRadius: r.borderRadius, border: '4px dashed rgba(21,46,55,.22)' });
          row.appendChild(g);
        }
      }
    };
    const autoGh = () => document.querySelectorAll('#stage .auto-gh').forEach((g) => { const c = g.nextElementSibling; if (!boxes.includes(c)) g.style.height = c.offsetHeight + 'px'; });
    const balance = () => { fillBoxes(); autoGh(); spread(); fillBoxes(); autoGh(); chipSlots(); sizeStrikes(); };
    balance();
    if (document.fonts) document.fonts.ready.then(balance);
  })();
