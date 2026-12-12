import re, html, markdown, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
src = (AQUI.parent / 'MANUAL_TECNICO.md').read_text(encoding='utf-8')
# mermaid blocks → placeholders
mer = []
def keep(m):
    mer.append(m.group(1)); return f"\n\nMERMAID{len(mer)-1}\n\n"
src2 = re.sub(r"```mermaid\n(.*?)```", keep, src, flags=re.S)
body = markdown.markdown(src2, extensions=['tables', 'fenced_code', 'toc', 'sane_lists'])
for i, m in enumerate(mer):
    body = body.replace(f"<p>MERMAID{i}</p>", f'<figure class="diag"><pre class="mermaid">{html.escape(m)}</pre></figure>')
# notes: blockquotes starting with Funcional/Técnico
body = re.sub(r"<blockquote>\s*<p><strong>Funcional</strong>", '<blockquote class="fun"><p><strong>Funcional</strong>', body)
body = re.sub(r"<blockquote>\s*<p><strong>Técnico</strong>", '<blockquote class="tec"><p><strong>Técnico</strong>', body)
body = body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
# split off h1 + intro
heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
nav = "".join(f'<a href="#{i}">{re.sub("<.*?>","",t)}</a>' for i, t in heads)
body = re.sub(r'<h1[^>]*>.*?</h1>', '', body, count=1)
page = f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Agente Scouting Pro · manual técnico</title>
<meta name="claude:search" content="Manual técnico de un agente de IA para scouting de fútbol: mapa conceptual, arquitectura, flujos de procesos y de datos en diagramas, instalación local en Windows y ejecución manual de cada skill y script. Notas funcionales y técnicas para responder preguntas. Formato de documentación técnica de una sola columna.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600&family=Inter:wght@400;600&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0d0e18);--ink:light-dark(#14110f,#ecebf3);--ac:light-dark(#1d2bd8,#8d97ff);--mut:light-dark(#5d6170,#a3a7b8);--ln:light-dark(#e3e5ec,#262838);--sf:light-dark(#f4f5f9,#161827);--fun:light-dark(#eef0ff,#181b3a);--tec:light-dark(#f3f4f6,#1b1c27)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}html{{scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}}
h1,h2,h3{{font-family:Spectral,Georgia,serif;font-weight:600;line-height:1.1}}
a{{color:var(--ac)}}code{{font:14px "JetBrains Mono",ui-monospace,monospace;overflow-wrap:anywhere}}
pre,.scroll{{overflow-x:auto}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style></head><body>
<style>
.hero{{background:var(--ac);color:#fff;padding:48px 20px 40px}}.hero>div{{max-width:1080px;margin:auto;display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:32px;align-items:center}}
.hero h1{{font-size:clamp(34px,5vw,52px);margin:0 0 12px;color:#fff}}.hero p{{margin:0 0 8px;opacity:.92;max-width:60ch}}
.hero .k{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}}.hero .k b{{display:block;font:600 40px/1 Spectral,serif}}.hero .k span{{font-size:13px;opacity:.85}}
.hero .k div{{border-top:2px solid rgba(255,255,255,.5);padding-top:10px}}
@media(max-width:760px){{.hero>div{{grid-template-columns:minmax(0,1fr)}}}}
nav.scroll{{display:flex;gap:6px;padding:10px 16px;border-bottom:1px solid var(--ln);background:var(--bg);white-space:nowrap}}
nav.scroll a{{flex:none;text-decoration:none;font-size:13.5px;padding:8px 10px;border-radius:6px;color:var(--ink)}}nav.scroll a:hover{{background:var(--sf)}}
@media(min-width:900px){{nav.scroll{{position:sticky;top:0;z-index:5}}}}
</style>
<header class="hero"><div><div><h1>Agente Scouting Pro · manual técnico</h1>
<p>Cómo está construido, cómo se instala en tu ordenador y cómo se ejecuta cada skill a mano o con Claude. Con notas funcionales y técnicas para responder preguntas.</p>
<p style="font-size:14px;opacity:.8">v0.5.0 · 12/12/2026 · copia en GitHub: docs/MANUAL_TECNICO.md</p></div>
<div class="k"><div><b>27</b><span>skills</span></div><div><b>5</b><span>subagentes</span></div><div><b>17</b><span>scripts Python</span></div><div><b>9</b><span>pruebas de regresión</span></div><div><b>3</b><span>modos: con IA, manual, híbrido</span></div><div><b>0</b><span>cambios sin tu SÍ</span></div></div></div></header>
<nav class="scroll" aria-label="Secciones">{nav}</nav>
<style>
main{{max-width:900px;margin:auto;padding:24px 18px 80px}}main h2{{font-size:clamp(26px,3.4vw,34px);margin:56px 0 14px;padding-top:12px;border-top:3px solid var(--ac)}}
main h3{{font-size:21px;margin:30px 0 8px}}
table{{border-collapse:collapse;width:100%;font-size:14.5px;margin:12px 0}}th,td{{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--ln)}}th{{font-weight:600;background:var(--sf)}}
pre{{background:var(--sf);border:1px solid var(--ln);border-radius:8px;padding:14px;position:relative;font-size:13.5px;line-height:1.5}}pre code{{font-size:13.5px}}
blockquote{{margin:14px 0;padding:10px 16px;border-left:4px solid var(--mut);background:var(--tec);border-radius:0 8px 8px 0}}blockquote p{{margin:4px 0}}
blockquote.fun{{border-color:var(--ac);background:var(--fun)}}
figure.diag{{margin:18px 0;padding:16px;border:1px solid var(--ln);border-radius:10px;background:light-dark(#fff,#11131f);overflow-x:auto}}figure.diag pre{{background:none;border:0;padding:0}}
.copy{{position:absolute;top:8px;right:8px;font:600 12px Inter,sans-serif;padding:6px 10px;border-radius:6px;border:1px solid var(--ln);background:var(--bg);color:var(--ink);cursor:pointer}}
li{{margin:3px 0}}
</style>
<main>{body}</main>
<script src="mermaid.min.js"></script>
<script>{{
const dark=document.documentElement.dataset.theme==='dark'||(!document.documentElement.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);
try{{mermaid.initialize({{startOnLoad:false,theme:dark?'dark':'neutral',securityLevel:'strict',fontFamily:'Inter'}});mermaid.run({{querySelector:'pre.mermaid'}});}}catch(e){{}}
for(const p of document.querySelectorAll('main pre:not(.mermaid)')){{const b=document.createElement('button');b.className='copy';b.textContent='Copiar';
b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(p.querySelector('code')?.innerText||p.innerText);b.textContent='Copiado'}}catch(e){{b.textContent='Selecciona y copia'}}setTimeout(()=>b.textContent='Copiar',1500)}});p.appendChild(b)}}
}}</script></body></html>'''
(AQUI / 'index.html').write_text(page, encoding='utf-8')
print(len(page))
