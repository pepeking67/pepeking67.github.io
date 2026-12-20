"""Build Markdown notes and the static GitHub Pages site into docs/."""
from pathlib import Path
import html
import hashlib
import json
import re
import shutil
import subprocess
import markdown
from markdown.extensions.toc import slugify
from urllib.parse import urlparse, parse_qs
from scripts.equation_references import equation_id, link_equation_references, local_note_links, protect_notion_math

root=Path(__file__).resolve().parent
dist=root/'docs'
if dist.exists():shutil.rmtree(dist)
shutil.copytree(root/'src',dist)
# Self-host the math stylesheet and fonts; no runtime CDN is needed.
katex=root/'node_modules/katex/dist'
if not katex.exists():raise SystemExit('Run npm ci before building.')
math_assets=dist/'assets/katex'
math_assets.mkdir(parents=True,exist_ok=True)
css=(katex/'katex.min.css').read_text()
css=re.sub(r',url\([^)]*\.(?:woff|ttf)\)\s*format\([^)]*\)', '',css)
(math_assets/'katex.min.css').write_text(css)
(math_assets/'fonts').mkdir()
for font in (katex/'fonts').glob('*.woff2'):shutil.copy(font,math_assets/'fonts'/font.name)
shutil.copy(root/'node_modules/katex/LICENSE',math_assets/'LICENSE')
notes=json.loads((root/'content/notes/index.json').read_text())
experience_index=root/'content/experiences/index.json'
experiences=json.loads(experience_index.read_text()) if experience_index.exists() else []
course_index=root/'content/courses/index.json'
courses=json.loads(course_index.read_text()) if course_index.exists() else []
entries=notes+experiences+courses
navigation_result=subprocess.run(['node',str(root/'scripts/note_navigation.cjs')],input=json.dumps(notes),text=True,capture_output=True,check=True)
note_navigation=json.loads(navigation_result.stdout)
note_order={slug:index for index,slug in enumerate(note_navigation['orderedSlugs'])}

def render_note_navigation(note):
 neighbors=note_navigation['neighbors'].get(note['slug'],{})
 links=[]
 for direction in ('previous','next'):
  destination=neighbors.get(direction)
  if not destination:continue
  label='← Previous' if direction=='previous' else 'Next →'
  rel='prev' if direction=='previous' else 'next'
  title=html.escape(destination['title'],quote=True)
  href=html.escape(destination['slug']+'.html',quote=True)
  links.append(f'<a class="note-navigation-{direction}" href="{href}" rel="{rel}" aria-label="{direction.title()} note: {title}"><span class="note-navigation-direction">{label}</span><span class="note-navigation-title">{title}</span></a>')
 if not links:return ''
 category=html.escape(note['category'],quote=True)
 return f'<nav class="note-navigation" aria-label="{category} note navigation">'+''.join(links)+'</nav>\n'

