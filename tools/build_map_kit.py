#!/usr/bin/env python3
"""Rebuild the shareable map files from press/data-center-tracker.html.

Run from the repo root after ANY change to the tracker's map or DATA:
    python3 tools/build_map_kit.py            writes the embed page and the table
    python3 tools/build_map_kit.py --image    also redraws the image (needs playwright)
    python3 tools/build_map_kit.py --check    fails if the files are out of date
The tracker page is the only place state facts are edited.
"""
import csv, html, io, json, re, sys
SITE = 'https://markmcnees.com/press/'
TRACKER = 'press/data-center-tracker.html'
STATUS = {'law': 'Law signed', 'order': 'Commission decision or tariff',
          'review': 'Still being decided', 'fail': 'No rule in place'}
h = open(TRACKER, encoding='utf-8').read()
data = json.loads(re.search(r'var DATA = (\{.*?\});\n', h, re.S).group(1))
checked = re.search(r'Last checked ([A-Z][a-z]+ \d+, \d{4})', h).group(1)
usmap = h[h.index('<div class="usmap" id="map">'):h.index('<div class="reuse"')]
svg = re.search(r'<svg viewBox="0 0 975 610".*?</svg>', usmap, re.S).group(0)
key = re.search(r'<ul class="usmap-key".*?</ul>', usmap, re.S).group(0)
css = '\n'.join(l for l in h.splitlines() if re.match(r'\s*(\.usmap|\.k\.)', l))
js = h[h.index('  // Clickable US map.'):h.index('</script>', h.index('  // Clickable US map.'))]
abbr = {k: a for k, a in re.findall(r'data-k="(\w+)"(?:(?!</a>).)*?class="ml[^"]*"[^>]*>([A-Z]{2})<', svg, re.S)}
assert len(data) == 50 and len(abbr) == 50, (len(data), len(abbr))
count = {c: sum(d['c'] == c for d in data.values()) for c in STATUS}
for cls, c in (('law', 'law'), ('order', 'order'), ('review', 'review'), ('none', 'fail')):
    n = int(re.search(r'class="k %s"></span><b>[^<]*</b> (\d+) states' % cls, key).group(1))
    assert n == count[c], ('legend does not match data', cls, n, count[c])

def embed():
    s = re.sub(r'href="#(\w+)"', r'href="%sdata-center-tracker.html#\1" target="_blank" rel="noopener"' % SITE, svg)
    j = js.replace("go.href = '#' + a.dataset.k;",
        "go.href = '%sdata-center-tracker.html?utm_source=map-embed#' + a.dataset.k; go.target = '_blank'; go.rel = 'noopener';" % SITE)
    j = re.sub(r"\n\s*panel\.scrollIntoView\([^\n]*\n", "\n", j)
    tail = "    var want = (new URLSearchParams(location.search).get('state') || '').toLowerCase().replace(/[^a-z]/g, '');\n" \
           "    if(DATA[want]) svg.querySelector('a.ms[data-k=\"' + want + '\"]').dispatchEvent(new MouseEvent('click', {bubbles:true, cancelable:true}));\n  })();"
    assert j.rstrip().endswith('})();') and 'utm_source=map-embed' in j and 'scrollIntoView' not in j
    j = j.rstrip()[:-5].rstrip() + '\n' + tail
    return f'''<!DOCTYPE html>
<!-- Built by tools/build_map_kit.py from data-center-tracker.html. Do not edit by hand. No visitor tracking on this page. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Who pays for data centers? A fifty-state map</title>
<link rel="canonical" href="{SITE}data-center-tracker.html">
<style>
  :root{{--ink:#16202b;--ink-soft:#48586a;--panel:#fff;--line:#d8dde3;--reg:#2f5d8a;}}
  *{{box-sizing:border-box;}} body{{margin:0;background:#fff;color:var(--ink);font-family:Georgia,"Times New Roman",serif;}}
{css}
  .usmap{{margin:0;padding:14px 16px 12px;max-width:900px;}}
  .usmap-h{{font-size:22px;margin:0 0 2px;}} .sub{{margin:0 0 10px;font-size:15.5px;color:var(--ink-soft);}}
  .credit{{margin:10px 0 0;padding-top:9px;border-top:1px solid var(--line);font-family:"Helvetica Neue",Arial,sans-serif;font-size:13px;line-height:1.5;color:var(--ink-soft);}}
  .credit a{{color:var(--reg);font-weight:600;}}
  body.still .usmap{{border:0;max-width:none;padding:28px 34px 22px;}} body.still .usmap-h{{font-size:34px;}} body.still .sub{{font-size:21px;}}
  body.still .usmap-key{{font-size:17px;}} body.still .credit{{font-size:16px;}} body.still .credit a{{color:var(--ink-soft);text-decoration:none;}}
</style>
</head>
<body>
<div class="usmap">
  <h1 class="usmap-h">Who pays for the power data centers need?</h1>
  <p class="sub" id="sub">Click a state to see what it has done.</p>
  {key}
  {s}
  <div class="usmap-panel" id="mapPanel" aria-live="polite" hidden></div>
  <p class="credit">Map: <a href="{SITE}data-center-tracker.html?utm_source=map-embed" target="_blank" rel="noopener">Dr. Mark McNees, Florida State University</a>. Last checked {checked}. Sources for every state are at markmcnees.com.</p>
</div>
<script>
{j}
</script>
</body>
</html>
'''

