
import secrets
from fastapi import Request

def fetch_random_deck(num_pairs: int = 8) -> list[int]:
    # Replace with external random API if available.
    deck = list(range(num_pairs)) * 2
    for i in range(len(deck) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        deck[i], deck[j] = deck[j], deck[i]
    return deck

def get_client_ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host
