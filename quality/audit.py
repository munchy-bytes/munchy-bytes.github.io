"""Offline browser checks against a combined Pages tree, without third-party requests."""
import json, os, re, sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit, unquote, urldefrag
from xml.etree import ElementTree
from playwright.sync_api import sync_playwright
from catalogs import inspect

site=Path('site').resolve()
reports=Path('reports')
reports.mkdir(exist_ok=True)
base='https://munchy-bytes.github.io/'
issues, warnings=set(),set()
external=defaultdict(set)
anchors=defaultdict(set)
references=[]
indexable=set()
def error(message): issues.add(message)
def review(message): warnings.add(message)

def local(url):
    path=unquote(urlsplit(url).path).lstrip('/')
    file=(site/path).resolve()
    if not file.is_relative_to(site):return None
    return file/'index.html' if file.is_dir() else file

def link(url, source):
    if url.startswith(('data:','blob:','mailto:','tel:')):return
    p=urlsplit(url)
    if not p.hostname or p.scheme not in ('https','http') or p.username or p.password:
        error(f'{source}: invalid URL {url[:150]}')
    elif p.hostname!=urlsplit(base).hostname:
        external[urldefrag(url).url].add(source)
    else:
        file=local(url)
        if not file or not file.is_file():error(f'{source}: missing {p.path}')
        elif p.fragment and file.suffix=='.html':
            references.append((file,unquote(p.fragment),source))

def serve(route):
    url=route.request.url
    if url.startswith(base):
        file=local(url)
        if file and file.is_file():return route.fulfill(path=file)
        error('Missing request '+urlsplit(url).path)
    route.abort()

