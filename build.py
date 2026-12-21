"""Rebuild the bilingual static pages with Python and markdown-it-py."""
from pathlib import Path
import re
from markdown_it import MarkdownIt

root = Path(__file__).resolve().parent
url = 'https://youshuad.github.io/youshuad/'
repo = 'https://github.com/youshuad/youshuad'
readme = root/'README.md'
intro = readme.read_text(encoding='utf8').strip().split('\n\n')
md = MarkdownIt('commonmark', {'html':False})

for zh in (True, False):
    lang, page, other = ('zh','index.html','en.html') if zh else ('en','en.html','index.html')
    path = root/f'ai-native-organization.{lang}.md'
    blocks = path.read_text(encoding='utf8').strip().split('\n\n')
    title = blocks[0][2:]
    desc = intro[2 if zh else 4]
    if 'two-clocks.jpg' not in ''.join(blocks):
        captions = ['跑者冲过秒表，另一只钟上有人守着包裹等待','从手工木作到机械化家具生产线','穿着新鞋的跑者在周五傍晚沿河慢跑'] if zh else ['A runner races across a stopwatch while a customer waits on the other clock','From a cabinetmaker’s bench to a furniture production line','An evening run by the river in shoes that fit']
        clock, shop, run = [f'![{alt}](./images/{name}.jpg)' for alt,name in zip(captions,['two-clocks','workshop','friday'])]
        blocks[1] += ' · ['+('阅读网页版' if zh else 'Read on the web')+']('+url+('' if zh else page)+')'
        blocks.insert(2,clock)
        second = [i for i,x in enumerate(blocks) if x.startswith('## ')][1]
        blocks.insert(second+3,shop)
        blocks.insert(-1,run)
        path.write_text('\n\n'.join(blocks)+'\n',encoding='utf8')
    hero = md.render(blocks[2]).replace('<img ','<img width="1774" height="887" fetchpriority="high" ')
    body = md.render('\n\n'.join(blocks[3:])).replace('<img ','<img width="1774" height="887" loading="lazy" ')
    headings = re.findall('<h2>(.*?)</h2>',body)
    assert len(headings)==8 and body.count('<img ')==2
    links=''
    for n,h in enumerate(headings,1):
        label=re.sub(r'^(?:[一二三四五六七]、|[1-7]\. )','',h)
        body=body.replace(f'<h2>{h}</h2>',f'<h2 id="s{n}"><small>{n:02}</small>{label}</h2>')
        links+=f'<a href="#s{n}">{n:02}　{label}</a>'
    display=title.replace('，','，<br>').replace('Faster, ','Faster,<br>')
    html=f"""<!doctype html>
<html lang="{'zh-CN' if zh else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · youshuad</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url+('' if zh else page)}">
<link rel="alternate" hreflang="en" href="{url}en.html">
<link rel="alternate" hreflang="zh" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{url}images/two-clocks.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="essay.css">
</head>
<body id="top">
<header><div class="bar"><a class="brand" href="https://github.com/youshuad"><i></i>youshuad</a>
<nav><details><summary>{'目录' if zh else 'Contents'} ﹀</summary><div>{links}</div></details>
<a id="lang" href="{other}" lang="{'en' if zh else 'zh'}">{'English' if zh else '中文'} ↗</a></nav></div><div id="progress"></div></header>
<main>
<div class="topic">{'随笔　 /　 AI 与组织' if zh else 'ESSAYS　 /　 AI & ORGANIZATIONS'}</div>
<h1>{display}</h1>
<figure>{hero}</figure>
<article>{body}</article>
</main>
<footer><a href="{repo}/blob/main/{path.name}">GitHub ↗</a><a href="#top">{'回到顶部' if zh else 'Back to top'} ↑</a></footer>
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
    intro[1 if zh else 3]=f"### [{title}]({url+('' if zh else page)})"
readme.write_text('\n\n'.join(intro[:5])+f'\n\n[![Two clocks]({repo}/raw/main/images/two-clocks.jpg)]({url})\n',encoding='utf8')
