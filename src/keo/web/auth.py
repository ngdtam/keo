"""Manager authentication helpers wrapping shared core auth checks."""

from __future__ import annotations

import os
from typing import Any

from fastapi import Request

from keo.core.auth import (
    COOKIE_MAX_AGE,
    COOKIE_NAME,
    LoginRequired,
    _app_services,
    _verify_credentials,
    api_key_header,
    api_key_query,
    bearer_auth,
    extract_api_key,
    get_services,
    require_api,
    require_page,
    session_value,
)
from keo.core.catalog_reader import AuthUser


def ensure_services_auth_user(services: Any, *, reset_password: bool = False) -> AuthUser | None:
    """Seed or reset the single auth_user row from Services and KEO_* env defaults."""
    if not getattr(services, "token", ""):
        if reset_password:
            services.library.reset_auth_password()
        user = services.library.get_auth_user()
        if user is not None and user.password_hash and not user.session_secret:
            user = services.library.ensure_session_secret()
        return user
    return services.library.ensure_auth_user(
        services.token,
        default_username=os.environ.get("KEO_USERNAME", "admin"),
        default_api_key=os.environ.get("KEO_API_KEY", ""),
        reset_password=reset_password,
    )


def is_authorized(request: Request, target: Any, provided_key: str | None = None) -> bool:
    if isinstance(target, str):
        token = target
        services = _app_services(request)
    else:
        services = target
        token = getattr(services, "token", "")

    user: AuthUser | None = None
    library = getattr(services, "library", None)
    if library is not None:
        user = ensure_services_auth_user(services)
        return _verify_credentials(request, services, token, user, library, provided_key)

    reader = getattr(services, "catalog_reader", None)
    if reader is not None:
        user = reader.get_auth_user()
    return _verify_credentials(request, services, token, user, reader, provided_key)


__all__ = [
    "COOKIE_MAX_AGE",
    "COOKIE_NAME",
    "LoginRequired",
    "api_key_header",
    "api_key_query",
    "bearer_auth",
    "ensure_services_auth_user",
    "extract_api_key",
    "get_services",
    "is_authorized",
    "require_api",
    "require_page",
    "session_value",
]
