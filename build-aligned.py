"""Build the static Hago review site and its offline ZIP."""
import argparse
import copy
import html
import importlib.util
import json
from pathlib import Path
import re
import shutil
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT/'source'
DIST = ROOT/'dist'
ASSETS = DIST/'assets'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write(path, data):
    path.write_text(data, encoding='utf-8')

def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))

def get_object(page, key):
    start = page.index('const '+key+'=') + len('const '+key+'=')
    value, size = json.JSONDecoder().raw_decode(page[start:])
    return start, start+size, value

def replace_object(page, key, value):
    start, end, _ = get_object(page, key)
    return page[:start]+dump(value)+page[end:]

def import_template():
    page = (SOURCE/'template.html').read_text(encoding='utf-8')
    for key in ('LINKS','POLICIES','ASSETS','HERO_MEDIA'):
        page = replace_object(page,key,{})
    for old,new in {
        'olapartyservice@gmail.com':'hagogamez@gmail.com',
        'Ola Party':'Hago','OlaParty':'Hago','ola-preview-':'hago-preview-',
        'ola-share-icon.png':'brand-wordmark.png','p1_bg-105ed6b6c9.png':'hero-background.svg',
        'p1_youngs-38ed979a0c.png':'about-placeholder.svg',
        'favicon-32x32-new.png':'favicon.png','company-app-logo.png':'app-icon.png',
        'Make a little more connection':'Play Games, Make Friends',
    }.items():
        page=page.replace(old,new)
    page=re.sub(r'<meta name="description"[^>]+>','<meta name="description" content="Play games and make friends in Hago.">',page)
    write(SOURCE/'template.html',page)

def slot_art(width,height,title):
    label=html.escape(title)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs><linearGradient id="paper" x2="1" y2="1"><stop stop-color="#fff9df"/><stop offset="1" stop-color="#f7edbd"/></linearGradient></defs>
<rect width="100%" height="100%" fill="url(#paper)"/>
<rect x="4%" y="4%" width="92%" height="92%" rx="24" fill="none" stroke="#ac924c" stroke-opacity=".32" stroke-width="2" stroke-dasharray="7 10"/>
<g fill="none" stroke="#9f813a" stroke-width="5" stroke-linecap="round" opacity=".44" transform="translate({width/2} {height*.425})"><path d="M-44 -12h24m-12-12v24m2 18q30 30 60 0"/><circle cx="32" cy="-12" r="7"/></g>
<text x="50%" y="54%" text-anchor="middle" fill="#6d5934" font-family="system-ui, sans-serif" font-size="{max(22,min(width,height)*.043)}" font-weight="600">{label}</text></svg>'''

def make_brand():
    logo=Image.open(SOURCE/'brand/wordmark-dark.png').convert('RGBA')
    logo=logo.crop(logo.getbbox())
    logo.thumbnail((500,170),Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(500,170))
    canvas.alpha_composite(logo,((500-logo.width)//2,(170-logo.height)//2))
    canvas.save(ASSETS/'brand-wordmark.png')
    icon=Image.open(SOURCE/'brand/icon-original.png').convert('RGBA')
    icon=icon.crop(icon.getbbox())
    icon.save(ASSETS/'app-icon.png')
    icon.resize((64,64),Image.Resampling.LANCZOS).save(ASSETS/'favicon.png')

def policy_content():
    policies={}
    for key,kind in {'terms':'user','privacy':'privacy','children':'children-policy'}.items():
        policies[key]={}
        for path in (SOURCE/'policies').glob(f'{kind}-*.json'):
            locale=path.stem.removeprefix(kind+'-')
            body=load(path)['acticle_content']
            body=re.sub(r'<(script|iframe|object)\b[^>]*>.*?</\1\s*>','',body,flags=re.I|re.S)
            body=re.sub(r'\s+on\w+=(?:"[^"]*"|\'[^\']*\'|[^\s>]+)','',body,flags=re.I)
            body=re.sub(r'((?:href|src)\s*=\s*["\'])\s*javascript:[^"\']*',r'\1#',body,flags=re.I)
            policies[key][locale]=body
    return policies

def build():
    paint_spec=importlib.util.spec_from_file_location('brand_paint',ROOT/'brand-paint.py')
    paint=importlib.util.module_from_spec(paint_spec)
    paint_spec.loader.exec_module(paint)
    ASSETS.mkdir(parents=True,exist_ok=True)
    for path in (SOURCE/'shared').iterdir():
        shutil.copyfile(path,ASSETS/path.name)
    make_brand()
    page=(SOURCE/'template.html').read_text(encoding='utf-8')
    _,_,content=get_object(page,'CONTENT')
    refs=copy.deepcopy(content)
    product=load(ROOT/'product-copy.json')
    links=load(ROOT/'product-links.json')
    names={}
    for lang,t in content.items():
        p=product[lang]
        t['home'].update(title=p['title'],description=p['description'])
        for i,scene in enumerate(t['home']['scenes'],1):
            scene['title'],scene['description']=p['scenes'][i-1]
            scene['image']=f'feature-{i}'
            scene.pop('source',None)
            name=f'placeholder-feature-{i}-{lang}.svg'
            write(ASSETS/name,slot_art(720,1280,p['media'][1]))
            names[f'feature-{i}-{lang}']='assets/'+name
        for variant,size in [('desktop',(1600,900)),('mobile',(900,1600))]:
            write(ASSETS/f'placeholder-hero-{variant}-{lang}.svg',slot_art(*size,p['media'][0]))
        heading,intro,p1,p2,eyebrow=p['about']
        t['about'].update(intro=intro,heading=heading,paragraphs=[p1,p2],eyebrow=eyebrow,values=p['values'])
        t['footer']['tagline']=p['title'].replace('<em>','').replace('</em>','')
        t['faqs'][-2][2]=p['faq']
        t['policy']['sourceNote']={
            'zh':'下方为官方英文原文。可访问官方链接查看已发布版本。',
            'id':'Teks resmi dari Hago. Buka tautan untuk versi yang dipublikasikan.',
            'hi':'Hago की आधिकारिक नीति। प्रकाशित संस्करण के लिए आधिकारिक लिंक खोलें।',
            'en':'Official Hago policy text. Follow the link for the published version.',
        }[lang]
    keys=('home','about','help','contact','safety','footer','policyDescriptions','faqs')
    refs={lang:{k:t[k] for k in keys} for lang,t in refs.items()}
    for t in refs.values():
        t['home']={k:t['home'][k] for k in ('title','description','scenes')}
        for scene in t['home']['scenes']:
            for key in ('image','source','icon'):
                scene.pop(key,None)
    page=replace_object(page,'CONTENT',content)
    page=replace_object(page,'LINKS',links)
    page=replace_object(page,'POLICIES',policy_content())
    write(ASSETS/'hero-background.svg',paint.background(1920,1080))
    write(ASSETS/'about-placeholder.svg',slot_art(822,756,'Hago'))
    for name in ('brand-wordmark.png','hero-background.svg','about-placeholder.svg','favicon.png','app-icon.png'):
        names[name]='assets/'+name
    for path in (SOURCE/'shared').glob('download-*'):
        names[path.name]='assets/'+path.name
    page=replace_object(page,'ASSETS',names)
    page=page.replace("img(s.image,s.title+' — Hago'","img(s.image+'-'+lang,s.title+' — Hago'")
    start=page.index('function heroVideoPlaceholder(')
    end=page.index('function homePage(',start)
    hero='''function heroVideoPlaceholder(){return '<div class="hero-media-video"><div class="hero-video-stage"><picture><source media="(max-width:680px)" srcset="assets/placeholder-hero-mobile-'+lang+'.svg"><img class="hero-loop-freeze" src="assets/placeholder-hero-desktop-'+lang+'.svg" alt="'+escape(PRODUCT_MEDIA[lang][0])+'" loading="eager"></picture></div></div>';}
