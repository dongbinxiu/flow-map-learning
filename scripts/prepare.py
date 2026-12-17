"""Generate static Quarto fragments and bibliographic downloads from reviewed inputs."""
import datetime as dt
from html import escape as h
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import bibtexparser
from bibtexparser.bwriter import BibTexWriter
from bibtexparser.bibdatabase import BibDatabase
from trajectory import write_trajectory

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'content'
INCLUDE=ROOT/'_includes'
OUT=ROOT/'downloads'
FIELDS={'ENTRYTYPE','ID','author','title','journal','year','pages','number','volume','howpublished','url','doi','archiveprefix','eprint','publisher','booktitle'}
TOPICS=['Foundations','Memory and closure','Deterministic FML','PDEs','Stochastic FML','Software','Applications']

def check(cond,message):
    if not cond: raise ValueError(message)
def url(value):
    u=urlsplit(value)
    check(u.scheme=='https' and u.hostname and not u.username and not u.password and not any(c.isspace() for c in value),'Expected a public HTTPS link')
    return h(value,quote=True)
def fragment(name,html):
    (INCLUDE/(name+'.qmd')).write_text('\x60\x60\x60{=html}\n'+html+'\n\x60\x60\x60\n',encoding='utf8')
def bibtext(papers):
    db=BibDatabase()
    db.entries=[{k:v for k,v in p.items() if k in FIELDS} for p in papers]
    writer=BibTexWriter()
    writer.indent='  '
    writer.order_entries_by=None
    return writer.write(db)
def authors(p):
    parts=p['author'].split(' and ')
    return h(', '.join(parts[:-1])+(' and ' if len(parts)>1 else '')+parts[-1])
def title(p):
    return h(p['title'].replace('{','').replace('}',''))
def citation(p):
    if 'doi' not in p:return 'Preprint · '+p['year']
    vol=p.get('volume','')+('('+p['number']+')' if p.get('number') else '')
    pages=p.get('pages','').replace('--','–')
    info=', '.join(t for t in (vol,pages) if t)
    return h(p['journal']+' '+info+' ('+p['year']+')'+(' · Online '+p['onlineyear'] if 'onlineyear' in p else ''))
def yearsort(p):return int(p.get('onlineyear',p['year']))
def paper_links(p):
    links=[]
    if 'doi' in p:links.append(('Journal','https://doi.org/'+p['doi']))
    if 'eprint' in p:links.append(('arXiv '+p['eprint'],'https://arxiv.org/abs/'+p['eprint']))
    if 'preprint' in p:links.append(('SSRN preprint',p['preprint']))
    if 'code' in p:links.append(('Code',p['code']))
    html=''.join(f'<a href="{url(u)}">{h(label)}</a>' for label,u in links)
    if p.get('resources'):html+='<a href="benchmarks.html">Benchmarks</a>'
    html+=f'<a href="downloads/cite/{p["ID"]}.bib" download>BibTeX</a>'
    return html
def paper(p):
    key=p['ID']
    status='journal' if p.get('doi') else 'preprint'
    topics=[p['section']]
    if 'PDEs' in p['keywords']:topics.append('PDEs')
    if 'Memory' in p['keywords']:topics.append('Memory and closure')
    tags=h('|'.join(dict.fromkeys(topics)))
    kw=h(p['keywords']+' '+p.get('doi',''))
    return f'''<article id="{key}" data-topic="{tags}" data-tags="{kw}" data-status="{status}" data-year="{yearsort(p)}" class="paper">
<div class="pubtag">{h(p['section'])}</div>
<h2><a href="#{key}">{title(p)}</a></h2>
<p class="authors">{authors(p)}</p><p class="venue">{citation(p)}</p>
<p class="synopsis">{h(p['annote'])}</p><div class="links">{paper_links(p)}</div></article>'''
def related():
    approved=json.loads((DATA/'related.json').read_text(encoding='utf8'))
    check(isinstance(approved,list),'Approved entries must form an array.')
    links=[]
    for p in approved:
        check(set(p)=={'title','url','description','approved_on','approved_by'},'Use only the approved public fields.')
        check(p['approved_by']=='Dongbin Xiu' and dt.date.fromisoformat(p['approved_on'])<=dt.date.today(),'Personal approval is required.')
        check(0<len(p['description'].strip())<=480 and 0<len(p['title'].strip())<=300,'Keep the listing concise.')
        links.append(f'<article class="picked"><h3><a href="{url(p["url"])}">{h(p["title"])}</a></h3><p>{h(p["description"])}</p></article>')
    return ''.join(links) or '<p class="empty">The first selections will appear here after editorial review.</p>'