asset_map=json.loads((root/'content/notion-assets.json').read_text())
image_dimensions=json.loads((root/'content/image-dimensions.json').read_text())
asset_names={local:parse_qs(urlparse(original).query).get('name',[Path(local).name])[0] for original,local in asset_map.items()}
(dist/'notes').mkdir(exist_ok=True)
(dist/'experiences').mkdir(exist_ok=True)
(dist/'courses').mkdir(exist_ok=True)
valid={'Paper Reviews','Mathematics','Computer Science','Coding','Miscellaneous','Experiences','Courses'}
seen=set();equations=[];prepared=[]
for note in entries:
 assert note['slug'] not in seen,'Duplicate slug'
 seen.add(note['slug']);assert note['category'] in valid
 source_directory=root/('content/experiences' if note['category']=='Experiences' else 'content/courses' if note['category']=='Courses' else 'content/notes')
 path=(source_directory/note['file']).resolve()
 assert path.is_relative_to(source_directory)
 source=path.read_text()
 # Current Notion export syntax is normalized only for presentation.
 if note.get('sourceFormat')=='notion-v2':
  source=re.sub(r'<table-of-contents[^>]*/>', '', source)
  source=re.sub(r'<image source="([^"]+)"\s*/>', r'![](\1)', source)
  source=re.sub(r'<toggle>\s*\n([^\n]+)\n', r'<details>\n<summary>\1</summary>\n', source)
  source=source.replace('</toggle>', '</details>')
  source=re.sub(r'</?p\s*>|<p\s*/>', '\n\n', source)
 code_blocks=[]
 if note['category']=='Experiences' or note.get('preserveCode'):
  def preserve_code(m):
   language=m.group(1).strip()
   if not re.fullmatch(r'[A-Za-z0-9_+-]*',language):language='text'
   code_blocks.append('```'+language+'\n'+m.group(2)+'```')
   return '\n\nMADCAMPCODEBLOCK'+str(len(code_blocks)-1)+'END\n\n'
  source=re.sub(r'```([^\n]*)\n(.*?)```',preserve_code,source,flags=re.S)
 for original,local in note.get('pageLinks',{}).items():
  source=re.sub(r'<page url="'+re.escape(original)+r'">([^<]+)</page>',lambda m:'\n\n['+m.group(1)+']('+local+')\n\n',source)
 if note.get('renderTableCells'):
  source=re.sub(r'<td>(.*?)</td>',lambda m:'<td>'+markdown.markdown(m.group(1)).removeprefix('<p>').removesuffix('</p>')+'</td>',source,flags=re.S)
 # Convert only export/display syntax. Source Markdown remains byte-for-byte intact.
 for original,local in asset_map.items():source=source.replace(original,local)
 if note['category']=='Experiences':
  source=re.sub(r'<unknown[^>]*/>', '',source)
 else:
  source=re.sub(r'<unknown url="([^"]+)"[^>]*/>',lambda m:'\n\n[View embedded link on Notion ↗]('+m.group(1)+')\n\n',source)
 source=re.sub(r'<video src="([^"]+)"[^>]*>\s*</video>',lambda m:'\n\n<div class="note-video" style="margin:24px 0"><button type="button" data-load-video style="padding:10px 16px;border:1px solid #ddd;border-radius:5px;background:#fff;cursor:pointer">Load demo video</button><video hidden controls preload="none" playsinline style="width:100%;max-height:720px" data-video-manifest="'+html.escape(m.group(1),quote=True)+'"></video><p role="status" hidden></p></div>\n\n',source)
 if note['category']=='Experiences':source=re.sub(r'^(Tab\s*\d+\s*:[^\n]+)$',r'## \1',source,flags=re.M)
 source=re.sub(r'<table_of_contents[^>]*\s*/>', '', source)
 source=re.sub(r'<callout[^>]*>', '\n\n<div class="note-callout" markdown="1">\n\n',source)
 source=source.replace('</callout>', '\n\n</div>\n\n')
 source=source.replace('<details>', '<details markdown="1">')
 source=re.sub(r'<empty-block[^>]*\s*/>', '\n\n', source)
 source=re.sub(r'^\s*</?(?:columns|column)\b[^>]*>\s*$', '', source, flags=re.M)
 source=re.sub(r'^\s*(!\[.*)',r'\1',source,flags=re.M)
 def attachment(m):
  local=m.group(1)
  return '\n\n['+asset_names.get(local,Path(local).name)+']('+local+')\n\n'
 source=re.sub(r'<(?:file|pdf) src="([^"]+)"[^>]*>.*?</(?:file|pdf)>',attachment,source,flags=re.S)
 source=re.sub(r'<span underline="true">(.*?)</span>',r'<u>\1</u>',source,flags=re.S)
 source=re.sub(r'\s*\{(?:color|toggle)="[^"\n]*"(?:\s+[^}\n]*)?\}', '',source)
 source=re.sub(r'\*\*[ \t]+\*\*(?=\s|$)', '',source)
 # Bold with trailing whitespace is valid in Notion; normalize its delimiter placement for HTML.
 source=re.sub(r'\*\*([^*\n]+)\*\*',lambda m:m.group(1)[:len(m.group(1))-len(m.group(1).lstrip())]+'**'+m.group(1).strip()+'**'+m.group(1)[len(m.group(1).rstrip()):],source)

 def stash(display,tex):
  tex=tex.strip()
  if note.get('sourceFormat')=='notion-v2':
   tex=re.sub(r'<br\s*/?>', '', tex)
   # Repair an export wrapper without changing the visible equation text.
   tex=tex.replace(r'\text{Def. (Continuous equation})', r'\text{Def. (Continuous equation)}')
  index=len(equations);equations.append({'tex':tex,'display':display,'note':note['slug']})
  placeholder=f'NOTIONMATHPLACEHOLDER{index:06d}END'
  return ('\n\n'+placeholder+'\n\n') if display else placeholder
 # Protect math before Markdown can interpret underscores, escapes, and angle brackets.
 if note.get('sourceFormat')=='notion-v2':
  source=protect_notion_math(source,stash)
 else:
  source=re.sub(r'\$\$\s*\n?(.*?)\n?\$\$|\$`(.*?)`\$',lambda m:stash(m.group(1) is not None,m.group(1) if m.group(1) is not None else m.group(2)),source,flags=re.S)
 source=source.replace(r'\<','&lt;').replace(r'\>','&gt;')
 # Notion indents ordinary prose and callouts with tabs. They are not code blocks.
 source=re.sub(r'^>\s*\n[\t ]+([^\n]+)', r'\n> \1\n\n',source,flags=re.M)
 if note['category']=='Experiences':
  # Keep project directory trees and code indentation intact.
  lines=source.splitlines(keepends=True);in_code=False;unindented=[]
  for line in lines:
   if line.lstrip().startswith(('```','~~~')):in_code=not in_code
   unindented.append(line if in_code else re.sub(r'^(?:\t| {4})+([^\n]+)',r'\n\1\n',line))
  source=''.join(unindented)
 else:source=re.sub(r'^(?:\t| {4})+([^\n]+)', r'\n\1\n',source,flags=re.M)
 # Notion exports adjacent paragraph/list blocks without Markdown's blank lines.
 # Add display-only boundaries so bullets do not become inline paragraph text.
 if note.get('sourceFormat') in {'notion','notion-v2'}:
  lines=source.splitlines();normalized=[];in_code=False
  is_list=lambda line:bool(re.match(r'^\s*(?:[-+*]|\d+[.)])\s+',line))
  for i,line in enumerate(lines):
   if line.lstrip().startswith(('```','~~~')):in_code=not in_code
   if not in_code and i and line.strip() and lines[i-1].strip():
    previous=lines[i-1]
    starts_list=is_list(line) and not is_list(previous)
    ends_list=is_list(previous) and not is_list(line) and not line.startswith(('  ','\t'))
    if starts_list or ends_list:normalized.append('')
   normalized.append(line)
  source='\n'.join(normalized)
 # One page title, then a consistent section hierarchy for all imported reviews.
 if note['category']!='Courses':
  source=re.sub(r'^(#{1,5})(?= )',r'#\1',source,flags=re.M)
 md=markdown.Markdown(extensions=['fenced_code','tables','toc','md_in_html','sane_lists'],extension_configs={'toc':{'slugify':lambda value,separator:slugify(re.sub(r'NOTIONMATHPLACEHOLDER\d+END','formula',value),separator)}})
 # Notion escapes literal tildes in prose; leave code and protected TeX intact.
 if note.get('sourceFormat')=='notion-v2':md.ESCAPED_CHARS.append('~')
 for i,block in enumerate(code_blocks):source=source.replace('MADCAMPCODEBLOCK'+str(i)+'END',block)
 if note.get('introduction'):
  source=note['introduction']+'\n\n[코딩애플 원본 영상 ↗]('+note['videoUrl']+')\n\n'+source
 rendered=md.convert(source)
 prepared.append((rendered,md.toc))
