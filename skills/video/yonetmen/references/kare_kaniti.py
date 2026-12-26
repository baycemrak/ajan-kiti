"""python3 kare_kaniti.py film.mp4 kapsam.json inceleme.json
Çıkış: 0 kayıt eşleşti · 1 kayıt tutmuyor (film değişti, eksik ya da açık bulgu) · 2 kullanım ya da okuma hatası"""
from pathlib import Path
import sys,json,hashlib

def digest(p):
    with p.open('rb') as stream:
        h=hashlib.sha256()
        for block in iter(lambda:stream.read(1024*1024),b''):
            h.update(block)
        return h.hexdigest()

def check(movie,scope,review):
    tasks=json.loads(scope.read_text(encoding='utf-8-sig'))
    report=json.loads(review.read_text(encoding='utf-8-sig'))
    if not tasks or not all(isinstance(t,str) and t.strip() for t in tasks) or len(set(tasks))!=len(tasks):
        raise ValueError('Kapsam boş veya yinelenmiş')
    if report['film']!=digest(movie):
        raise ValueError('Film değişti. Kareleri yeniden çıkar.')
    rows=report['satirlar']
    if sorted(t['id'] for t in rows)!=sorted(tasks):
        raise ValueError('Eksik, fazla veya yinelenen inceleme')
    for t in rows:
        p=review.parent/t['pano']
        if not (p.is_file() and p.stat().st_size and t['sha256']==digest(p)):
            raise ValueError('Kanıt eksik veya değişmiş '+t['id'])
        if t['karar']!='GEÇTİ' or not t['gozlem'].strip():
            raise ValueError('Açık bulgu '+t['id'])
    return len(rows)

if __name__=='__main__':
    if len(sys.argv)!=4:
        print(__doc__,file=sys.stderr); sys.exit(2)
    try:
        n=check(*map(Path,sys.argv[1:]))
    except (OSError,UnicodeError,json.JSONDecodeError,KeyError,TypeError,AttributeError) as e:  # yok ya da bozuk dosya, eksik alan
        print(f'HATA: girdi okunamadı ({type(e).__name__}: {e})',file=sys.stderr); sys.exit(2)
    except ValueError as e:
        print(f'BULGU: {e}',file=sys.stderr); sys.exit(1)
    print(n, 'kaydın kanıtı eşleşti. Görsel kaliteyi insan veya yönetmen değerlendirir.')