def intake(conf):
    form=conf['submission_form'].strip()
    email=conf['submission_email'].strip()
    check(not(form and email),'Choose one submission method.')
    if form:
        check(re.fullmatch(r'https://(?:forms\.gle/[A-Za-z0-9_-]+|docs\.google\.com/forms/d/(?:e/)?[a-zA-Z0-9_-]+/viewform(?:\?usp=[a-zA-Z0-9_-]+)?)',form),'Use the public responder link only.')
        return '<p><a class="button" href="'+url(form)+'">Open submission form</a></p><p class="note">Responses go to the editor in Google Forms. Only a selected link and its description will appear here.</p>'
    if email:
        check(re.fullmatch(r'[a-zA-Z0-9.+_-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}',email),'Invalid address')
        return f'''<form id="suggestion" data-destination="{h(email)}" hidden>
<label>Paper title<input required name="paper" maxlength="210"></label>
<label>Authors<input required name="authors" maxlength="220"></label>
<label>Public link<input required name="url" type="url" pattern="https://.+" placeholder="https://" maxlength="360"></label>
<label>How does it relate to FML?<textarea required name="description" rows="4" maxlength="460"></textarea></label>
<button class="button">Prepare email</button><button type="button" class="quiet" id="copy-note">Copy text</button>
<p class="note" role="status" id="form-status">You can review the draft before sending it from your own email account.</p></form>
<p>Send suggestions to <a href="mailto:{h(email)}?subject=FML%20paper%20suggestion">{h(email)}</a>.</p>'''
    return '<p class="note">Submissions are currently closed.</p>'
def main():
    INCLUDE.mkdir(exist_ok=True)
    (OUT/'cite').mkdir(exist_ok=True,parents=True)
    for old in (OUT/'cite').glob('*.bib'):old.unlink()
    settings=json.loads((DATA/'settings.json').read_text(encoding='utf8'))
    updated=dt.date.fromisoformat(settings['updated']).strftime('%B %d, %Y')
    source=(DATA/'papers.bib').read_text(encoding='utf8')
    ps=bibtexparser.loads(source).entries
    check(len(ps)==len(re.findall(r'^@',source,re.M)) and len(ps)>0,'Missing or invalid BibTeX record.')
    seen=set()
    for p in ps:
        key=p['ID']
        check(re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]+',key),'Use a stable alphanumeric key.')
        check('Dongbin Xiu' in p['author'].split(' and '),'This collection is for Xiu-coauthored works only.')
        check(p['section'] in TOPICS and p['annote'] and p['keywords'],'Missing section or annotation for '+key)
        check(re.fullmatch(r'\d{4}',p['year']),'Missing year')
        check('doi' in p or 'eprint' in p,'At least one permanent identifier is required')
        if 'doi' in p:check(p['doi'].startswith('10.') and p['url']=='https://doi.org/'+p['doi'],'Unexpected DOI for '+key)
        if 'eprint' in p:
            check(re.fullmatch(r'\d{4}\.\d{4,5}',p['eprint']),'Check arXiv identifier.')
            check(p['arxivurl']=='https://arxiv.org/abs/'+p['eprint'],'Check arXiv link.')
        for k in ('ID','doi','eprint'):
            if k in p:
                v=(k,p[k].lower())
                check(v not in seen,'Duplicate identifier '+str(v))
                seen.add(v)
        (OUT/'cite'/(key+'.bib')).write_text(bibtext([p]),encoding='utf8')
    ps.sort(key=yearsort,reverse=True)
    (OUT/'fml.bib').write_text(bibtext(ps),encoding='utf8')
    choices=''.join('<option>'+h(t)+'</option>' for t in TOPICS)
    options=''.join(f'<option>{t}</option>' for t in sorted({yearsort(p) for p in ps},reverse=True))
    controls=f'''<div class="filters" hidden id="filters">
<label class="lookup">Search papers<input id="find" type="search" placeholder="Title, author, keyword or DOI" autocomplete="off"></label>
<label>Topic<select id="topics"><option value="">All topics</option>{choices}</select></label>
<label>Year<select id="years"><option value="">All years</option>{options}</select></label>
<label>Publication<select id="status"><option value="">All records</option><option value="journal">Journal</option><option value="preprint">Preprint only</option></select></label></div>
<div class="tally"><span id="count" aria-live="polite">{len(ps)} papers</span><button class="quiet" id="clear" hidden>Clear filters</button><span class="stamp">Updated {updated}</span></div>'''
    fragment('papers',controls+'<div id="papers">'+''.join(map(paper,ps))+'</div>')
    fragment('recent',''.join(f'''<article class="highlight"><div class="pubtag">{h(p["section"])} · {yearsort(p)}</div><h3><a href="publications.html#{p['ID']}">{title(p)}</a></h3><p>{authors(p)}</p></article>''' for p in ps[:3]))
    fragment('related',related())
    fragment('intake',intake(settings))
    write_trajectory(ROOT/'assets'/'trajectory.svg')
    print('Built',len(ps),'coauthored paper records.')
if __name__=='__main__':main()