result=subprocess.run(['node',str(root/'scripts/render_math.cjs')],input=json.dumps(equations),text=True,capture_output=True,check=True)
math_results=json.loads(result.stdout)
errors=[{'note':e['note'],'tex':e['tex'],'error':r['error']} for e,r in zip(equations,math_results) if 'error' in r]
if errors:
 print(json.dumps(errors,ensure_ascii=False,indent=2))
 raise SystemExit(f'{len(errors)} math expressions could not be rendered.')
for note,(rendered,toc) in zip(entries,prepared):
 tags={}
 if note.get('equationReferenceLabels'):
  for i,equation in enumerate(equations):
   if equation['note']==note['slug'] and equation['display']:
    tag=re.search(r'\\tag\*?\{([^{}]+)\}',equation['tex'])
    if tag:
     label=tag.group(1)
     if label in tags:raise SystemExit(f'Duplicate equation tag {label} in {note["slug"]}')
     tags[label]=i
  missing=set(note['equationReferenceLabels'])-set(tags)
  if missing:raise SystemExit(f'Missing equation tags in {note["slug"]}: {missing}')
  rendered=link_equation_references(rendered,note['equationReferenceLabels'])
 def replace(m):
  index=int(m.group(1));result=math_results[index]['html']
  for label,tag_index in tags.items():
   if index==tag_index:
    return '<span class="equation-target" id="'+equation_id(label)+'">'+result+'</span>'
  return result
 rendered=re.sub(r'NOTIONMATHPLACEHOLDER(\d+)END',replace,rendered)
 toc=re.sub(r'NOTIONMATHPLACEHOLDER(\d+)END',replace,toc)
 rendered=rendered.replace('href="/p/', 'href="https://app.notion.com/p/')
 if note.get('internalNoteLinks'):
  folder='experiences' if note['category']=='Experiences' else 'courses' if note['category']=='Courses' else 'notes'
  rendered=local_note_links(rendered,entries,folder)
 # Image requests go to durable local assets and wait until needed.
 rendered=re.sub(r'<img (?![^>]*loading=)', '<img loading="lazy" decoding="async" ',rendered)
 if 'notion-file-block://' in rendered:raise SystemExit(f'Unresolved image or attachment in {note["slug"]}')
 def pack_image(m):
  pack,key=m.group(1).split('#',1)
  width,height=image_dimensions[key]
  placeholder=f'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 {width} {height}%22%3E%3C/svg%3E'
  return f'src="{placeholder}" width="{width}" height="{height}" data-image-pack="../{pack}" data-image-key="{key}"'
 rendered=re.sub(r'src="(assets/notes/pack-[^"#]+\.json#[^"]+)"',pack_image,rendered)
 # Paths are relative to the standalone review page, including PDF downloads.
 rendered=rendered.replace('data-video-manifest="assets/', 'data-video-manifest="../assets/').replace('src="assets/', 'src="../assets/').replace('href="assets/', 'href="../assets/')
 esc=lambda value:html.escape(str(value),quote=True)
 meta=' · '.join(esc(note.get(k,'')) for k in ('category','topic','paperYear','period') if note.get(k))
 is_experience=note['category']=='Experiences'
 is_course=note['category']=='Courses'
 folder='experiences' if is_experience else 'courses' if is_course else 'notes'
 home_anchor=folder
 back_label='All experiences' if is_experience else 'All courses' if is_course else 'All notes'
 footer_label='Back to experiences' if is_experience else 'Back to courses' if is_course else 'Back to all notes'
 skip_label='Skip to content' if is_experience or is_course else 'Skip to review'
 paper=(f'<a href="{esc(note["paperUrl"])}" target="_blank" rel="noopener noreferrer">Original paper ↗</a>' if note.get('paperUrl') else '')
 if is_experience:
  paper=' '.join(f'<a href="{esc(link["url"])}" target="_blank" rel="noopener noreferrer">{esc(link["label"])} ↗</a>' for link in note.get('codeLinks',[]))
 if is_course:
  paper=f'<a href="{esc(note["courseUrl"])}" target="_blank" rel="noopener noreferrer">Course website ↗</a>'
  if note.get('certificateUrl'):
   certificate_url=note['certificateUrl']
   if not urlparse(certificate_url).scheme and not certificate_url.startswith('/'):
    certificate_url='../'+certificate_url
   paper+=f' <a href="{esc(certificate_url)}" target="_blank" rel="noopener noreferrer">Certificate ↗</a>'
 authors=f'<p class="review-authors">{esc(note["authors"])}</p>' if note.get('authors') else ''
 version=hashlib.sha256((dist/'style.css').read_bytes()).hexdigest()[:12]
 loader_version=hashlib.sha256((dist/'note-assets.js').read_bytes()).hexdigest()[:12]
 media_loader=f'<script src="../madcamp-media.js?v={hashlib.sha256((root / "src" / "madcamp-media.js").read_bytes()).hexdigest()[:12]}" defer></script>' if 'data-video-manifest=' in rendered else ''
 image_loader=f'<script src="../note-assets.js?v={loader_version}" defer></script>' if 'data-image-pack=' in rendered else ''
 equation_assets=''
 if 'data-equation-ref=' in rendered:
  for filename,kind in [('equation-preview.css','style'),('equation-preview.js','script')]:
   asset_version=hashlib.sha256((dist/filename).read_bytes()).hexdigest()[:12]
   equation_assets+=(f'<link rel="stylesheet" href="../{filename}?v={asset_version}">' if kind=='style' else f'<script src="../{filename}?v={asset_version}" defer></script>')
 outline=f'<aside class="review-outline" aria-label="Table of contents"><details open><summary>On this page</summary>{toc}</details></aside>' if '<li>' in toc else ''
 navigation=render_note_navigation(note)
 navigation_assets=''
 if navigation:
  navigation_version=hashlib.sha256((dist/'note-navigation.css').read_bytes()).hexdigest()[:12]
  navigation_assets=f'<link rel="stylesheet" href="../note-navigation.css?v={navigation_version}">'
 page=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(note['title'])} — Kim Su Hwan</title>
