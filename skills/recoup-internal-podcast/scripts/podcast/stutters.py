"""Stutter pass: find word repeats and cut-off false starts in the KEPT audio of every chapter, and (with --apply)
cut them out by splitting the pieces in edit/chapters.json (owner rule, 2026-12-15: check the whole episode for
stutters, word stumbles and clipped audio).

Cut automatically (from the first occurrence to the start of the word that is kept):
  repeat     "the, the, the industry" -> "the industry"; "I, I, I" -> "I"
  repeat 2   "what it, what it could" -> "what it could"
  fragment   a cut-off word ending in a single hyphen: "s- zooming", "undis- undisclosed"
Never cut: emphasis doubles (EMPHASIS, e.g. "very, very"), grammatical doubles (KEEP, e.g. "that that company"),
words inside mute_host/mute_guest or host_only stretches.
Report only (a person decides, they change the sentence): self-corrections ending in "--" ("Like I-- like you").
Also reports any kept word that a piece edge cuts in half (clipped audio).

Usage: python3 scripts/podcast/stutters.py <project> [--apply]
Writes <project>/edit/stutters.txt; --apply rewrites edit/chapters.json (keeps a .pre-stutters.json copy) so
cut.py, build.py and screen_share.py all see the same pieces. Re-check card anchors after applying.
"""
import json, os, re, shutil, sys

PROJ = os.path.abspath(sys.argv[1]); APPLY = '--apply' in sys.argv
CJ = f'{PROJ}/edit/chapters.json'; C = json.load(open(CJ))
W = {t: [w for w in json.load(open(f'{PROJ}/edit/transcripts/{t}.json'))['words'] if w['type'] == 'word'] for t in ('host', 'guest')}
EMPHASIS = {'very', 'super', 'really', 'so', 'much', 'many', 'far', 'long', 'no', 'yes', 'yeah', 'bye', 'ha', 'many'}
KEEP = {('that', 'that'), ('in', 'in'), ('had', 'had'), ('is', 'is', 'grammar')}
n = lambda s: re.sub(r"[^\w']", '', s.lower())


def piece(ch, who, x):
    for p in ch['pieces']:
        if p['in'] <= x < p['out']:
            if who == 'guest' and p.get('host_only'):
                return None
            if any(a <= x < b for a, b in p.get('mute_host' if who == 'host' else 'mute_guest', [])):
                return None
            return p
    return None


def ep_time(ch, x):
    acc = 0.0
    for p in ch['pieces']:
        if p['in'] <= x < p['out']:
            return acc + x - p['in']
        acc += p['out'] - p['in']
    return None


cuts, report = {}, []
for ch in C['chapters']:
    for who in ('host', 'guest'):
        ws = [w for w in W[who] if piece(ch, who, w['start'])]
        i = 0
        while i < len(ws) - 1:
            a, b = ws[i], ws[i + 1]; na, nb = n(a['text']), n(b['text']); same = piece(ch, who, a['start']) is piece(ch, who, b['start'])
            span = kind = None
            if same and na and na == nb and b['start'] - a['end'] < 0.8 and na not in EMPHASIS and (na, nb) not in KEEP:
                j = i + 1
                while j + 1 < len(ws) and n(ws[j + 1]['text']) == na and ws[j + 1]['start'] - ws[j]['end'] < 0.8:
                    j += 1
                span, kind = (a['start'], ws[j]['start']), 'repeat'
            elif same and re.search(r'\w-$', a['text']) and not a['text'].endswith('--') and b['start'] - a['end'] < 1.0:
                span, kind = (a['start'], b['start']), 'fragment'
            elif (same and i + 3 < len(ws) and na and [na, n(ws[i + 1]['text'])] == [n(ws[i + 2]['text']), n(ws[i + 3]['text'])]
                  and ws[i + 2]['start'] - ws[i + 1]['end'] < 0.8 and na not in EMPHASIS):
                span, kind = (a['start'], ws[i + 2]['start']), 'repeat 2'
            elif a['text'].endswith('--'):
                ctx = ' '.join(x['text'] for x in ws[max(0, i - 4):i + 5])
                report.append(f"{ch['id']} {ep_time(ch, a['start']):7.1f}s {who:5s} REVIEW self-correction | {ctx}")
            if span:
                ctx = ' '.join(x['text'] for x in ws[max(0, i - 3):i + 6])
                report.append(f"{ch['id']} {ep_time(ch, a['start']):7.1f}s {who:5s} CUT {kind:8s} {span[0]:.2f}-{span[1]:.2f} | {ctx}")
                cuts.setdefault(ch['id'], []).append(span)
                i += 1
                while i < len(ws) and ws[i]['start'] < span[1]:
                    i += 1
                continue
            i += 1
    for who in ('host', 'guest'):
        for p in ch['pieces']:
            for edge in (p['in'], p['out']):
                for w in W[who]:
                    if w['start'] < edge - 0.03 < edge + 0.03 < w['end'] and piece(ch, who, min(max(w['start'], p['in']), p['out'] - 0.01)):
                        report.append(f"{ch['id']} {who:5s} CLIPPED WORD at a cut, raw {edge:.2f} | {w['text']}")
open(f'{PROJ}/edit/stutters.txt', 'w').write('\n'.join(report) + '\n')
print(f"{sum(len(v) for v in cuts.values())} cuts, {sum('REVIEW' in r for r in report)} to review, "
      f"{sum('CLIPPED' in r for r in report)} clipped -> edit/stutters.txt")

if APPLY:
    shutil.copy(CJ, CJ.replace('.json', '.pre-stutters.json'))
    for ch in C['chapters']:
        for a, b in sorted(x for x in cuts.get(ch["id"], []) if x[1] - x[0] > 0.05):
            a, b = a - 0.02, b - 0.02                     # keep the kept word's onset
            out = []
            for p in ch['pieces']:
                if p['in'] < a and b < p['out']:
                    first = dict(p, out=round(a, 3)); second = dict(p, **{'in': round(b, 3)})
                    if 'video_from' in p:
                        second['video_from'] = round(p['video_from'] + b - p['in'], 3)
                    second['note'] = f'stutter cut {a:.2f}-{b:.2f}'
                    out += [first, second]
                else:
                    out.append(p)
            ch['pieces'] = out
    json.dump(C, open(CJ, 'w'), indent=1, ensure_ascii=False)
    print('applied; chapters.json rewritten')
