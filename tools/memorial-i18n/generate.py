#!/usr/bin/env python3
"""Generate the Arabic memorial from the maintained English HTML source.
Only translate text/accessible labels; never rewrite archived media or quotations.
Run from the repository root: python tools/memorial-i18n/generate.py [--check]
"""
import argparse, html, json, re, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'docs/memorial.html'
OUT=ROOT/'docs/ar/memorial.html'
HERE=Path(__file__).resolve().parent
def table(path):
    return dict(line.rstrip('\n').split('\t',1) for line in path.read_text().splitlines() if line.strip())
TEXT=table(HERE/'ar-text.tsv')
UI=table(HERE/'ar-ui.tsv')
WORDS={**TEXT,**UI}
# Keep official project names, technical names and authors in their original form.
KEEP=set('Munchy Bytes|LinkedIn|ResearchGate|Google Scholar|ORCID|GitHub|Stack Overflow|Stack Exchange|Top Web Development Voice|MUC|USAL|MathletiX|Yala Tour|Facebook Developer Circles Beirut|Women in Data Science (WiDS) 2019|Cassie Kozyrkov|Free Dev. Certifications|Community Writer Programs|Profile Compass|Tech Blog|Web3Forms|English|en|العربية|DOI ↗|PDF ↗|f|↗|◐|“|×|‹|›|*|,'.split('|'))
missing=set()
def tr(s):
    if s in WORDS:return WORDS[s]
    if s in KEEP or not re.search('[A-Za-z]',s):return s
    if re.match(r'^(?:FedEvD:|FedDQ:|Social Networks Serving Web Feeds:|Ahmad Traboulsi,|Hussein Hazimeh,|20\d\d ·|React\.js,|Android Studio,)',s):return s
    missing.add(s)
    return s
PEOPLE={'Zahraa Swaidan':'زهراء سويدان','Hassan Shahrour':'حسن شحرور','Hadi Soufan':'هادي صوفان','Nour Salloum':'نور سلّوم','Hadi Fadlallah':'هادي فضل الله','Sophia Chen':'Sophia Chen','Ossama Noureddine':'أسامة نور الدين','Hiba Rezek':'هبة رزق','Haidar Jomaa':'حيدر جمعة','Fouad Mehsen':'فؤاد محسن','Lynn El Moussaoui':'لين الموسوي'}
def attr(s,k):
    if s in WORDS:return WORDS[s]
    if s.startswith('Ahmad Traboulsi: '):return s # verbatim original screenshot text, as accessible equivalent
    for name,ar in PEOPLE.items():
        if s==f'Enlarge Ahmad’s comment on {name}’s post': return f'تكبير تعليق أحمد على منشور {ar}'
        if s==f'Ahmad’s comment on {name}’s post': return f'تعليق أحمد على منشور {ar}'
        if s==f'Enlarge screenshot from {name}’s LinkedIn post':return f'تكبير لقطة منشور {ar} على LinkedIn'
        if s.startswith(name+' · '):return ar+' · '+WORDS.get(s.split(' · ',1)[1],s.split(' · ',1)[1])
    if s.startswith('Ahmad Traboulsi on '):return 'أحمد طرابلسي على '+s.split(' on ',1)[1]
    if s.startswith('Screenshot from '):return 'لقطة من منشور '+next((ar for name,ar in PEOPLE.items() if name in s),'الطالب')+' على LinkedIn، وفيه تقدير لتوجيه الدكتور أحمد طرابلسي'
    if s.startswith('Nour Salloum’s LinkedIn post'):return 'منشور نور سلّوم على LinkedIn عن Yala Tour، وفيه شكر للدكتور أحمد طرابلسي'
    if s.startswith('Ahmad.Tr —'):return 'Ahmad.Tr — حساب Stack Exchange'
    if s.startswith('Ahmad Traboulsi — Stack Exchange'):return 'أحمد طرابلسي — حساب Stack Exchange'
    if s.startswith(('http','assets/')) or s in KEEP:return s
    if k=='content' and s not in WORDS:return s
    if k=='data-caption' and ' · ' in s:
        x,y=s.split(' · ',1);return WORDS.get(x,x)+' · '+WORDS.get(y,y)
    if s in {'Form language / لغة النموذج','Read this memorial in Arabic'}:return s
    if k=='placeholder':return s
    return tr(s)
