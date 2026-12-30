#!/usr/bin/env python3
"""Generate the three aligned progression rows in docs/exact.svg."""
from pathlib import Path
rows = [
    (1424014323012131633, "First 19 terms of AP20", False, True),
    (1424014323021831323, "Last 19 terms of AP20", True, False),
    (3159249467691543593, "Exact AP19", False, False),
]
out = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="270" viewBox="0 0 1040 270" role="img" aria-labelledby="t d">
<title id="t">Which runs contain exactly nineteen primes?</title>
<desc id="d">Each row shows nineteen prime terms. The first run extends on the right, the second on the left. The third has a composite on each side.</desc>
<rect width="1040" height="270" rx="14" fill="#102c3c"/>
<g font-family="ui-sans-serif,system-ui,sans-serif" fill="#f3f6fa">
<text x="25" y="34" font-size="16" font-weight="600">Step  9,699,690</text>
<g text-anchor="middle" fill="#a8c9d3" font-size="15">
<text x="322" y="34">p − d</text>
<text x="627" y="34">p  ·  p + d  ·  …  ·  p + 18d</text>
<text x="932" y="34">p + 19d</text></g>
<path d="M25 51H1015M25 111H1015M25 171H1015M25 231H1015" fill="none" stroke="#315164"/>''']
for i, (start,label,left,right) in enumerate(rows):
    y = 81 + 60*i
    color = "#7de2c2" if i == 2 else "#f3f6fa"
    out += [f'<text x="25" y="{y-4}" font-size="17" font-weight="600" fill="{color}">{label}</text>',
            f'<text x="25" y="{y+17}" font-family="monospace" font-size="15" fill="#c6dbe2">{start}</text>',
            f'<path d="M{322 if left else 375} {y}H{932 if right else 879}" stroke="#459990" stroke-width="2"/>']
    for j in range(19):
        out.append(f'<circle cx="{375+28*j}" cy="{y}" r="6.8" fill="#7de2c2"/>')
    for x,extends in [(322,left),(932,right)]:
        if extends:
            out.append(f'<circle cx="{x}" cy="{y}" r="9" stroke="#7de2c2" stroke-width="3" fill="#102c3c"/>')
        else:
            out.append(f'<path d="M{x-6} {y-6}l12 12m0 -12l-12 12" stroke="#ffc17a" stroke-linecap="round" stroke-width="3"/>')
out.append('''<circle cx="32" cy="251" r="6" fill="#7de2c2"/>
<circle cx="199" cy="251" r="7" stroke="#7de2c2" stroke-width="2" fill="none"/>
<path d="M380 246l10 10m0 -10l-10 10" stroke="#ffc17a" stroke-width="3"/>
<g fill="#c6dbe2" font-size="14"><text x="48" y="256">Prime in run</text><text x="215" y="256">Extending prime</text><text x="405" y="256">Composite neighbor</text></g>
</g></svg>''')
(Path(__file__).resolve().parents[1] / "docs/exact.svg").write_text("\n".join(out) + "\n")
