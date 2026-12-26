"""python3 test_title.py"""
from title import check, words

def kinds(title, thumb=None): return {k for k, _ in check(title, thumb)["issues"]}

assert len(words("Üç Şüpheli Çöpten Çıktı")) == 4
assert "duplicate" in kinds("Kapı Neden AÇIK?", "açık")
assert "duplicate" in kinds("İki Cuma, Bir Casus", "IKI")
assert "duplicate" not in kinds("İki Şüpheli ve Bir Casus", "BİR KASA VE")
assert "thumb-length" not in kinds("Almanya Bebeği Neden Yasakladı?", "KİM DİNLİYOR?")
assert "thumb-length" in kinds("Almanya Bebeği Neden Yasakladı?", "BU BEBEK SİZİ DİNLİYOR")
assert "vague" in kinds("İnanılmaz Sır: 3 Mektup")
print("title: ok")
