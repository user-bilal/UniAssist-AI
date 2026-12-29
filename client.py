"""HTTP client for the n8n chat webhook."""
import requests

class BackendError(Exception):
    """A message that is safe to show to the user."""

def ask(url: str, secret: str, session_id: str, message: str, history: list) -> dict:
    """Send one question to n8n and return the validated response."""
    if not url or not secret:
        raise BackendError("The app is not configured. Set the webhook URL and secret.")
    r = None
    try:
        r = requests.post(url, headers={"X-Webhook-Secret": secret}, timeout=120, json={
            "session_id": session_id, "message": message, "history": history[-6:]})
        data = r.json()
    except requests.Timeout:
        raise BackendError("The assistant took too long. Please try again.")
    except (requests.RequestException, ValueError) as e:
        status = r.status_code if r is not None else "none"
        reply = r.text[:200] if r is not None else ""
        raise BackendError(
            f"Problem: {type(e).__name__}, status: {status}, reply: {reply!r}")
    if not r.ok or not isinstance(data, dict) or not data.get("success") or not data.get("answer"):
        error = data.get("error") if isinstance(data, dict) else None
        raise BackendError(error or "The backend could not answer. Please try again.")
    return data