def check_page(page,file,theme):
    route=file.relative_to(site).as_posix().removesuffix('index.html')
    url=base+route
    name=route or '/'
    page.emulate_media(color_scheme=theme,reduced_motion='reduce')
    page.set_viewport_size({'width':1366,'height':900})
    page.goto(url,wait_until='networkidle')
    page.add_script_tag(path=os.environ.get('AXE','node_modules/axe-core/axe.min.js'))
    if theme=='light':
        if name in ('memorial.html','ar/memorial.html'):
            switch=page.locator('#mb-bar .mb-settings #memorial-language-switch')
            expected='English' if name.startswith('ar/') else 'عربي'
            if switch.count()!=1 or switch.inner_text().strip()!=expected:
                error(name+': incorrect destination-language button')
            elif not switch.evaluate("""el=>{const s=getComputedStyle(el);return s.borderTopStyle==='solid' && s.borderTopWidth==='1px' && s.height==='38px'}"""):
                error(name+': missing language-button border or wrong control height')
            if page.locator('#mb-bar nav').evaluate('el=>getComputedStyle(el).justifyContent')!='center':
                error(name+': navigation links not centered')
            padding=page.locator('#mb-bar').evaluate("el=>[getComputedStyle(el).paddingLeft,getComputedStyle(el).paddingRight].map(parseFloat)")
            if any(value>25 for value in padding):error(name+': excessive header gutter')
            arabic=name.startswith('ar/')
            settings=page.locator('.mb-analytics-settings')
            panel=page.locator('#mb-analytics-consent')
            if settings.count()!=1 or settings.inner_text() != ('خيارات الخصوصية' if arabic else 'Privacy settings'):
                error(name+': privacy settings language mismatch')
            if panel.count()!=1 or panel.get_attribute('dir')!=('rtl' if arabic else 'ltr'):
                error(name+': privacy panel direction mismatch')
            else:
                expected_choices=['سماح','رفض'] if arabic else ['Allow','Decline']
                if panel.locator('.mb-analytics-choice').all_text_contents()!=expected_choices:
                    error(name+': privacy choices language mismatch')


        if name=='ar/memorial.html':
            page.wait_for_selector('#words-grid .words-card footer',state='attached')
            alignment=page.locator('#words-grid .words-card footer').evaluate_all("""els=>els.map(footer=>({
                author:footer.querySelector('strong')?.textContent,
                direction:getComputedStyle(footer).direction,
                details:[...footer.querySelectorAll('.words-attribution,strong,small,.words-source')].map(el=>getComputedStyle(el).textAlign)
            }))""")
            for item in alignment:
                if item['direction']!='rtl' or any(value!='right' for value in item['details']):
                    error(f"{name}: testimonial attribution not right-aligned: {item['author']}")
        anchors[file].update(page.locator('[id]').evaluate_all('els=>els.map(e=>e.id)'))
        for target in page.locator('a[href],img[src],script[src],link[href],video[poster],source[src]').evaluate_all('els=>els.map(e=>e.href||e.src||e.poster).filter(u=>typeof u==="string"&&!u.startsWith("data:"))'):
            link(target,name)
        if page.locator('link[rel=canonical]').count()!=1 or page.locator('link[rel=canonical]').first.get_attribute('href')!=url:
            error(name+': canonical mismatch')
        if not page.locator('meta[name=robots][content*=noindex]').count():indexable.add(url)
        for key in ['description','og:title','og:type','og:description','og:url','og:image','og:image:alt','twitter:card','twitter:image']:
            tag=page.locator(f'meta[name="{key}"],meta[property="{key}"]')
            if tag.count()!=1 or not tag.first.get_attribute('content'):
                error(name+': missing or duplicate '+key)
            elif key in ('og:image','twitter:image'):link(tag.get_attribute('content'),name)
            elif key=='og:url' and tag.get_attribute('content')!=url:error(name+': wrong og:url')
        schema=page.locator('script[type="application/ld+json"]')
        if not schema.count() or json.loads(schema.first.text_content()).get('url')!=url:error(name+': invalid structured data')
        if name=='/':
            raw=(site/'FreeDevCertifications/catalog.js').read_text()
            entries=json.loads(raw.split('=',1)[1].strip(' ;\n'))['active']
            from datetime import datetime,timezone
            now=datetime.now(timezone.utc)
            day=now.date().isoformat()
            available=0
            for row in entries:
                terms=(row[7] or {}) if len(row)>7 else {}
                closed=(datetime.fromisoformat(terms['claimClosesAt'])<=now if terms.get('claimClosesAt')
                        else (terms.get('claimBy') or day)<day)
                # Existing vouchers remain listed until exam expiry. Only full
                # scholarships leave the directory at the application deadline.
                if row[3]=='Full scholarship' and ((terms.get('opens') or day)>day or closed):
                    continue
                if (terms.get('examBy') or day)>=day:
                    available+=1
            writer=json.loads((site/'CommunityWriterPrograms/catalog.json').read_text())
            leads=sum((e.get('review') or {}).get('observation') not in ('paused','redirected') for e in writer['entries'])
            for id,count in [('mb-certs',available),('mb-writers',leads)]:
                if page.locator('#'+id).inner_text().split()[0]!=str(count):error(f"Landing statistic {id}: expected {count}, found {page.locator('#'+id).inner_text()}")
            for id in ['mb-certs','mb-skills','mb-writers']:
                if not re.search(r'\d',page.locator('#'+id).inner_text()):error('Missing landing statistic '+id)
        if page.locator('#memorial-tribute[open]').count():error(name+': unexpected popup')
        # Resolve against the displayed page rather than requiring a literal fragment.
        # The Arabic page uses a base URL for shared assets and an explicit local target.
        valid_skip=page.locator('a.skip[href]').evaluate_all('els=>els.some(el=>el.href===new URL("#main",location.href).href)')
        if not valid_skip or not page.locator('#main').count():error(name+': missing skip link')
        page.locator('#mb-open').focus()
        page.keyboard.press('Enter')
        if not page.locator('#mb-explore[open]').count():error(name+': keyboard navigation unavailable')
        page.keyboard.press('Escape')
        page.wait_for_function("document.activeElement.id==='mb-open'")
        page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))")
        if not page.evaluate('document.activeElement.id==="mb-open"'):error(name+': focus did not return')
        if page.locator('button.mb-flower').count():
            page.locator('button.mb-flower').focus()
            page.keyboard.press('Enter')
            if not page.locator('#memorial-tribute[open]').count(): error(name+': tribute did not open')
            if page.locator('#memorial-tribute-continue:visible,#memorial-tribute-dismiss:visible').count():error(name+': obsolete action visible')
            page.keyboard.press('Escape')
            page.wait_for_function("document.activeElement.classList.contains('mb-flower')")
            if not page.evaluate("document.activeElement.classList.contains('mb-flower')"):error(name+': missing tribute focus return')
    results=page.evaluate("""async()=> (await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations""")
    for result in results:
        for node in result['nodes']:
            error(f"{name} {theme}: {result['id']} {node['target']} {node['failureSummary']}")
    for width in (320,768,1366):
        page.set_viewport_size({'width':width,'height':820})
        if page.evaluate('document.documentElement.scrollWidth>innerWidth+1'):error(f'{name}: overflow at {width}')
        if not page.locator('#mb-bar label select').is_visible():error(f'{name}: missing motion preference')

summary=inspect(site,error,review,link)
pages=sorted(site.rglob('*.html'))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROME') or None)
    page=browser.new_page()
    page.set_default_timeout(6500)
    page.route('**/*',serve)
    page.on('pageerror',lambda exc:error(f'{page.url} script: {exc}'))
    for file in pages:
        for theme in ('light','dark'):
            try:check_page(page,file,theme)
            except Exception as exc:error(f'{file.name} {theme}: {exc}')
    browser.close()
for file,fragment,source in references:
    if fragment not in anchors[file] and file.parent.name!='ProfileCompass':
        error(f'{source}: unknown anchor {file.name}#{fragment}')
mapped={e.text for e in ElementTree.parse(site/'sitemap.xml').findall('.//{*}loc')}
if mapped!=indexable:error(f'Sitemap mismatch: {mapped ^ indexable}')
if 'Sitemap: '+base+'sitemap.xml' not in (site/'robots.txt').read_text():error('Missing sitemap in robots.txt')
(reports/'urls.json').write_text(json.dumps({u:sorted(labels) for u,labels in sorted(external.items())},indent=2))
(reports/'review.txt').write_text('\n'.join(sorted(warnings))+'\n')
(reports/'errors.txt').write_text('\n'.join(sorted(issues))+'\n')
print(summary)
print(f'{len(pages)} pages in two themes, {len(external)} external links, {len(issues)} errors, {len(warnings)} review items.')
for finding in sorted(issues):
    print('  '+finding.replace('\n',' '))
sys.exit(bool(issues))
