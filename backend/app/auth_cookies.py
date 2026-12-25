from fastapi import Response

from app import config

ACCESS_COOKIE = "access_token"
REFRESH_COOKIE = "refresh_token"
# The refresh cookie is only sent to /api/auth/*, never with normal API calls or WebSockets.
REFRESH_PATH = "/api/auth"


def set_auth_cookies(response: Response, access: str, refresh: str) -> None:
    response.set_cookie(
        ACCESS_COOKIE, access,
        max_age=config.ACCESS_TOKEN_MINUTES * 60,
        httponly=True,                # JavaScript can't read it, so XSS can't steal it
        secure=config.COOKIE_SECURE,  # HTTPS only in production
        samesite="lax",               # not sent on requests started by other sites (CSRF)
        path="/",
    )
    response.set_cookie(
        REFRESH_COOKIE, refresh,
        max_age=config.REFRESH_TOKEN_DAYS * 86400,
        httponly=True,
        secure=config.COOKIE_SECURE,
        samesite="strict",            # only ever needed by our own page's fetch calls
        path=REFRESH_PATH,
    )


def clear_auth_cookies(response: Response) -> None:
    # Path and flags must match the ones used when setting, or the browser keeps the cookie.
    response.delete_cookie(ACCESS_COOKIE, path="/", httponly=True,
                           secure=config.COOKIE_SECURE, samesite="lax")
    response.delete_cookie(REFRESH_COOKIE, path=REFRESH_PATH, httponly=True,
                           secure=config.COOKIE_SECURE, samesite="strict")