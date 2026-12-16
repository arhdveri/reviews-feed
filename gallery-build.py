import json, time, urllib.request
from pathlib import Path
from urllib.parse import urlsplit

def get(page):
    url = f"https://arhdveri.ru/collection/galereya.json?page_size=100&page={page}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=40) as r:
                return json.load(r)
        except (OSError,ValueError):
            if attempt==2: raise
            time.sleep(4)

def build():
    rows={}
    page=1
    while True:
        data=get(page)
        if page==1: total=int(data['count'])
        if int(data['count'])!=total or not data['products']: raise ValueError('Incomplete catalog')
        for item in data['products']:
            if item['id'] in rows: raise ValueError('Duplicate product on paginated response')
            rows[item['id']]=item
        if len(rows)>=total: break
        page+=1
        if page>100: raise ValueError('Unexpected catalog size')
    photos={}
    for item in rows.values():
        image=item.get('first_image')
        if not image: continue
        if image.get('image_processing'): raise ValueError('Image processing in progress')
        key=int(image['id'])
        full=image['original_url']
        preview=image['large_url']
        for url in [full,preview]:
            parsed=urlsplit(url)
            if parsed.scheme!='https' or parsed.netloc!='cdn.insales-shop.ru' or f'/{key}/' not in parsed.path: raise ValueError('Unexpected CDN URL')
        photos[key]=[str(key),preview,full,item['title']]
    if len(photos)<100: raise ValueError('Not enough photos')
    result=[photos[k] for k in sorted(photos,reverse=True)[:100]]
    print(total,len(photos),[x[3] for x in result[:4]])
    return result

if __name__=='__main__':
    target=Path('gallery-latest.json')
    data=build()
    target.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