<meta name="description" content="{esc(note.get('summary') or note['title'])}">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../style.css?v={version}"><link rel="stylesheet" href="../assets/katex/katex.min.css">
{image_loader}{media_loader}{equation_assets}{navigation_assets}</head><body class="review-page"><a class="skip" href="#review-body">{skip_label}</a>
<header class="review-topbar"><a href="../index.html">Kim Su Hwan</a><a href="../index.html#{home_anchor}">← {back_label}</a></header>
<main class="review-shell"><article class="review-article"><header class="review-header"><p class="note-meta">{meta}</p><h1>{esc(note['title'])}</h1>{authors}<div class="review-links">{paper}</div></header>
<div class="review-body" id="review-body">{rendered}</div>
{navigation}<footer class="review-footer"><a href="../index.html#{home_anchor}">← {footer_label}</a><a href="#">Back to top ↑</a></footer></article>{outline}</main>
</body></html>'''
 page='\n'.join(line.rstrip() for line in page.splitlines())+'\n'
 (dist/folder/f'{note["slug"]}.html').write_text(page)
 note['contentUrl']=f'{folder}/{note["slug"]}.html'
notes.sort(key=lambda n:note_order[n['slug']])
(dist/'notes.json').write_text(json.dumps(notes,ensure_ascii=False))
# Version asset URLs so readers always receive the matching script and stylesheet.
index=(dist/'index.html').read_text()
course_rows=[]
for course in courses:
 esc=lambda value:html.escape(str(value),quote=True)
 certificate=(f'<a class="course-button" href="{esc(course["certificateUrl"])}" target="_blank" rel="noopener noreferrer" aria-label="Certificate for {esc(course["title"])}">Certificate ↗</a>' if course.get('certificateUrl') else f'<button class="course-button" type="button" disabled title="Certificate not added yet" aria-label="Certificate for {esc(course["title"])} — not added yet">Certificate</button>')
 course_rows.append(f'''<article class="experience course-row"><div class="course-copy"><h3><a href="{esc(course['courseUrl'])}" target="_blank" rel="noopener noreferrer">{esc(course['title'])}</a></h3><p class="experience-role">{esc(course['topic'])}</p><p class="experience-description">{esc(course['summary'])}</p></div><div class="course-actions"><a class="course-button" href="courses/{esc(course['slug'])}.html" aria-label="Note for {esc(course['title'])}">Note</a>{certificate}</div></article>''')
index=index.replace('<!-- COURSE_ROWS -->','\n'.join(course_rows))
for filename,attribute in [('note-order.js','src'),('script.js','src'),('style.css','href'),('courses.css','href')]:
 version=hashlib.sha256((dist/filename).read_bytes()).hexdigest()[:12]
 index=index.replace(f'{attribute}="{filename}"',f'{attribute}="{filename}?v={version}"')
(dist/'index.html').write_text(index)
(dist/'.nojekyll').touch()
print(f'Built {len(notes)} notes, {len(experiences)} experience pages, and {len(courses)} course pages with {len(equations)} rendered equations.')