def refs(k):
    m = re.search(r'<section class="state" id="%s">(.*?)</section>' % k, h, re.S)
    if m: block = m.group(1)
    else:
        i = h.index('id="%s"' % k)
        ends = [x for x in (h.find('<div class="ostate', i), h.find('</section>', i)) if x > 0]
        block = h[i:min(ends)]
    out = []
    for n in dict.fromkeys(re.findall(r'href="#ref-(\d+)"', block)):
        li = re.search(r'<li id="ref-%s">(.*?)</li>' % n, h, re.S).group(1)
        if re.search(r'class="kind">\s*(Primary|Official)', li):
            out += [html.unescape(u) for u in re.findall(r'href="(https?://[^"]+)"', li)]
    if not out:
        src = re.search(r'<p class="osrc">(.*?)</p>', block, re.S).group(1)
        return [html.unescape(u) for u in re.findall(r'href="(https?://[^"]+)"', src)]
    return list(dict.fromkeys(out))

def table():
    f = io.StringIO(); w = csv.writer(f, lineterminator='\r\n')
    w.writerow(['State', 'Abbreviation', 'Status', 'In the count of %d' % (count['law'] + count['order']),
                'Kind of action', 'What it has done', 'What is still open', 'Full entry', 'Sources (the full entry marks which are primary)', 'Last checked', 'Credit'])
    for k, d in sorted(data.items(), key=lambda x: x[1]['n']):
        w.writerow([d['n'], abbr[k], STATUS[d['c']], 'Yes' if d['c'] in ('law', 'order') else 'No', d['t'], d['a'], d['o'],
                    f'{SITE}data-center-tracker.html#{k}', ' ; '.join(refs(k)), checked, 'Dr. Mark McNees, Florida State University'])
    return '\ufeff' + f.getvalue()

files = {'press/map-embed.html': embed(), 'press/who-pays-fifty-states.csv': table()}
if '--check' in sys.argv:
    old = [p for p, t in files.items() if open(p, encoding='utf-8', newline='').read() != t]
    sys.exit('Out of date: ' + ', '.join(old) if old else 0)
for p, t in files.items():
    open(p, 'w', encoding='utf-8', newline='').write(t)
if '--image' in sys.argv:
    import os
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(); g = b.new_page(viewport={'width': 1200, 'height': 900}, device_scale_factor=2)
        g.goto('file://' + os.path.abspath('press/map-embed.html'))
        g.evaluate("document.body.className='still';document.getElementById('sub').textContent='What each state has done to protect other customers from the cost'")
        g.locator('.usmap').screenshot(path='press/who-pays-map.png'); b.close()
nosrc = [k for k in data if not refs(k)]
print('50 states', count, 'last checked', checked, '| no source link:', nosrc)
