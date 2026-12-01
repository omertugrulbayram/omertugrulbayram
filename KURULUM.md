# Profil README

README.md ve `assets/` içindeki üç hareketli SVG `scripts/generate.py` ile üretilir (yalnız Python standart kütüphanesi).
GitHub Actions (`readme-kareleri`) her gün çalıştırır.

| dosya | ne |
|---|---|
| `hero.svg` | ASCII portre (avatardan, `assets/src/portre.json`) + terminal tarzı tanıtım |
| `oda.svg` | izometrik gece odası: her obje bir proje ya da yarışmadan kalma; numaralı işaretler + lejant |
| `imza.svg` | terminal imzası: stack + şu an ne yapıyorum |
| `l-*.svg` | bağlantı düğmeleri (README'de her biri ayrı `<a>`: SVG içindeki bağlantılar GitHub'da tıklanmaz) |

## Düzenleme
- Yazılar, bağlantılar, stack, "şu an": `scripts/generate.py` → `CONFIG`.
- Odadaki objeler ve lejant: `oda()` içindeki `items` listesi.
- README.md'yi elle düzenleme; üretici üzerine yazar.
- Yerelde: `python scripts/generate.py`.
- `assets/src/`: gömülü yazı tipi (Outfit), Masa logosu ve pixel oda görüntüsü, ASCII portre ızgarası.
