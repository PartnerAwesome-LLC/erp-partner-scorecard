"""Self-contained embed generator for the payments-partner-tracker dashboard.

Rebuilds embed.html (scoped, body-only fragment) and embed.js (loader) from index.html.
Reverse-engineered from the committed embed.html (commit 33446b0) after the original
shared helper (/home/user/workspace/dashboards-2026-07/_gen_embeds.py) was lost.

Transform rules for embed.html:
  * The single <style> block of index.html is kept, with every selector scoped under
    `.<slug>-embed`:  `:root`/`html`/`body` -> `.<slug>-embed`;
    `[data-theme=...]` -> `.<slug>-embed[data-theme=...], .<slug>-embed [data-theme=...]`;
    anything else -> `.<slug>-embed <selector>`. At-rules (@media ...) are kept as is.
    Whitespace between rules is dropped; declaration blocks are kept verbatim.
  * The <body> content is copied verbatim inside
    `<div class="<slug>-embed" data-theme="dark">`.
"""
import re
from pathlib import Path


def _scope_selector(sel: str, scope: str) -> str:
    sel = sel.strip()
    if sel in (':root', 'html', 'body'):
        return scope
    if sel.startswith('[data-theme'):
        return f'{scope}{sel}, {scope} {sel}'
    return f'{scope} {sel}'


def scope_css(css: str, scope: str) -> str:
    def repl(m):
        sel = m.group(1).strip()
        if sel.startswith('@'):
            return sel + ' {'
        return ', '.join(_scope_selector(s, scope) for s in sel.split(',')) + '{'
    return re.sub(r'([^{}]+)\{', repl, css)


def build_embed_html(index_html: str, slug: str) -> str:
    m = re.search(r'<style>\n(.*?)</style>', index_html, re.S)
    if not m:
        raise ValueError('no <style> block found in index.html')
    b0 = index_html.find('<body>\n')
    b1 = index_html.rfind('</body>')
    if b0 < 0 or b1 < 0:
        raise ValueError('no <body> found in index.html')
    body = index_html[b0 + len('<body>\n'):b1]
    scope = f'.{slug}-embed'
    css = scope_css(m.group(1), scope)
    return (f'<style>\n{css}\n</style>\n'
            f'<div class="{slug}-embed" data-theme="dark">\n\n'
            f'{body}\n</div>\n')


def generate_embed(repo: Path, slug: str, base_url: str, write_js: bool = True) -> None:
    repo = Path(repo)
    index_html = (repo / 'index.html').read_text(encoding='utf-8')
    (repo / 'embed.html').write_text(build_embed_html(index_html, slug), encoding='utf-8')
    # embed.js is static per slug/base_url; keep the committed loader unless it is missing.
    js = repo / 'embed.js'
    if write_js and not js.exists():
        raise FileNotFoundError('embed.js missing; restore it from git history (loader is static)')
