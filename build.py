"""Rebuild the bilingual static pages with Python and markdown-it-py."""
from pathlib import Path
import re
from markdown_it import MarkdownIt

root = Path(__file__).resolve().parent
url = 'https://youshuad.github.io/AI-Native/'
repo = 'https://github.com/youshuad/AI-Native'

import json
from html import escape
md=MarkdownIt('commonmark', {'html':False})
posts=json.loads((root/'series.json').read_text(encoding='utf8'))
assert len(set(post['slug'] for post in posts))==len(posts)
readme=['# AI-Native',f'[系列首页]({url}) · [English]({url}en.html) · [更新说明](PUBLISHING.md)',
        '当 AI 能接手越来越多的日常工作，企业该如何重新分工？这个系列从日常生活和商业实践出发，讨论人、技术与组织的关系。',
        'As AI takes on more of the daily work, how should we organize companies? Essays on people, technology, and the way we work.']
for zh in (True,False):
  lang, home, switch, back = ('zh','index.html','en.html','系列目录') if zh else ('en','en.html','index.html','All essays')
  entries=[]
  for num,post in reversed(list(enumerate(posts,1))):
    slug=post['slug']
    assert re.fullmatch('[a-z0-9-]+',slug)
    cover=post['cover']
    assert (root/cover).is_file()
    page=f'{slug}.{lang}.html'
    other=f"{slug}.{'en' if zh else 'zh'}.html"
    path=root/f'{slug}.{lang}.md'
    blocks=path.read_text(encoding='utf8').strip().split('\n\n')
    title=escape(blocks[0][2:])
    desc=escape(post[lang])
    post[lang+'_title']=title
    hero = md.render(blocks[2]).replace('<img ','<img width="1774" height="887" fetchpriority="high" ')
    body = md.render('\n\n'.join(blocks[3:])).replace('<img ','<img width="1774" height="887" loading="lazy" ')
    headings = re.findall('<h2>(.*?)</h2>',body)
    assert headings and '<img ' in hero
    links=''
    for n,h in enumerate(headings,1):
        label=re.sub(r'^(?:[一二三四五六七八九十]+、|[0-9]+\. )','',h)
        body=body.replace(f'<h2>{h}</h2>',f'<h2 id="s{n}"><small>{n:02}</small>{label}</h2>')
        links+=f'<a href="#s{n}">{n:02}　{label}</a>'
    display=title.replace('，','，<br>',1).replace('Faster, ','Faster,<br>') if slug=='ai-native-organization' else title
    if slug=='who-follows-up':
        display=title.replace('，','，<br>').replace('Have to','Have<br>to')
    if slug=='who-decides':
        display=title.replace('，','，<br>').replace(', ',',<br>')
    html=f"""<!doctype html>
<html lang="{'zh-CN' if zh else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · AI-Native</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url+page}">
<link rel="alternate" hreflang="en" href="{url}{slug}.en.html">
<link rel="alternate" hreflang="zh" href="{url}{slug}.zh.html">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{url}{cover}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="essay.css">
</head>
<body id="top">
<header><div class="bar"><a class="brand" href="{home}"><i></i>AI-Native</a>
<nav><details><summary>{'目录' if zh else 'Contents'} ﹀</summary><div>{links}</div></details>
<a id="lang" href="{other}" lang="{'en' if zh else 'zh'}">{'English' if zh else '中文'} ↗</a></nav></div><div id="progress"></div></header>
<main>
<div class="topic">{'系列　 /　 AI 与组织' if zh else 'ESSAY　 /　 AI & ORGANIZATIONS'}</div>
<h1>{display}</h1>
<figure>{hero}</figure>
<article>{body}</article>
</main>
<footer><a href="{home}">← {back}</a><a href="{repo}/blob/main/{path.name}">GitHub ↗</a><a href="#top">{'回到顶部' if zh else 'Back to top'} ↑</a></footer>
<script>
const menu=document.querySelector('details'), bar=document.querySelector('#progress'), lang=document.querySelector('#lang');
document.addEventListener('click',e=>{{if(!menu.contains(e.target)||e.target.closest('a')) menu.open=false}});
document.addEventListener('keydown',e=>{{if(e.key==='Escape') menu.open=false}});
const headings=[...document.querySelectorAll('h2')];
function update(){{
 bar.style.transform='scaleX('+scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)+')';
 const h=headings.filter(el=>el.getBoundingClientRect().top<innerHeight*.4).pop();
 lang.href='{other}'+(h?'#'+h.id:'');
}}
addEventListener('scroll',update,{{passive:true}});update();
</script>
</body></html>"""
    (root/page).write_text(html,encoding='utf8')

    entries.append(f"""<a class="entry" href="{page}"><img src="{cover}" alt=""><div>
<small>{'第' if zh else 'ESSAY '}{num:02}{'篇' if zh else ''}</small>
<h2>{title}</h2><p>{desc}</p><b>{'阅读全文' if zh else 'Read essay'}　→</b></div></a>""")
  lead='当 AI 接手越来越多的日常工作，我们还会用今天的方式组织一家公司吗？' if zh else 'As AI takes on more of the daily work, would we still organize a company the way we do today?'
  html=f"""<!doctype html>
<html lang="{'zh-CN' if zh else 'en'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI-Native · {'系列文章' if zh else 'Essays'} · youshuad</title>
<link rel="canonical" href="{url if zh else url+home}">
<link rel="alternate" hreflang="zh" href="{url}"><link rel="alternate" hreflang="en" href="{url}en.html">
<meta name="description" content="{lead}"><meta property="og:title" content="AI-Native · youshuad">
<meta property="og:description" content="{lead}"><meta property="og:image" content="{url}{posts[-1]['cover']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="essay.css"><link rel="stylesheet" href="series.css"></head>
<body><header><div class="bar"><a class="brand" href="https://github.com/youshuad"><i></i>youshuad</a>
<nav><a href="{repo}">GitHub ↗</a><a href="{switch}">{'English' if zh else '中文'}</a></nav></div></header>
<main class="shelf"><div class="topic">{'系列随笔　 /　 人、技术与组织' if zh else 'ESSAYS　 /　 PEOPLE, TECHNOLOGY & WORK'}</div>
<h1>AI<span>-</span>Native</h1><p class="lead">{lead}</p>
{''.join(entries)}</main>
<footer><a href="https://github.com/youshuad">@youshuad</a><a href="{repo}">{'系列仓库' if zh else 'Series repository'} ↗</a></footer></body></html>"""
  (root/home).write_text(html,encoding='utf8')
for num,post in reversed(list(enumerate(posts,1))):
    slug=post['slug']
    readme.extend([f"## {num:02} · [{post['zh_title']}]({url}{slug}.zh.html)",
        f"[{post['en_title']}]({url}{slug}.en.html)",
        f"[![{post['zh_title']}]({post['cover']})]({url}{slug}.zh.html)",
        f"[中文 Markdown]({slug}.zh.md) · [English Markdown]({slug}.en.md)"])
(root/'README.md').write_text('\n\n'.join(readme)+'\n',encoding='utf8')
