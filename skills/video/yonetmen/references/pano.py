"""Film panosu: ekibin ortak defteri, video klasöründe `pano/`. Yöntem: yapim-hatti.md
  pano.py ac <klasör>                                    eksik dosyaları açar, var olanı ezmez
  pano.py oku <klasör> [rol]                             açık mesajlar, takılan planlar, onaysız varlıklar
  pano.py mesaj <klasör> <kimden> <kime> <konu> <metin>  kime: rol ya da "hepsi"
  pano.py bitti <klasör> <no>                            mesajı kapatır"""
import fcntl, sys
from datetime import datetime
from pathlib import Path

ROLLER = ('yapim-amiri yonetmen senarist goruntu-yonetmeni sanat-yonetmeni oyunculuk-yonetmeni ses-yonetmeni '
          'istem-yazari kurgucu yapimci izleyici olgu-denetcisi canlandirici kullanici').split()

def tablo(baslik, sahip, *sutun):
    return f'# {baslik}\n> Yazan: {sahip}. Başkası değişiklik isterse mesaj bırakır.\n\n| ' + ' | '.join(sutun) + ' |\n' + '|---'*len(sutun) + '|\n'

SABLON = {
    'hat-plani.md': '''# Hat planı
> Yazan: yapim-amiri. Kullanıcı onayı: <tarih/yok>

- İş ve uzunluk / oran / teslim tarihi:
- Hat türü (A–E) ve sürükleyen (resim / söz / müzik):
- Aşamalar: <aşama | rol | girdi | çıktı | bitti ölçütü>
- Araçlar: <aşama = araç>
- Bütçe: kredi, deneme sınırı, kullanıcının vakti
- Deneme planları: kolay <no> · zor <no>
- Riskler (en çok 3) ve yedek yol:
- Sıradaki adım:
''',
    'tablo.md': tablo('Plan tablosu', 'her rol kendi sütununu', 'Plan', 'Plan satırı', 'Varlıklar hazır', 'Yol (motor/model/prova)', 'Prova', 'Deneme', 'En iyi çekim', 'Kurguda', 'Engel'),
    'varliklar.md': tablo('Varlıklar', 'sanat-yonetmeni', 'Ad ve hâl', 'Görünüş', 'Planlar', 'Önem', 'Kaynak dosya', 'Durum', 'Kimlik çapası · bilinen kusur'),
    'istemler.md': '# İstemler\n> Yazan: istem-yazari. Kayıt: varlık ya da plan · model · referanslar ve görevleri · tam istem · deneme no · ne bozuldu, ne değişti\n',
    'cekimler.md': tablo('Çekimler', 'kurgucu', 'Plan', 'Çekim', 'Karar (tut/kısmen/at)', 'İşe yarayan saniyeler', 'Sorun', 'İstenen tek düzeltme'),
    'mesajlar.md': '# Mesajlar\n> Elle yazma: `pano.py mesaj` / `pano.py bitti`. Aynı anda yazan oturumlar birbirini ezmesin.\n\n',
}

def satirlar(f):
    """tablonun veri satırları (başlık ve ayraç hariç)"""
    s = [[h.strip() for h in l.strip().strip('|').split('|')] for l in f.read_text().splitlines() if l.startswith('|')] if f.exists() else []
    return s[2:]

def ac(k):
    p = k/'pano'; p.mkdir(parents=True, exist_ok=True)
    for ad, metin in SABLON.items():
        try:
            with (p/ad).open('x') as f: f.write(metin); print('açıldı', p/ad)
        except FileExistsError: pass

def kilitli(p, degistir):
    with (p/'mesajlar.md').open('r+') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yeni, sonuc = degistir(f.read())
        f.seek(0); f.write(yeni); f.truncate()
    return sonuc

def mesaj(p, kimden, kime, konu, metin):
    for r in (kimden, kime):
        if r not in ROLLER and r != 'hepsi': sys.exit(f'Bilinmeyen rol: {r}. Roller: {" ".join(ROLLER)} hepsi')
    metin, konu = ' '.join(metin.split()), ' '.join(konu.split())
    def ekle(s):
        no = sum(l.startswith('- [') for l in s.splitlines()) + 1
        return s + f'- [ ] #{no} · {datetime.now():%Y-%m-%d %H:%M} · {kimden} → {kime} · {konu} · {metin}\n', no
    print('mesaj', kilitli(p, ekle))

def bitti(p, no):
    def kapat(s):
        a = f'- [ ] #{no} '
        return (s.replace(a, f'- [x] #{no} ', 1), a in s)
    if not kilitli(p, kapat): sys.exit(f'Açık mesaj yok: #{no}')

def oku(p, rol=None):
    if rol and rol not in ROLLER: sys.exit(f'Bilinmeyen rol: {rol}')
    acik = [l for l in (p/'mesajlar.md').read_text().splitlines() if l.startswith('- [ ]')
            and (not rol or f'→ {rol} ·' in l or '→ hepsi ·' in l)]
    takilan = [s for s in satirlar(p/'tablo.md') if s[-1] not in ('', '-')]
    onaysiz = [s for s in satirlar(p/'varliklar.md') if len(s) > 5 and s[5] != 'onaylı']
    for baslik, liste in (('Açık mesaj', acik), ('Takılan plan', [f'{s[0]}: {s[-1]}' for s in takilan]),
                          ('Onaysız varlık', [f'{s[0]}: {s[5]}' for s in onaysiz])):
        print(f'{baslik} ({len(liste)})'); [print('  ', x) for x in liste]

def main(a):
    if len(a) < 2 or a[0] not in ('ac', 'oku', 'mesaj', 'bitti'): sys.exit(__doc__)
    k = Path(a[1])
    if not k.is_dir(): sys.exit(f'Klasör yok: {k}')
    if a[0] == 'ac': return ac(k)
    if not (k/'pano/mesajlar.md').exists(): sys.exit(f'Pano yok. Önce: pano.py ac {k}')
    try: {'oku': oku, 'mesaj': mesaj, 'bitti': bitti}[a[0]](k/'pano', *a[2:])
    except TypeError: sys.exit(__doc__)

if __name__ == '__main__': main(sys.argv[1:])
