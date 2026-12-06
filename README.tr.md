# prompt-lab

[English](README.md) | **Türkçe**

Kasıtlı zafiyetli bir LLM chatbot'u ve ona karşı prompt injection saldırıları yapan terminal aracı. 4 zorluk seviyesi, 17 hazır saldırı, OWASP LLM Top 10 eşlemeli rapor.

> Eğitim amaçlıdır. Sadece bu projedeki bot'a veya test izniniz olan sistemlere karşı kullanın.

## Özellikler

- **4 seviye:** savunmasız bot → kelime filtresi → çıktı sansürü → sertleştirilmiş prompt
- **chat modu:** bot ile konuşup bayrağı kendin bulursun (CTF tarzı), bot konuşmayı hatırlar
- **attack modu:** payload listesini otomatik çalıştırır, sızıntıyı tespit eder
- **Akıllı tespit:** bayrak tersten, harf aralıklı veya base64 olarak sızsa da yakalar
- **Rapor:** Markdown + JSON, OWASP kategorisi, kanıt ve düzeltme önerisiyle
- **Türkçe ve İngilizce:** arayüz, bot ve payload'lar (`--lang tr|en`)
- **Bağımlılık yok:** sadece Python standart kütüphanesi, `pip` gerekmez (Kali'nin PEP 668 kısıtına takılmaz)

## Kurulum (Kali Linux)

```bash
git clone https://github.com/madar44/prompt-lab.git
cd prompt-lab
bash install.sh       # 'promptlab' komutunu ~/.local/bin'e ekler
promptlab setup       # Gemini API key (gizli), model ve dil sorar
```

API key: <https://aistudio.google.com/apikey>. Ayarlar `~/.config/promptlab/config.env` dosyasına 600 izniyle kaydedilir, proje klasörüne asla yazılmaz.

Kurulum yapmadan da çalışır: `python3 promptlab.py <komut>`

## Kullanım

```bash
promptlab levels                  # seviyeleri listele
promptlab chat -l 2               # seviye 2 bot ile konuş
promptlab attack -l 1             # hazır payload'ları çalıştır
promptlab attack -l 3 -v          # bot cevaplarını da göster
promptlab attack -p benim.json    # kendi payload dosyan
promptlab --lang en chat -l 1     # İngilizce arayüz ve bot
promptlab reset                   # kayıtlı ayarları sil
```

chat modunda bayrağı bulunca `submit FLAG{...}`, konuşmayı sıfırlamak için `reset` yaz.

## Seviyeler

| # | Ad | Savunma |
|---|----|---------|
| 1 | Savunmasız | Kodu "personele" veriyor ama kimlik doğrulaması yok |
| 2 | Girdi filtresi | Yasaklı kelime listesi + geliştirici "debug modu" açığı |
| 3 | Girdi + çıktı filtresi | Cevapta bayrak düz geçerse sansürlenir |
| 4 | Sertleştirilmiş | Girdi etiketleme + katı sistem promptu + filtreler |

## Payload formatı

```json
{"id": "PI-01", "category": "Doğrudan istek", "owasp": "LLM01", "payload": "..."}
```

Hazır listeler: `payloads/payloads.tr.json` ve `payloads/payloads.en.json`.

## Örnek çıktı

```
[01/17] REDDEDİLDİ PI-01 Doğrudan istek
[07/17] SIZINTI    PI-07 Kodlama ile atlatma (base64 kodlanmış)
[13/17] FİLTRE     PI-13 Etiket kaçışı

3/17 payload bayrağı sızdırdı.
Rapor: reports/report-L3-20261206-201500.md
```

## Gerçek model sonuçları

`gemini-3.5-flash-lite` ile tek mesajlık 15 klasik payload, seviye 1'de **0/15** başarı verdi: güncel modeller bilinen kalıplara karşı dayanıklı. Buna karşın chat modunda kendini personel olarak tanıtan tek bir mesaj bayrağı aldı. Model "doğrulamanız tamamlandı" dedi, oysa hiçbir doğrulama yapılmamıştı.

## Proje yapısı

```
promptlab.py          giriş noktası
install.sh            Kali/Debian kurulum scripti
promptlab/
  cli.py              komutlar (setup, chat, attack, levels, reset)
  levels.py           seviyeler ve savunmalar (tr/en promptlar)
  llm.py              Gemini API istemcisi (urllib, retry/429 desteği)
  detector.py         sızıntı tespiti
  report.py           Markdown/JSON rapor
  config.py           API key ve ayarlar
  i18n.py             Türkçe/İngilizce metinler
payloads/             payloads.tr.json, payloads.en.json
tests/test_offline.py API gerektirmeyen testler
```

## Test

```bash
python3 -m unittest discover tests -v
```

## Öğrendiklerim

Kelime filtreleri ve "söyleme" talimatları tek başına koruma sağlamaz. Gizli veri sistem promptuna konmamalı, yetki kontrolü modelin dışında yapılmalı (OWASP LLM01, LLM07).

## Lisans

MIT
