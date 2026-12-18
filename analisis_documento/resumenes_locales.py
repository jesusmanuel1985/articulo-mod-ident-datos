"""Arma resumenes_locales.json {clave_bib: resumen} sin internet:
1) exportaciones de Scopus, IEEE y WoS de busqueda_P1 (por DOI o título),
2) PDFs locales (texto entre 'Abstract' y 'Keywords'/'Introduction'), emparejados por título.
"""
import csv, glob, json, os, re, subprocess, sys, unicodedata
csv.field_size_limit(10**9)
R=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(R,'..')
def norm(t): 
    t=unicodedata.normalize('NFKD',t or '').encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+',' ',t).strip()
# bib
bib=open(os.path.join(B,'manuscrito/references.bib'),encoding='utf-8').read()
ents={}
for m in re.finditer(r'@\w+\{([^,]+),(.*?)\n\}',bib,re.S):
    k,body=m.group(1).strip(),m.group(2)
    g=lambda f:(re.search(f+r'\s*=\s*[{"](.+?)[}"],?\s*\n',body,re.S|re.I) or [None,''])[1]
    ents[k]={'doi':g('doi').lower().strip(),'title':norm(re.sub(r'[{}]','',g('title')))}
pool={}  # (doi or title) -> abstract
def add(doi,title,ab):
    ab=(ab or '').strip()
    if len(ab)<80: return
    if doi: pool[('d',doi.lower().strip())]=ab
    if title: pool[('t',norm(title))]=ab
for f in glob.glob(os.path.join(B,'busqueda_P1','*.csv')):
    with open(f,encoding='utf-8-sig',errors='replace') as h:
        for r in csv.DictReader(h):
            add(r.get('DOI'),r.get('Title') or r.get('Document Title'),r.get('Abstract'))
for f in glob.glob(os.path.join(B,'busqueda_P1','*WoS*.txt')):
    rec={}; last=None
    for ln in open(f,encoding='utf-8-sig',errors='replace'):
        tag=ln[:2]
        if tag=='ER': add(rec.get('DI'),rec.get('TI'),rec.get('AB')); rec={}; last=None; continue
        if tag.strip() and ln[2:3]==' ': last=tag; rec[tag]=ln[3:].strip()
        elif last and ln.startswith('   '): rec[last]+=' '+ln.strip()
out={}; src={}
for k,e in ents.items():
    ab=pool.get(('d',e['doi'])) if e['doi'] else None
    ab=ab or pool.get(('t',e['title']))
    if ab: out[k]=ab; src[k]='exportación'
# PDFs
pdfs=glob.glob(os.path.join(B,'Articulos iniciales para leer','*.pdf'))+glob.glob(os.path.join(B,'Articulos nuevos','*.pdf'))
def pdf_abstract(p):
    try: t=subprocess.run(['pdftotext','-l','2',p,'-'],capture_output=True,text=True,timeout=60).stdout
    except Exception: return ''
    m=re.search(r'(?is)\babstract\b[\s:.\-—]*(.{200,2500}?)(?:\n\s*(?:keywords|key words|index terms|1\.?\s*introduction|introduction)\b)',t)
    return re.sub(r'\s+',' ',m.group(1)).strip() if m else ''
for k,e in ents.items():
    if k in out or not e['title']: continue
    tw=set(e['title'].split())
    best=None;bs=0
    for p in pdfs:
        nw=set(norm(os.path.basename(p)).split())
        sc=len(tw&nw)/max(1,len(tw))
        if sc>bs: bs,best=sc,p
    if best and bs>=0.7:
        ab=pdf_abstract(best)
        if len(ab)>=150: out[k]=ab; src[k]='PDF local'
json.dump(out,open(os.path.join(R,'resumenes_locales.json'),'w'),ensure_ascii=False,indent=1)
print(len(out),'de',len(ents),'referencias con resumen local')
for k in sorted(out): print(' ',k,'←',src[k])
print('Sin resumen local:',', '.join(sorted(set(ents)-set(out))))
