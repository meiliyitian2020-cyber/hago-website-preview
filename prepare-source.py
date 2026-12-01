"""Import the pinned layout and verify first-party sources, without editing them."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
COMMIT = 'f8026d91802eb907a54d9f84c349aa306ef098cd'
parser = argparse.ArgumentParser()
parser.add_argument('baseline', type=Path)
args = parser.parse_args()

def git(*values):
    return subprocess.check_output(['git', '-C', str(args.baseline), *values])

baseline = git('show', COMMIT+':dist/index.html')
(ROOT/'source/template.html').write_bytes(baseline)
assets = git('ls-tree','--name-only',COMMIT+':dist/assets').decode().splitlines()
for name in assets:
    if name.startswith(('download-', 'noto-sans-')):
        (ROOT/'source/shared'/name).write_bytes(git('show',COMMIT+':dist/assets/'+name))
print('Pinned source SHA256', hashlib.sha256(baseline).hexdigest())

def fetch(item):
    kind, lang = item
    url = 'https://feapi.ihago.net/post-platform/getPostDetail?lang='+lang
    headers = {'User-Agent':'Mozilla/5.0','x-app-name':'hago',
               'x-app-os':'web' if kind=='children-policy' else 'android','x-app-post-type':kind}
    try:
        with urlopen(Request(url,headers=headers),timeout=18) as response:
            record = json.load(response)
        data = record['data']
        if record.get('code') != 0 or not data.get('acticle_content') or data.get('lang') != lang:
            return kind,lang,None
        (ROOT/'source/policies'/f'{kind}-{lang}.json').write_text(
            json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
        return kind,lang,data.get('version')
    except Exception as error:
        return kind,lang,str(error)

with ThreadPoolExecutor(max_workers=12) as pool:
    print(list(pool.map(fetch, [(k,l) for k in ('user','privacy','children-policy') for l in ('en','id','hi','zh')])))

