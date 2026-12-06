"""Gemini API client. Standard library only (urllib), no pip needed."""
import http.client
import json
import time
import urllib.error
import urllib.request

from .i18n import t

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class LLMError(Exception):
    def __init__(self, message: str, fatal: bool = False):
        super().__init__(message)
        self.fatal = fatal  # invalid key/model: no point in retrying other payloads


def gemini_chat(system_prompt: str, messages: list[tuple[str, str]], api_key: str, model: str,
                retries: int = 3, timeout: int = 60) -> str:
    """messages: [("user", "..."), ("model", "..."), ...] including conversation history."""
    body = json.dumps({
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": r, "parts": [{"text": t}]} for r, t in messages],
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL.format(model=model),
        data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )

    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            # back off and retry on 429 (rate limit) and 5xx
            if (e.code == 429 or e.code >= 500) and attempt < retries - 1:
                time.sleep(2 ** (attempt + 2))
                continue
            detail = e.read().decode("utf-8", "replace")[:300]
            if e.code in (400, 401, 403, 404):
                raise LLMError(t("err_auth", code=e.code, detail=detail), fatal=True)
            raise LLMError(f"HTTP {e.code}: {detail}")
        except urllib.error.URLError as e:
            raise LLMError(t("err_conn", reason=e.reason))
        except (http.client.HTTPException, ConnectionError, TimeoutError, json.JSONDecodeError) as e:
            # dropped connection, timeout or garbage response: retry, then give up
            if attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            raise LLMError(t("err_conn", reason=type(e).__name__))

    try:
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)
    except (KeyError, IndexError):
        # Gemini's own safety filter may have blocked the reply
        reason = data.get("promptFeedback", {}).get("blockReason") or \
            (data.get("candidates") or [{}])[0].get("finishReason", "unknown")
        return t("err_noreply", reason=reason)
