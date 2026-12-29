"""Run python build-notes.py after a post or notes metadata change. Requires Markdown==3.8.2."""
from pathlib import Path
from html import escape as esc
import json,re,markdown

from html.parser import HTMLParser
BASE='https://binv.ai'
def get(p):return Path(p).read_text(encoding='utf-8')
def save(p,x):Path(p).write_bytes(x.encode())
notes=json.loads(get('binv-data.json'))['notes']
notes.sort(key=lambda n:n['date'],reverse=True)
lookup={n['slug']:n for n in notes}
assert len(lookup)==len(notes)
template=get('notes.html')
before=template.split('<main class="wrap" id="main">')[0]
before=re.sub(r'<script>\s*const oldSlug=.*?</style>', '', before, flags=re.S)
after='<footer>'+template.split('<footer>')[1].split('</footer>')[0]+'</footer>\n</body></html>\n'
def head(x,title,desc,url,typ):
 x=re.sub('<title>.*?</title>','<title>'+esc(title)+'</title>',x)
 for key,val in [('name="description"',desc),('property="og:title"',title),('property="og:description"',desc),('property="og:type"',typ),('property="og:url"',BASE+url)]:
  x=re.sub('<meta '+key+' [^>]*>\n?','',x)
  x=x.replace('</head>',f'<meta {key} content="{esc(val)}">\n</head>')
 return x
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  if tag not in ('a','p','ul','ol','li','h2','h3','em','strong','blockquote','img','br','code','hr','pre'):raise ValueError(tag)
  for k,v in attrs:
   if k not in ('href','src','alt','title','width','loading'):raise ValueError(k)
   if k in ('href','src') and not (v.startswith('https://') or re.match('^/[^/]',v)):raise ValueError(v)
Path('read').mkdir(exist_ok=True)
items=[]
other={'/music':'BINV MUSIC에서 곡 듣기','/workbench':'AI와 함께 쓰는 작업실','/ideas':'아이디어가 자라는 과정 보기','/now':'지금 만들고 있는 것'}
for n in notes:
 slug=n['slug']
 assert re.fullmatch('[a-z0-9-]+',slug)
 path='/read/'+slug
 title=n['title'];desc=n['summary']
 items.append(f'<li><a href="{path}"><div class="meta"><b>{esc(n["series"])}</b>{n["date"]}</div><div><h2>{esc(title)}</h2><p>{esc(desc)}</p></div></a></li>')
 md=get('posts/'+slug+'.md').replace('/notes?n=','/read/')
 body=markdown.markdown(md)
 Check().feed(body)
 links=[]
 for key in n['related']:
  if key in lookup:
   href='/read/'+key;label=lookup[key]['title']
  else:href=key;label=other[key]
  links.append(f'<a href="{href}">{esc(label)}<span aria-hidden="true">→</span></a>')
 assert len(set(links))==len(links) and slug not in n['related']
 info={'@context':'https://schema.org','@type':'BlogPosting','headline':title,'description':desc,'datePublished':n['date'],'inLanguage':'ko','author':{'@type':'Person','name':'BIN','url':BASE+'/'},'mainEntityOfPage':BASE+path,'image':BASE+'/binv-header.jpg'}
 html=head(before,n['searchTitle']+' — BINV',desc,path,'article').replace('</head>',f'''<link rel="canonical" href="{BASE+path}">
<script type="application/ld+json">{json.dumps(info,ensure_ascii=False).replace('<','&lt;')}</script>
<style>
.note .body,.note h1,.continue{{overflow-wrap:anywhere;word-break:keep-all}}
.continue{{margin:3rem 0 0;border-top:2px solid #345b9d;padding-top:1.4rem}}
.continue h2{{font-size:1rem;margin:0 0 .7rem;color:#345b9d}}
.continue a{{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1rem 0;text-decoration:none;border-bottom:1px solid #dce2e9;font-size:1.075rem;line-height:1.55}}
.continue a:hover,.continue a:focus-visible{{text-decoration:underline;color:#345b9d}}
.continue span{{color:#345b9d}}
</style></head>''')
 html+=f'''<main class="wrap" id="main">
<article class="note" style="padding-top:clamp(3rem,8vw,5rem)">
<p class="meta"><b>{esc(n['series'])}</b> <time datetime="{n['date']}">{n['date']}</time></p>
<h1>{esc(title)}</h1><div class="horizon" aria-hidden="true"></div>
<div class="body">{body}</div>
<nav class="continue" aria-label="이어서 보기"><h2>이어서 보기</h2>{''.join(links)}</nav>
<a class="back" href="/notes">모든 기록 보기</a></article></main>\n'''+after
 save('read/'+slug+'.html',html)
# Keep the legacy URL resolver on the list page only.
start='<!-- notes:start -->';end='<!-- notes:end -->'
assert start in template and end in template
save('notes.html',template.split(start)[0]+start+'\n'+'\n'.join(items)+'\n'+end+template.split(end)[1])
sm=get('sitemap.xml')
sm=re.sub(r'  <url><loc>https://binv.ai/read/[^\n]+\n','',sm)
rows=''.join(f'  <url><loc>{BASE}/read/{n["slug"]}</loc><lastmod>{n.get("modified",n["date"])}</lastmod></url>\n' for n in notes)
save('sitemap.xml',sm.replace('</urlset>',rows+'</urlset>'))
