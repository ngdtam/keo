"""Shared authentication helpers for manager and player modes."""

from __future__ import annotations

import hashlib
import hmac
import urllib.parse
from typing import Any

from fastapi import HTTPException, Request, Security
from fastapi.security import APIKeyHeader, APIKeyQuery, HTTPAuthorizationCredentials, HTTPBearer

from keo.core.catalog_reader import AuthUser

COOKIE_NAME = "keo_session"
COOKIE_MAX_AGE = 30 * 24 * 60 * 60

api_key_header = APIKeyHeader(
    name="X-Api-Key",
    auto_error=False,
    scheme_name="X-Api-Key",
    description="API key passed in X-Api-Key header",
)
api_key_query = APIKeyQuery(
    name="apikey",
    auto_error=False,
    scheme_name="apikey",
    description="API key passed as ?apikey= query parameter",
)
bearer_auth = HTTPBearer(
    auto_error=False,
    scheme_name="BearerAuth",
    description="API key passed as Authorization: Bearer <key>",
)


class LoginRequired(Exception):
    """A page was opened without a valid session."""


def get_services(request: Request) -> Any:
    return request.app.state.services


def session_value(token: str, user: AuthUser | None = None) -> str:
    if user is None:
        key = token.encode()
    else:
        secret = user.session_secret or token
        key = f"{user.username}:{user.password_hash}:{secret}".encode()
    return hmac.new(key, b"keo-session", hashlib.sha256).hexdigest()


def extract_api_key(
    request: Request,
    provided_key: str | None = None,
    *,
    allow_query: bool = True,
) -> str:
    candidates: tuple[str | None, ...] = (
        provided_key,
        request.query_params.get("apikey") if allow_query else None,
        request.headers.get("x-api-key"),
    )
    for candidate in candidates:
        if candidate and candidate.strip():
            return candidate.strip()
    auth_header = request.headers.get("authorization", "")
    scheme, _, credentials = auth_header.partition(" ")
    if scheme.lower() == "bearer" and credentials.strip():
        return credentials.strip()
    return ""


def _app_services(request: Request) -> Any:
    try:
        app = request.app
    except (AttributeError, KeyError):
        return None
    return getattr(getattr(app, "state", None), "services", None)


def _verify_credentials(
    request: Request,
    services: Any,
    token: str,
    user: AuthUser | None,
    session_store: Any,
    provided_key: str | None,
) -> bool:
    allow_query = not getattr(services, "disable_query_apikey", False)
    candidate_key = extract_api_key(request, provided_key, allow_query=allow_query)
    if candidate_key:
        if user is not None:
            if user.api_key and hmac.compare_digest(candidate_key.encode(), user.api_key.encode()):
                return True
            if token and not user.api_key_rotated and hmac.compare_digest(
                candidate_key.encode(), token.encode()
            ):
                return True
            return False
        return bool(token) and hmac.compare_digest(candidate_key.encode(), token.encode())

    cookie = request.cookies.get(COOKIE_NAME, "")
    if not cookie:
        return False
    if session_store is not None and session_store.verify_session(cookie):
        return True
    if user is not None:
        if not user.password_hash or not (user.session_secret or token):
            return False
        return hmac.compare_digest(cookie.encode(), session_value(token, user).encode())
    if not token:
        return False
    return hmac.compare_digest(cookie.encode(), session_value(token).encode())


def is_authorized(request: Request, target: Any, provided_key: str | None = None) -> bool:
    if isinstance(target, str):
        token = target
        services = _app_services(request)
    else:
        services = target
        token = getattr(services, "token", "")

    reader = getattr(services, "catalog_reader", None)
    user = reader.get_auth_user() if reader is not None else None
    return _verify_credentials(request, services, token, user, reader, provided_key)


def require_api(
    request: Request,
    x_api_key: str | None = Security(api_key_header),
    query_api_key: str | None = Security(api_key_query),
    bearer: HTTPAuthorizationCredentials | None = Security(bearer_auth),
) -> None:
    services = get_services(request)
    allow_query = not getattr(services, "disable_query_apikey", False)
    provided = x_api_key or (query_api_key if allow_query else None) or (bearer.credentials if bearer else None)
    # Use manager auth hook when library is present so initial auth_user seeding stays identical.
    auth_fn = getattr(services, "auth_check", None) or is_authorized
    if not auth_fn(request, services, provided_key=provided):
        raise HTTPException(status_code=401, detail="Missing or wrong token")
    used_api_key = bool(extract_api_key(request, provided_key=provided, allow_query=allow_query))
    if not used_api_key and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        origin = request.headers.get("origin", "").strip()
        if origin:
            origin_host = urllib.parse.urlparse(origin).netloc.lower()
            expected_host = (request.headers.get("host") or request.url.netloc or "").lower()
            if origin_host and expected_host and origin_host != expected_host:
                raise HTTPException(status_code=403, detail="Cross-origin request blocked")


def require_page(request: Request) -> None:
    services = get_services(request)
    auth_fn = getattr(services, "auth_check", None) or is_authorized
    if not auth_fn(request, services):
        raise LoginRequired()
