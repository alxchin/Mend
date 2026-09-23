from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address


def client_ip(request: Request) -> str:
    """Rate-limit key. Behind a reverse proxy the client can send its own
    X-Forwarded-For, and everything to the LEFT of the last hop is
    client-controlled -- keying on it would let anyone dodge the limit by
    rotating a fake header. The last hop is the one the platform's own proxy
    appended, so it can't be forged."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return get_remote_address(request)


limiter = Limiter(key_func=client_ip)
