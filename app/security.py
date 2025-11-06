
import os, hmac, json, hashlib
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-long-random")

def sign_deck(deck: list[int], game_id: str, expires_at: datetime) -> str:
    payload = json.dumps({
        "gid": game_id,
        "expires": int(expires_at.timestamp()),
        "deck": deck
    }, separators=(",", ":"), sort_keys=True)
    sig = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{sig}.{payload}"

def verify_deck_token(token: str) -> dict:
    try:
        sig, payload = token.split(".", 1)
    except ValueError:
        raise ValueError("Invalid token format")
    calc = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc, sig):
        raise ValueError("Invalid token signature")
    data = json.loads(payload)
    if int(datetime.utcnow().timestamp()) > data["expires"]:
        raise ValueError("Token expired")
    return data
