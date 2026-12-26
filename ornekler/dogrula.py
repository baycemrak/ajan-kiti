#!/usr/bin/env python3
"""Örneklerin kayıtlı çıktısı hâlâ doğru mu: her komut*.txt'yi çalıştırır, cikti*.txt ile karşılaştırır.

  python3 ornekler/dogrula.py              # fark varsa çıkış 1
  python3 ornekler/dogrula.py --guncelle   # kayıtlı çıktıları yeniden yazar (sonra git diff'e bak)

`ornekler/<ad>/komut.txt` ↔ `cikti.txt`, `komut-<ek>.txt` ↔ `cikti-<ek>.txt`. Komut dosyasında `#` ile başlayan
satır yorumdur; kalan tek satır depo kökünden, kabuk olmadan çalıştırılır (`python3` yerine bu yorumlayıcı).
Kayıt: komutun stdout ve stderr'i, ardından `çıkış: <kod>` satırı. Yalnız standart kütüphane.
"""
import difflib
import os
import shlex
import subprocess
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent


def komut_oku(dosya):
    satirlar = [s.strip() for s in dosya.read_text(encoding='utf-8').splitlines()]
    satirlar = [s for s in satirlar if s and not s.startswith('#')]
    if len(satirlar) != 1:
        raise ValueError(f'{dosya.relative_to(KOK)}: tek komut satırı olmalı, {len(satirlar)} var')
    return satirlar[0]


def calistir(komut):
    parca = shlex.split(komut)
    if parca[0] == 'python3':
        parca[0] = sys.executable
    ortam = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')
    s = subprocess.run(parca, cwd=KOK, env=ortam, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    metin = s.stdout.decode('utf-8').replace('\r\n', '\n')
    if metin and not metin.endswith('\n'):
        metin += '\n'
    return f'{metin}çıkış: {s.returncode}\n'


def main():
    guncelle = sys.argv[1:] == ['--guncelle']
    if sys.argv[1:] and not guncelle:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    komutlar = sorted(BURASI.glob('*/komut*.txt'))
    if not komutlar:
        print('HATA: hiç komut dosyası bulunamadı', file=sys.stderr)
        return 2
    kalan = 0
    for dosya in komutlar:
        ad = dosya.relative_to(KOK).as_posix()
        kayit = dosya.with_name(dosya.name.replace('komut', 'cikti', 1))
        yeni = calistir(komut_oku(dosya))
        if guncelle:
            kayit.write_text(yeni, encoding='utf-8')
            print(f'yazıldı  {kayit.relative_to(KOK).as_posix()}')
            continue
        eski = kayit.read_text(encoding='utf-8') if kayit.exists() else None
        if eski == yeni:
            print(f'aynı     {ad}')
            continue
        kalan += 1
        print(f'FARKLI   {ad}' + ('' if eski is not None else f' (kayıt yok: {kayit.name})'))
        sys.stdout.writelines(difflib.unified_diff((eski or '').splitlines(True), yeni.splitlines(True), 'kayıtlı', 'şimdi'))
    if not guncelle:
        print(f'{len(komutlar)} komut, {kalan} fark')
    return 1 if kalan else 0


if __name__ == '__main__':
    sys.exit(main())
