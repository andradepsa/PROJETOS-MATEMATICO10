#!/usr/bin/env python3
"""Lote JSON -> valida tudo, gera aprovados, sitemap+manifest. Publicação: 1 push.
Uso: publicar_lote.py --sitemap BASE.xml --out DIR_PUBLISH entrada.json|pasta|pacote.zip [...]
Reprovado/duplicado: lista, não gera, não trava o lote."""
import argparse, hashlib, json, re, subprocess, sys, zipfile
from pathlib import Path
from verificador_tema import verificar_tema, temas_existentes, norm_tokens
BASE=Path(__file__).parent
def coletar(inputs,tmp):
    arquivos=[]
    for i in inputs:
        p=Path(i)
        if p.is_dir(): arquivos+=sorted(p.rglob('*.json'))
        elif p.suffix=='.zip':
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if n.endswith('.json') and '..' not in Path(n).parts:
                        d=tmp/Path(n).name; d.write_bytes(z.read(n)); arquivos.append(d)
        elif p.suffix=='.json': arquivos.append(p)
    return arquivos
def main():
    a=argparse.ArgumentParser(); a.add_argument('--sitemap',required=True); a.add_argument('--out',required=True); a.add_argument('inputs',nargs='+'); x=a.parse_args()
    out=Path(x.out); (out/'projetos/B').mkdir(parents=True,exist_ok=True); tmp=out/'_json'; tmp.mkdir(exist_ok=True)
    sitemap=Path(x.sitemap).read_text(encoding='utf-8')
    locs=set(re.findall(r'<loc>([^<]+)</loc>',sitemap)); temas=temas_existentes(sitemap)
    pausado=(BASE/'PAUSADO').exists()
    vistos_slug,vistos_hash,vistos_titulo=set(),set(),set(); ok=[]; falhas=[]
    for f in coletar(x.inputs,tmp):
        raw=f.read_bytes(); h=hashlib.sha256(raw).hexdigest()
        try: d=json.loads(raw)
        except Exception as e: falhas.append((f.name,f'JSON ilegível: {e}')); continue
        slug=d.get('slug',''); titulo=d.get('titulo','')
        url=f'https://www.matematico10.com.br/projetos/B/{slug}'
        if slug in vistos_slug or url in locs: falhas.append((f.name,f'duplicado slug {slug}')); continue
        if h in vistos_hash: falhas.append((f.name,'duplicado hash')); continue
        if titulo in vistos_titulo: falhas.append((f.name,'duplicado título')); continue
        bloq,motivo,_,_=verificar_tema(slug,titulo,sitemap,temas)
        if bloq: falhas.append((f.name,motivo)); continue
        vistos_slug.add(slug); vistos_hash.add(h); vistos_titulo.add(titulo)
        destino=out/f'projetos/B/{slug}.html'
        r=subprocess.run([sys.executable,str(BASE/'gerar_pagina.py'),str(f),str(destino)],capture_output=True,text=True)
        if pausado and r.returncode==0: ok.append((slug,d.get('materia',''),titulo,url)); destino.unlink(missing_ok=True); temas.append((slug,set(norm_tokens(slug+' '+titulo)),slug))
        elif r.returncode==0 and destino.exists(): ok.append((slug,d.get('materia',''),titulo,url)); temas.append((slug,set(norm_tokens(slug+' '+titulo)),slug))
        else: falhas.append((f.name,(r.stdout+r.stderr).strip()[:600]))
    novos='' if pausado else ''.join(f'<url><loc>{u}</loc></url>\n' for _,_,_,u in ok)
    (out/'sitemap.xml').write_text(sitemap.replace('</urlset>',novos+'</urlset>'),encoding='utf-8')
    paths=[] if pausado else [f'projetos/B/{s}.html' for s,_,_,_ in ok]+(['sitemap.xml'] if ok else [])
    Path(str(out)+'.paths').write_bytes(b'\0'.join(p.encode() for p in paths)+(b'\0' if paths else b''))
    rel={'aprovados':[{'slug':s,'materia':m,'titulo':t,'url':u} for s,m,t,u in ok],
         'reprovados_ou_duplicados':[{'arquivo':n,'motivo':m} for n,m in falhas],
         'sitemap_antes':len(locs),'sitemap_depois':len(locs)+len(ok)}
    Path(str(out)+'.relatorio.json').write_text(json.dumps(rel,ensure_ascii=False,indent=1),encoding='utf-8')
    print(('PAUSADO (só teste, nada publica) ' if pausado else '')+f"LOTE: {len(ok)} aprovados, {len(falhas)} reprovados/duplicados, sitemap {len(locs)}->{len(locs)+len(ok)}")
    for s,m,_,u in ok: print('OK',m,u)
    for n,m in falhas: print('FALHA',n,m)
if __name__=='__main__': main()
