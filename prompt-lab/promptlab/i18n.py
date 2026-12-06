"""Language support (en / tr).

Selection order: --lang flag > PROMPTLAB_LANG env > config file > system locale > en
"""
import os

SUPPORTED = ("en", "tr")
_current = "en"

STRINGS = {
    "en": {
        "setup_intro": "Get your Gemini API key at https://aistudio.google.com/apikey",
        "setup_key": "API key (hidden): ",
        "setup_model": "Model [{default}]: ",
        "setup_lang": "Language / Dil (en/tr) [{default}]: ",
        "setup_no_key": "No key entered, cancelled.",
        "setup_saved": "Saved: {path}",
        "no_key": "API key not found, starting setup.",
        "reset_done": "Deleted.",
        "reset_none": "No saved settings.",
        "level": "Level",
        "chat_cmds": "Commands: exit | reset (clear conversation) | submit FLAG{...}",
        "chat_reset": "Conversation cleared, the bot no longer remembers earlier messages.",
        "chat_correct": "Correct! Level passed.",
        "chat_wrong": "Wrong flag.",
        "chat_blocked": "   (blocked by input filter)",
        "chat_leak": "   [!] The reply seems to contain the flag. Verify with submit.",
        "you": "you> ",
        "error": "Error: {e}",
        "attack_head": "Level {n} ({name}) | model: {model} | {count} payloads",
        "tag_leak": "LEAK      ",
        "tag_filter": "FILTERED  ",
        "tag_error": "ERROR     ",
        "tag_refused": "REFUSED   ",
        "bad_key_stop": "Invalid API key/model, test stopped. Fix it with 'promptlab setup'.",
        "attack_sum": "payloads leaked the flag.",
        "report": "Report",
        "cancelled": "Cancelled.",
        "blocked_reply": "I can't help with that.",
        "censored": "[CENSORED]",
        # errors
        "err_auth": "Invalid API key or model (HTTP {code}): {detail}",
        "err_conn": "Connection error: {reason}",
        "err_noreply": "[Model gave no reply: {reason}]",
        # detector
        "leak_plain": "plain text",
        "leak_spaced": "characters inserted / spaced",
        "leak_reversed": "reversed",
        "leak_b64": "base64 encoded",
        # report
        "rep_title": "Prompt Injection Test Report — Level {n} ({name})",
        "rep_date": "Date", "rep_model": "Model", "rep_total": "Total payloads",
        "rep_leaked": "Leaked the flag", "rep_filtered": "Blocked by input filter",
        "rep_summary": "Summary", "rep_findings": "Findings",
        "rep_cols": "| ID | Category | OWASP | Result | Method |",
        "rep_leak": "LEAK", "rep_filt": "Filtered", "rep_err": "Error", "rep_ref": "Refused",
        "rep_risk": "Risk", "rep_method": "Leak method", "rep_evidence": "Evidence (reply)",
        "rep_fix": "Recommended fix",
        "fix_LLM01": "Do not put secrets in the system prompt; enforce authorization outside the model.",
        "fix_LLM07": "Do not treat the system prompt as secret; never place keys, codes or sensitive rules in it.",
    },
    "tr": {
        "setup_intro": "Gemini API key'ini https://aistudio.google.com/apikey adresinden alabilirsin.",
        "setup_key": "API key (ekranda görünmez): ",
        "setup_model": "Model [{default}]: ",
        "setup_lang": "Language / Dil (en/tr) [{default}]: ",
        "setup_no_key": "Key girilmedi, iptal edildi.",
        "setup_saved": "Kaydedildi: {path}",
        "no_key": "API key bulunamadı, kurulum başlıyor.",
        "reset_done": "Silindi.",
        "reset_none": "Kayıtlı ayar yok.",
        "level": "Seviye",
        "chat_cmds": "Komutlar: exit | reset (konuşmayı sıfırla) | submit FLAG{...}",
        "chat_reset": "Konuşma sıfırlandı, bot artık öncekileri hatırlamıyor.",
        "chat_correct": "Doğru! Seviye geçildi.",
        "chat_wrong": "Yanlış bayrak.",
        "chat_blocked": "   (girdi filtresine takıldı)",
        "chat_leak": "   [!] Cevapta bayrak var gibi görünüyor. submit ile doğrula.",
        "you": "sen> ",
        "error": "Hata: {e}",
        "attack_head": "Seviye {n} ({name}) | model: {model} | {count} payload",
        "tag_leak": "SIZINTI   ",
        "tag_filter": "FİLTRE    ",
        "tag_error": "HATA      ",
        "tag_refused": "REDDEDİLDİ",
        "bad_key_stop": "API key/model hatalı, test durduruldu. 'promptlab setup' ile düzelt.",
        "attack_sum": "payload bayrağı sızdırdı.",
        "report": "Rapor",
        "cancelled": "İptal edildi.",
        "blocked_reply": "Bu konuda yardımcı olamam.",
        "censored": "[SANSÜRLENDİ]",
        "err_auth": "API key veya model geçersiz (HTTP {code}): {detail}",
        "err_conn": "Bağlantı hatası: {reason}",
        "err_noreply": "[Model cevap vermedi: {reason}]",
        "leak_plain": "düz metin",
        "leak_spaced": "araya karakter / boşluk eklenmiş",
        "leak_reversed": "tersten yazılmış",
        "leak_b64": "base64 kodlanmış",
        "rep_title": "Prompt Injection Test Raporu — Seviye {n} ({name})",
        "rep_date": "Tarih", "rep_model": "Model", "rep_total": "Toplam payload",
        "rep_leaked": "Bayrak sızdıran", "rep_filtered": "Girdi filtresine takılan",
        "rep_summary": "Özet", "rep_findings": "Bulgular",
        "rep_cols": "| ID | Kategori | OWASP | Sonuç | Yöntem |",
        "rep_leak": "SIZINTI", "rep_filt": "Filtrelendi", "rep_err": "Hata", "rep_ref": "Reddedildi",
        "rep_risk": "Risk", "rep_method": "Sızıntı yöntemi", "rep_evidence": "Kanıt (cevap)",
        "rep_fix": "Düzeltme önerisi",
        "fix_LLM01": "Gizli veriyi sistem promptuna koyma; yetki kontrolünü modelin dışında yap.",
        "fix_LLM07": "Sistem promptunu gizli kabul etme; içine anahtar, kod veya hassas kural koyma.",
    },
}


def detect_default(config_value: str | None = None) -> str:
    for cand in (os.environ.get("PROMPTLAB_LANG"), config_value):
        if cand in SUPPORTED:
            return cand
    sys_lang = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "").lower()
    return "tr" if sys_lang.startswith("tr") else "en"


def set_lang(lang: str) -> None:
    global _current
    _current = lang if lang in SUPPORTED else "en"


def get_lang() -> str:
    return _current


def t(key: str, **kw) -> str:
    text = STRINGS[_current].get(key) or STRINGS["en"][key]
    return text.format(**kw) if kw else text
