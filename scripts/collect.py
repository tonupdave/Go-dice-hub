#!/usr/bin/env python3
"""Fetch public reward listings and write static JSON for GitHub Pages.
No third-party packages. Unverified links only, never fake 'active' status.
"""
import datetime as dt
import html
from html.parser import HTMLParser
import json
import pathlib
import re
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'site' / 'data' / 'rewards.json'
SOURCES = {
    'SuperCheats': 'https://www.supercheats.com/monopoly-go-walkthrough-guide/free-monopoly-go-dice-links',
    'Pocket Gamer': 'https://www.pocketgamer.com/monopoly-go/free-dice/',
    'PCGamesN': 'https://www.pcgamesn.com/monopoly-go/dice-links-free',
    'Pocket Tactics': 'https://www.pockettactics.com/free-monopoly-go-dice',
    'GameRant': 'https://gamerant.com/monopoly-go-free-dice-roll-links/',
}
URL_RE = re.compile(r'https?://(?:www\.)?mply\.io/[^\s"\'<>\)]+', re.I)
DICE_RE = re.compile(r'\b(\d{1,4})\s*(?:free\s*)?(?:dice|rolls)\b', re.I)

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.hrefs.extend(v for k,v in attrs if k == 'href' and v)

def canonical(value):
    try:
        value = html.unescape(value).strip().rstrip('.,;')
        u = urllib.parse.urlsplit(value)
        if u.scheme != 'https' or u.hostname != 'mply.io' or not u.path or u.path == '/':
            return None
        # Preserve the query string because it may identify the reward.
        return urllib.parse.urlunsplit(('https','mply.io',u.path,u.query,''))
    except ValueError:
        return None

def extract(text):
    parser = Links(); parser.feed(text)
    decoded = html.unescape(text).replace('\\/','/')
    found = {}
    for raw in parser.hrefs + URL_RE.findall(decoded):
        url = canonical(raw)
        if not url: continue
        index = decoded.find(raw)
        context = re.sub(r'<[^>]*>', ' ', decoded[max(0,index-180):index+180]) if index >= 0 else ''
        amount = DICE_RE.search(context)
        found[url] = {'url':url,'dice_amount':int(amount.group(1)) if amount else None,
                      'reward_type':'unknown'}
    return list(found.values())

def load_previous():
    try:
        data = json.loads(OUTPUT.read_text(encoding='utf-8'))
        return {x['url']:x for x in data.get('rewards',[]) if canonical(x.get('url',''))}
    except (OSError, ValueError, KeyError, TypeError):
        return {}

def collect():
    previous = load_previous(); now = dt.datetime.now(dt.timezone.utc).isoformat()
    found = {}; results = []
    for name, source in SOURCES.items():
        try:
            request = urllib.request.Request(source, headers={'User-Agent':'Mozilla/5.0 (compatible; GO-Dice-Hub/1.0)', 'Accept':'text/html'})
            with urllib.request.urlopen(request,timeout=15) as response:
                content = response.read(2_000_001)
            if len(content) > 2_000_000: raise ValueError('HTML too large')
            items = extract(content.decode('utf-8','replace'))
            for item in items:
                url = item['url']
                if url not in found:
                    old = previous.get(url,{})
                    found[url] = {**item,'sources':[], 'first_seen':old.get('first_seen',now),
                                  'last_seen':now,'status':'unverified'}
                if name not in found[url]['sources']: found[url]['sources'].append(name)
                if found[url]['dice_amount'] is None and item['dice_amount'] is not None:
                    found[url]['dice_amount'] = item['dice_amount']
            results.append({'source':name,'status':'ok','links':len(items)})
        except Exception as error:
            results.append({'source':name,'status':'error','error':str(error)[:180]})
    # Preserve previous links for 7 days, but distinguish them from links seen in this run.
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)
    for url, old in previous.items():
        if url in found: continue
        try: seen = dt.datetime.fromisoformat(old['last_seen'].replace('Z','+00:00'))
        except (ValueError,KeyError,TypeError): continue
        if seen >= cutoff:
            found[url] = {**old,'status':'not_seen_this_run'}
    payload = {'generated_at':now,'sources':results,
               'rewards':sorted(found.values(),key=lambda x:x.get('first_seen',''),reverse=True)}
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    OUTPUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f"Collected {len(found)} unique links; source successes: {sum(x['status']=='ok' for x in results)}/{len(results)}")

if __name__ == '__main__': collect()