'''
    page=page[:start]+hero+page[end:]
    page=page.replace('toast(downloadCopy().note);return;',"""const destination=LINKS[event.target.closest('[data-channel]').dataset.channel];if(destination)window.open(destination,'_blank','noopener,noreferrer');else toast(PRODUCT_PENDING[lang]);return;""")
    page=page.replace('$'+'{POLICIES[key]}','$'+'{POLICIES[key][lang]||POLICIES[key].en}')
    page=page.replace('class="legal-article" lang="en"','class="legal-article" lang="$'+"{POLICIES[key][lang]?lang:'en'}"+'"')
    page=page.replace('external(LINKS[key],p.official',"external(LINKS[key]+'?lang='+(POLICIES[key][lang]?lang:'en'),p.official")
    page=paint.paint_styles(page)
    page=re.sub(r'^function sceneBackground\(\).*$',lambda _:paint.SCENE,page,flags=re.M)
    page=page.replace('<b>✦</b><b>✧</b>','<b>+</b><b>•</b>').replace('content="#e7fff5"','content="#ffe500"')
    runtime='const ALIGN_REFERENCE='+dump(refs)+';\n'
    runtime+='const PRODUCT_MEDIA='+dump({k:v['media'] for k,v in product.items()})+';\n'
    runtime+='const PRODUCT_PENDING='+dump({k:v['pending'] for k,v in product.items()})+';\n'
    runtime+=(ROOT/'alignment-slots.js').read_text(encoding='utf-8')
    runtime+='''
document.addEventListener('click',event=>{
 const anchor=event.target.closest('a[href=""]');
 if(!anchor)return;
 event.preventDefault();
 toast(({en:'The recharge link is awaiting confirmation.',zh:'充值链接待确认。',hi:'रिचार्ज लिंक की पुष्टि बाकी है।',id:'Tautan isi ulang menunggu konfirmasi.'})[lang]);
});
'''
    marker='\nrender();\n})();'
    assert page.count(marker)==1
    page=page.replace(marker,'\n'+runtime+marker)
    write(DIST/'index.html',page)
    write(DIST/'robots.txt','User-agent: *\nDisallow: /\n')
    (DIST/'.nojekyll').touch()
    (ROOT/'deliverables').mkdir(exist_ok=True)
    with ZipFile(ROOT/'deliverables/hago-offline.zip','w',ZIP_DEFLATED) as bundle:
        for path in sorted(DIST.rglob('*')):
            if path.is_file():
                bundle.write(path,path.relative_to(DIST))
    print('Hago static site and offline package built.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--import-template',action='store_true')
    args=parser.parse_args()
    if args.import_template:
        import_template()
    build()

