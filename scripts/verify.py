"""Validate local links, downloads, approvals, and the public output boundary."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
from bs4 import BeautifulSoup
import bibtexparser,json
from prepare import ROOT,DATA,check,related,intake

def verify():
    out=ROOT/'_site'
    docs={f.name:BeautifulSoup(f.read_text(encoding='utf8'),'html.parser') for f in out.glob('*.html')}
    check(set(docs)=={'index.html','tutorial.html','publications.html','benchmarks.html','related.html'},'Check site pages')
    links=0
    for name,doc in docs.items():
        check(len(doc.select('h1'))==1 and doc.title and doc.select_one('nav [aria-current="page"]'),name+' is missing a title or current page')
        ids=[t['id'] for t in doc.select('[id]')]
        check(len(ids)==len(set(ids)),name+' has repeated IDs')
        for t in doc.select('[href],[src]'):
            path=t.get('href', t.get('src'))
            u=urlsplit(path)
            if u.scheme:
                check(u.scheme in ('https','mailto'),'Use HTTPS for external links')
                continue
            check(not u.netloc and not path.startswith('/'),'Use project-relative links')
            links+=1
            target=(out/(unquote(u.path) or name)).resolve()
            check(target.is_relative_to(out) and target.is_file(),f'{name} missing target {path}')
            if target.name in docs and u.fragment:
                check(docs[target.name].find(id=unquote(u.fragment)) is not None,f'{name} unresolved {path}')
    public=bibtexparser.loads((out/'downloads/fml.bib').read_text(encoding='utf8')).entries
    expected=bibtexparser.loads((DATA/'papers.bib').read_text(encoding='utf8')).entries
    cards=docs['publications.html'].select('article.paper')
    check(len(cards)==len(public)==len(expected),'Bibliography count mismatch')
    check({i['ID'] for i in public}=={a['id'] for a in cards},'Paper identifiers are inconsistent')
    for record in public:
        key=record['ID']
        standalone=bibtexparser.loads((out/'downloads/cite'/(key+'.bib')).read_text(encoding='utf8')).entries
        check(standalone==[record],'Individual citation mismatch for '+key)
        check('Dongbin Xiu' in record['author'].split(' and '),'A non-group paper is in the main bibliography')
        check(record['url'] in [a.get('href') for a in docs['publications.html'].find(id=key).select('a')],key+' primary link')
    check(len(docs['benchmarks.html'].select('a[href^="https://drive.google.com/file/"]'))==6,'Missing a benchmark archive')
    check(len(docs['tutorial.html'].select('math'))>8,'Tutorial equations not rendered')
    entries=json.loads((DATA/'related.json').read_text(encoding='utf8'))
    published=docs['related.html'].select('article.picked')
    check(len(entries)==len(published),'Related work count mismatch')
    for item,article in zip(entries,published):
        check(article.a['href']==item['url'] and article.a.get_text()==item['title'] and article.p.get_text()==item['description'],'Unapproved changes to external listing')
        check(len(article.select('a'))==1,'External work is a single link and short note')
    for path in out.rglob('*'):
        if path.is_file():
            check(not path.is_symlink() and not path.name.startswith('.'),'Hidden files and symlinks are not public')
            rel=path.relative_to(out).as_posix()
            allowed=(rel in docs or rel in {'search.json','downloads/fml.bib','downloads/FML_Delay_Tutorial.ipynb',
              'assets/fit.png','assets/mark.svg','assets/trajectory.svg','assets/lorenz.js','assets/site.js','assets/style.css'}
              or (rel.startswith('assets/fonts/') and path.suffix in {'.txt','.ttf'})
              or (rel.startswith('downloads/cite/') and path.name in {p['ID']+'.bib' for p in public}))
            check(allowed,'Unexpected public file '+rel)
    print(f'Checked {len(docs)} pages, {links} internal targets, {len(public)} citations, {len(published)} related listings.')

if __name__=='__main__':verify()