# Preserve markup byte-for-byte except targeted strings, incl. SVG viewBox/case and script/style bodies.
TOKENS=re.compile(r'<!--.*?-->|<script\b[^>]*>.*?</script\s*>|<style\b[^>]*>.*?</style\s*>|<textarea\b[^>]*>.*?</textarea\s*>|<(?:[^>"\']|"[^"]*"|\'[^\']*\')*>',re.I|re.S)
ATTR=re.compile(r'(?P<pre>\b(?P<key>aria-label|aria-roledescription|title|alt|data-caption|data-video-note|content)=")(?P<value>[^"]*)"')
def tags(tag):
    def sub(m):
        v=html.unescape(m['value'])
        return m['pre']+html.escape(attr(v,m['key']),quote=True)+'"' if v else m.group()
    tag=ATTR.sub(sub,tag)
    tag=re.sub(r'\bhref="(#.*?)"',r'href="ar/memorial.html\1"',tag) if not tag.startswith('<base') else tag
    return tag
def trans_segment(raw,skip):
    if skip or not raw.strip():return raw
    v=html.unescape(raw.strip())
    # JS form retains original EN strings; existing built-in localization handles form itself.
    t=tr(v)
    if t==v:return raw
    return raw[:len(raw)-len(raw.lstrip())]+html.escape(t,quote=False)+raw[len(raw.rstrip()):]
def localized_script(t):
    # Localized runtime labels only; built-in bilingual form's English originals remain intact.
    keys=['Switch to light mode','Switch to dark mode','Show less','Show more','Memorial image','Memory. Use left and right arrow keys to change memory.','LinkedIn profile','View screenshots','View screenshot','Memories could not be loaded. Please refresh the page.','Copy HTML','HTML copied.','HTML selected. Copy it using your browser or keyboard.']
    for k in keys:t=t.replace(json.dumps(k,ensure_ascii=False),json.dumps(WORDS[k],ensure_ascii=False))
    t=t.replace('"Copied"','"تم النسخ"')
    t=t.replace('"Testimonial "+(selected+1)+" of "+memoryCards.length','"الشهادة "+(selected+1)+" من "+memoryCards.length')
    t=t.replace('+" of "+memoryCards.length','+" من "+memoryCards.length')
    t=t.replace('"Show all "+memoryCards.length+" testimonials"','"عرض جميع الشهادات ("+memoryCards.length+")"')
    t=t.replace('"slide"','"شهادة"')
    t=t.replace('var step=event.key==="ArrowRight"?1:-1','var step=event.key==="ArrowLeft"?1:-1')
    t=t.replace('var step=dx<0?1:-1','var step=dx>0?1:-1')
    t=t.replace('fetch("data/testimonials.json",{cache:"no-cache"}).then(function(r){if(!r.ok)throw Error("load");return r.json()}).then(function(entries){','Promise.all([fetch("data/testimonials.json",{cache:"no-cache"}).then(function(r){if(!r.ok)throw Error("load");return r.json()}),fetch("data/testimonials-ar.json",{cache:"no-cache"}).then(function(r){if(!r.ok)throw Error("translation");return r.json()}).catch(function(){return {}})]).then(function(result){var entries=result[0],translations=result[1];')
    t=t.replace('var article=node("article","words-card");','var translation=translations[t.name]||{},displayName=translation.name||t.name,sourceDisplay=({"USAL graduation ceremony":"حفل التخرج في جامعة USAL","LinkedIn post":"منشور LinkedIn","LinkedIn comment":"تعليق على LinkedIn","LinkedIn recommendation":"توصية على LinkedIn"})[t.source]||t.source;var article=node("article","words-card");article.lang=t.language||"en";article.dir=t.language==="ar"?"rtl":"ltr";')
    t=t.replace('article.appendChild(quote);var foot=', '''article.appendChild(quote);if(translation.quote){article.lang="ar";article.dir="rtl";quote.lang="ar";quote.dir="rtl";quote.textContent=translation.quote;var note=node("small","words-translation-note","ترجمة عربية للشهادة الأصلية");article.insertBefore(note,quote);var original=node("button","words-original","عرض النص الأصلي");original.type="button";original.setAttribute("aria-pressed","false");original.addEventListener("click",function(){var show=original.getAttribute("aria-pressed")!=="true";original.setAttribute("aria-pressed",String(show));quote.textContent=show?t.quote:translation.quote;quote.lang=show?t.language:"ar";quote.dir=show?"ltr":"rtl";note.textContent=show?"النص الأصلي":"ترجمة عربية للشهادة الأصلية";original.textContent=show?"عرض الترجمة العربية":"عرض النص الأصلي"});article.appendChild(original)}var foot=''')
    # Keep the attribution in Arabic reading order even when a mixed-language
    # quotation has an intentionally LTR article (e.g. Zahraa Swaidan).
    t=t.replace('var foot=node("footer");','var foot=node("footer");foot.dir="rtl";foot.lang="ar";')
    t=t.replace('var name=node("strong","",t.name)','var name=node("strong","",displayName)')
    t=t.replace('t.name+" on LinkedIn (opens in a new tab)"','displayName+" على LinkedIn (يفتح في علامة تبويب جديدة)"')
    t=t.replace('var line=node("small","",v);','var line=node("small","",(v===t.relationship&&translation.relationship)||({"USAL graduate":"خريج جامعة USAL","USAL Graduate":"خريج جامعة USAL","Research collaborator · IEEE MENACOMM 2025 co-author":"زميلة في البحث · مؤلفة مشاركة في IEEE MENACOMM 2025","Tribute to Dr. Ahmad and fellow Lebanese professors":"كلمة وفاء للدكتور أحمد وزملائه الأساتذة اللبنانيين"})[v]||v);')
    t=t.replace('article.dir==="rtl"?"ar-LB":"en"','"ar-LB"').replace('[t.source,date]','[sourceDisplay,date]').replace('article.dir==="rtl"?"المصدر:":"Source:"','"المصدر:"')
    t=t.replace('node("a","source-link",t.source)','node("a","source-link",sourceDisplay)').replace('node("span","",t.source)','node("span","",sourceDisplay)')
    t=t.replace('"View original LinkedIn screenshot"+(screenshots.length>1?"s":"")+" for "+t.name','"عرض اللقطات الأصلية على LinkedIn — "+displayName')
    t=t.replace('if(submissionsOpen||testing){open.disabled=false;availability.textContent=testing?"Submission form in test mode.":"All submissions are reviewed before publication.";','setWordsLang("ar");if(submissionsOpen||testing){open.disabled=false;availability.textContent=previewMode?"نسخة معاينة؛ لن تُرسل أي مشاركة.":testing?"النموذج في وضع الاختبار.":"تُراجع جميع المشاركات قبل نشرها.";')
    # The structured data uses the same primary entity and canonical language URL.
    if 'application/ld+json' in t:
        t=t.replace('"inLanguage": "en"','"inLanguage": "ar"').replace('"https://munchy-bytes.github.io/memorial.html"','"https://munchy-bytes.github.io/ar/memorial.html"')
        for k in ('Remembering Ahmad Traboulsi · Munchy Bytes','Remember Ahmad Traboulsi through photographs, his work as an educator and researcher, and memories shared by his students.'):
            t=t.replace(k,WORDS[k])
    return t
