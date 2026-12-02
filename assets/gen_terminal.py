"""Generate an animated terminal SVG for the GitHub profile README."""
import sys
from html import escape

OUT = sys.argv[1]

W = 820
FS = 15            # font size
CW = FS * 0.6      # monospace char width (approx)
LH = 24            # line height
PAD_X = 24
TOP = 40 + 30      # title bar + first baseline offset

C = {
    "bg": "#0d1117", "bar": "#161b22", "border": "#30363d",
    "prompt": "#ff9900", "path": "#58a6ff", "cmd": "#e6edf3",
    "out": "#8b949e", "ok": "#3fb950", "hl": "#ff9900", "dim": "#6e7681",
}

# Each line: (kind, [(text, color), ...])  kind: cmd (typed) | out (appears)
P = [("joao", C["prompt"]), ("@", C["dim"]), ("cloud", C["path"]), (":~$ ", C["dim"])]
LINES = [
    ("cmd", P + [("whoami", C["cmd"])]),
    ("out", [("João Victor · DevOps & Cloud Engineer @ Araújo S.A.", C["out"])]),
    ("out", [("Computer Engineering @ CEFET-MG · AWS Student Builder Campus Leader", C["out"])]),
    ("gap", []),
    ("cmd", P + [("terraform apply -auto-approve", C["cmd"])]),
    ("out", [("✓ ", C["ok"]), ("aws_rds.legacy_upgrade    ", C["out"]), ("-$36k/year", C["hl"]), (" in cloud spend", C["out"])]),
    ("out", [("✓ ", C["ok"]), ("azure_pipeline.go_apis    ", C["out"]), ("deployed → ec2", C["out"])]),
    ("out", [("Apply complete! ", C["ok"]), ("Resources: 2 changed, 0 destroyed.", C["out"])]),
    ("gap", []),
    ("cmd", P + [("kubectl get skills", C["cmd"])]),
    ("out", [("NAME                                         STATUS", C["dim"])]),
    ("out", [("go  python  aws  terraform  docker  k8s      ", C["cmd"]), ("Running", C["ok"])]),
    ("gap", []),
    ("prompt", P),
]

TYPE_SPEED = 0.055   # s per char
PAUSE_AFTER_CMD = 0.45
OUT_STEP = 0.18
HOLD = 5.0

# --- timing ---
t = 0.6
timed = []  # (y, kind, segments, start, dur, nchars_typed, prefix_chars)
y = TOP
for kind, segs in LINES:
    if kind == "gap":
        y += LH * 0.5
        t += 0.25
        continue
    text_len = sum(len(s) for s, _ in segs)
    if kind == "cmd":
        prefix = sum(len(s) for s, _ in P)
        typed = text_len - prefix
        start = t
        dur = typed * TYPE_SPEED
        timed.append((y, kind, segs, start, dur, typed, prefix))
        t = start + dur + PAUSE_AFTER_CMD
    elif kind == "out":
        timed.append((y, kind, segs, t, 0, 0, 0))
        t += OUT_STEP
    else:  # final prompt
        timed.append((y, kind, segs, t, 0, 0, 0))
        prompt_y, prompt_start = y, t
    y += LH

TOTAL = t + HOLD
H = int(y + 6)

def pct(x):
    return f"{100 * x / TOTAL:.3f}%"

css = [f"""
text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace; font-size: {FS}px; white-space: pre; }}
.l {{ animation-duration: {TOTAL:.2f}s; animation-iteration-count: infinite; }}
"""]
body = []
for i, (ly, kind, segs, start, dur, typed, prefix) in enumerate(timed):
    tspans = "".join(f'<tspan fill="{col}">{escape(s)}</tspan>' for s, col in segs)
    body.append(f'<text x="{PAD_X}" y="{ly}" xml:space="preserve">{tspans}</text>')
    if kind == "cmd":
        # Prompt appears instantly, then the command is typed one char at a time:
        # a background-coloured cover slides right in character-sized steps.
        x0 = PAD_X + prefix * CW
        css.append(f"""
@keyframes a{i} {{
  0% {{ transform: translateX(0); opacity: 1; }}
  {pct(start)} {{ transform: translateX(0); animation-timing-function: steps({typed}, end); }}
  {pct(start + dur)} {{ transform: translateX({typed * CW:.1f}px); animation-timing-function: step-end; }}
  {pct(start + dur + 0.02)} {{ transform: translateX({W}px); }}
  100% {{ transform: translateX({W}px); }}
}}
@keyframes p{i} {{ 0%, {pct(start - 0.15)} {{ opacity: 1; }} {pct(start - 0.149)}, 100% {{ opacity: 0; }} }}
.a{i} {{ animation-name: a{i}; }} .p{i} {{ animation-name: p{i}; }}""")
        body.append(f'<rect class="l a{i}" x="{x0:.1f}" y="{ly - FS}" width="{W}" height="{LH}" fill="{C["bg"]}"/>')
        body.append(f'<rect class="l p{i}" x="{PAD_X}" y="{ly - FS}" width="{prefix * CW + 2:.1f}" height="{LH}" fill="{C["bg"]}"/>')
    else:
        css.append(f"""
@keyframes a{i} {{ 0%, {pct(start)} {{ opacity: 1; }} {pct(start + 0.001)}, 100% {{ opacity: 0; }} }}
.a{i} {{ animation-name: a{i}; animation-timing-function: step-end; }}""")
        body.append(f'<rect class="l a{i}" x="{PAD_X - 2}" y="{ly - FS}" width="{W}" height="{LH}" fill="{C["bg"]}"/>')

# blinking cursor after the final prompt
cx = PAD_X + sum(len(s) for s, _ in P) * CW
css.append(f"""
@keyframes cur {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
@keyframes curshow {{ 0%, {pct(prompt_start)} {{ visibility: hidden; }} {pct(prompt_start + 0.001)}, 100% {{ visibility: visible; }} }}
.cursor {{ animation: cur 1s step-end infinite; }}
.cursorwrap {{ animation: curshow {TOTAL:.2f}s step-end infinite; }}""")
cursor = (f'<g class="cursorwrap"><rect class="cursor" x="{cx:.1f}" y="{prompt_y - FS + 2}" '
          f'width="{CW:.1f}" height="{FS + 3}" fill="{C["prompt"]}"/></g>')

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Animated terminal: João Victor, DevOps &amp; Cloud Engineer">
<style>{''.join(css)}
</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{C['bg']}" stroke="{C['border']}"/>
<path d="M0.5 36 V10.5 a10 10 0 0 1 10 -10 H{W - 10.5} a10 10 0 0 1 10 10 V36 Z" fill="{C['bar']}" stroke="{C['border']}"/>
<circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>
<text x="{W / 2}" y="23" text-anchor="middle" fill="{C['dim']}" style="font-size:13px">joao@cloud: ~</text>
{chr(10).join(body)}
{cursor}
</svg>
"""
open(OUT, "w").write(svg)
print(f"wrote {OUT}  {W}x{H}  cycle={TOTAL:.1f}s")
