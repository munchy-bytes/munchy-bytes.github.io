"""Validate published data without executing the catalog scripts."""
import json, re
from datetime import date, datetime, timezone


def inspect(site, error, review, link):
    today = datetime.now(timezone.utc).date()
    seen = set()

    def unique(group, value):
        key = (group, ' '.join(value.casefold().split()))
        if key in seen:
            error(f'Duplicate {group}: {value}')
        seen.add(key)

    def required(row, fields, title):
        for field in fields.split():
            if not str(row.get(field) or '').strip():
                error(f'{title}: missing {field}')

    def check_date(value, name):
        try:
            return date.fromisoformat(value)
        except (TypeError, ValueError):
            error(f'{name}: invalid date {value}')

    def stale(value, title, days):
        checked = check_date(value, title)
        if checked and (today - checked).days > days:
            review(f'{title}: last checked {checked}')

    def offer(row, name):
        dates = {key: check_date(row[key],name) for key in ('opens','claimBy','examBy') if row.get(key)}
        for a,b in [('opens','claimBy'),('opens','examBy'),('claimBy','examBy')]:
            if dates.get(a) and dates.get(b) and dates[a]>dates[b]:
                error(f'{name}: {a} after {b}')
        for key,day in dates.items():
            if key=='opens' or not day: continue
            if key=='claimBy' and row.get('claimClosesAt'):
                try:
                    if datetime.fromisoformat(row['claimClosesAt']) >= datetime.now(timezone.utc):continue
                except (ValueError,TypeError):
                    error(f'{name}: invalid claimClosesAt')
            if day < today:
                review(f'{name}: {key} passed {day}. Check existing voucher rights before archiving.')
            elif (day-today).days <= 7:
                review(f'{name}: {key} approaching {day}')
        if row.get('terms'): link(row['terms'],name)

    def catalog(file):
        raw=(site/'FreeDevCertifications'/file).read_text()
        return json.loads(raw.split('=',1)[1].strip(' ;\r\n'))

    cert=catalog('catalog.js')
    for section in ('active','archive'):
        if not cert[section]:error('Empty '+section)
        for i,row in enumerate(cert[section]):
            if len(row)<6 or not all(isinstance(x,str) and x.strip() for x in row[:6]):
                error(f'{section} row {i+1}: missing core field')
                continue
            title=row[0]+' | '+row[1]
            unique('credential',title)
            link(row[5],title)
            if section=='active' and len(row)>7:offer(row[7] or {},title)
    stale(datetime.strptime(cert['reviewed'],'%B %d, %Y').date().isoformat(),'Certification catalog',30)
    discounts=catalog('discounts.js')
    for item in discounts['offers']:
        name=item.get('title','Discount')
        required(item,'id provider title url verified eligibility redeem',name)
        unique('discount ID',item.get('id',''))
        unique('discount',item.get('provider','')+' | '+name)
        link(item.get('url',''),name)
        stale(item.get('verified'),name,90)
        offer(item,name)
        pct=item.get('percent')
        if pct is not None and (not isinstance(pct,(int,float)) or not 0<=pct<=100):
            error(name+': invalid discount percentage')

    writers=json.loads((site/'CommunityWriterPrograms/catalog.json').read_text())
    for row in writers['entries']:
        name=row.get('provider','Writer program')
        required(row,'source_id provider source_url kind publication',name)
        unique('writer ID',row.get('source_id',''))
        unique('writer URL',row.get('source_url','').rstrip('/'))
        link(row.get('source_url',''),name)
        info=row.get('review') or {}
        if not info and row.get('publication')=='candidate':
            review(name+': unreviewed lead. Verify the source and payment terms.')
            continue
        required(info,'source_id observation observed_on summary review_state',name)
        if info.get('source_id')!=row.get('source_id'):error(name+': mismatched review')
        stale(info.get('observed_on'),name,180)
        if info.get('review_state')!='maintainer_verified':
            review(f"{name}: {info.get('observation')}, verify recruitment and payment manually")
    if writers.get('mode')=='review_preview' and writers['published_count']!=0:
        error('Review directory claims published records')

    raw=(site/'ProfileCompass/assets/data.js').read_text()
    def array(name):
        return json.JSONDecoder().raw_decode(raw.split('export const '+name+' =',1)[1].lstrip())[0]
    resources=array('resources')
    for row in resources:
        required(row,'title group url desc','Learning resource')
        unique('learning resource',row.get('url',''))
        link(row.get('url',''),row.get('title','Profile Compass'))
    for row in array('modules'):
        unique('module',row.get('id',''))
        required(row,'id title tasks','Profile module')
    education=(site/'ProfileCompass/assets/education-data.js').read_text()
    directory=json.JSONDecoder().raw_decode(education.split('=',1)[1].lstrip())[0]['items']
    for item in directory:
        name=item.get('name','Education listing')
        required(item,'name url category description sourceChecked sourceStatus',name)
        unique('education listing',name)
        stale(item.get('sourceChecked'),name,180)
        if item.get('sourceStatus')!='Source located':
            review(name+': confirm learning resource availability')
    for file in (site/'ProfileCompass/assets').glob('*data.js'):
        for url in re.findall(r'"(https://[^"\s]+)"',file.read_text()):
            link(url,file.name)
    return f"{len(cert['active'])} active records, {len(cert['archive'])} archived, {len(discounts['offers'])} discounts, {len(writers['entries'])} writing leads, {len(resources)} core learning resources, {len(directory)} education listings"