def build():
    source=BASE.read_text()
    out=[];last=0;form=False
    for m in TOKENS.finditer(source):
        out.append(trans_segment(source[last:m.start()],form))
        tag=m.group()
        if tag.startswith('<dialog') and 'id="words-dialog"' in tag:form=True
        if tag.lower().startswith('<script'):tag=localized_script(tag)
        elif tag.lower().startswith(('<style','<!--')):pass
        elif tag.lower().startswith('<textarea'):
            pos=tag.index('>')+1;tag=tags(tag[:pos])+tag[pos:]
        elif not form:tag=tags(tag)
        out.append(tag);last=m.end()
        if tag=='</dialog>':form=False
    out.append(trans_segment(source[last:],form))
    result=''.join(out)
    result=result.replace('<html lang="en"><head>','<html lang="ar" dir="rtl"><head><base href="../">',1)
    result=result.replace('id="personal-remembrance" aria-labelledby="remembrance-title" lang="en"','id="personal-remembrance" aria-labelledby="remembrance-title" lang="ar"')
    result=result.replace('<link rel="canonical" href="https://munchy-bytes.github.io/memorial.html">','<link rel="canonical" href="https://munchy-bytes.github.io/ar/memorial.html">')
    result=result.replace('<meta property="og:url" content="https://munchy-bytes.github.io/memorial.html">','<meta property="og:url" content="https://munchy-bytes.github.io/ar/memorial.html">\n<meta property="og:locale" content="ar_LB">')
    assert result.count('<a id="memorial-language-switch" class="memorial-language-switch" href="ar/memorial.html" hreflang="ar" lang="ar" dir="rtl">عربي</a>')==1
    result=result.replace('<a id="memorial-language-switch" class="memorial-language-switch" href="ar/memorial.html" hreflang="ar" lang="ar" dir="rtl">عربي</a>','<a id="memorial-language-switch" class="memorial-language-switch" href="memorial.html" hreflang="en" lang="en" dir="ltr">English</a>',1)
    result=result.replace('id="words-prev"','id="words-prev"').replace('aria-label="الشهادة السابقة">‹','aria-label="الشهادة السابقة">›').replace('aria-label="الشهادة التالية">›','aria-label="الشهادة التالية">‹')
    # Localize only the memorial flair gallery; English assets stay unchanged.
    flair_start=result.index('<section class="mem-section" id="flairs"')
    flair_end=result.index('</section>',flair_start)+len('</section>')
    flair=result[flair_start:flair_end]
    flair=flair.replace('data-flair-appearance="light"','data-flair-appearance="light" data-flair-language="ar"',1)
    flair=flair.replace('assets/memorial/flairs/','assets/memorial/flairs/ar/')
    flair=flair.replace('https://munchy-bytes.github.io/memorial.html','https://munchy-bytes.github.io/ar/memorial.html')
    flair=flair.replace('alt="In loving memory of Ahmad Traboulsi"','alt="وفاءً لذكرى أحمد طرابلسي"')
    # The Arabic portrait seal includes Ahmad's name below the portrait.
    assert flair.count('width="116" height="72"')==2
    flair=flair.replace('width="116" height="72"','width="116" height="88"')
    result=result[:flair_start]+flair+result[flair_end:]
    # Translate the two archived screenshots as separate, clearly labelled text.
    # The exact image and source link are retained in the shared English template.
    archived=json.loads((HERE/'archived-ar.json').read_text())
    def archived_block(key, collapsible=False):
        item=archived[key]
        assert item['source'] in result, f"Missing archived source for {key}"
        title=html.escape(item['heading'])
        paras=''.join('<p>'+html.escape(paragraph)+'</p>' for paragraph in item['paragraphs'])
        if item.get('hashtags'):
            paras+='<p lang="ar" dir="rtl">'+html.escape(item['hashtags'])+'</p>'
        quote='<blockquote>'+paras+'</blockquote>'
        if collapsible:
            return '<details class="archived-translation" id="'+key+'-translation" lang="ar" dir="rtl"><summary>'+title+'</summary>'+quote+'</details>'
        proverb=''
        if item.get('proverb'):
            proverb='<blockquote class="cv-proverb"><p>«'+html.escape(item['proverb'])+'»</p><cite>'+html.escape(item['proverb_attribution'])+'</cite></blockquote>'
        return '<div class="archived-translation" id="cv-translation" lang="ar" dir="rtl"><h4>'+title+'</h4>'+proverb+quote+'</div>' 
    cv_end='</figure>\n</div></section>\n<script>(function(){\n var documentPreview'
    assert result.count(cv_end)==1
    result=result.replace(cv_end,'</figure>'+archived_block('cv')+'\n</div></section>\n<script>(function(){\n var documentPreview',1)
    conference_end='</figure>\n    </div>\n    <figure class="conference-graduation">'
    assert result.count(conference_end)==1
    result=result.replace(conference_end,'</figure>\n    </div>'+archived_block('menacomm',True)+'\n    <figure class="conference-graduation">',1)
    graduation_end='</figure>\n  </div>\n</section>\n<section class="mem-section digital-footprint" id="digital-footprint"'
    assert result.count(graduation_end)==1
    result=result.replace(graduation_end,'</figure>'+archived_block('lynn-graduation',True)+'\n  </div>\n</section>\n<section class="mem-section digital-footprint" id="digital-footprint"',1)
    # Shared-header script creates a few English labels at DOMContentLoaded. Localize them without changing other sites.
    tail='<script>document.addEventListener("DOMContentLoaded",()=>{const f=document.querySelector(".mb-flower");if(f){f.href=location.pathname+"#main";f.title="في ذكرى أحمد";f.setAttribute("aria-label",f.title)}const s=document.querySelector(".mb-auto");if(s){s.title="استخدام مظهر النظام";s.setAttribute("aria-label",s.title)}const l=document.querySelector(".mb-settings label");if(l&&l.firstChild&&l.firstChild.nodeType===3)l.firstChild.textContent="الحركة";const nav=document.querySelector("#mb-explore a[href=\'/memorial.html\']");if(nav)nav.href=location.pathname});</script>'
    result=result.replace('</head>','<style>\n'+(HERE/'rtl.css').read_text()+'\n</style></head>',1).replace('</body></html>',tail+'</body></html>')
    return '<!-- Arabic edition: generated from docs/memorial.html; edit the translation resources, not this file. -->\n'+result
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    result=build()
    original=json.loads((ROOT/'docs/data/testimonials.json').read_text());translated=json.loads((ROOT/'docs/data/testimonials-ar.json').read_text())
    for t in original:
        if t['language']=='en':
            assert translated.get(t['name'],{}).get('quote'),f'Translation required: {t["name"]}'
    if missing:
        print('Untranslated review items:');print('\n'.join(sorted(missing)))
    if args.check:
        assert OUT.read_text()==result,'Arabic file is outdated; regenerate it'
    else:
        OUT.parent.mkdir(exist_ok=True);OUT.write_text(result)
