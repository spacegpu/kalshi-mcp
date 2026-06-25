from __future__ import annotations

import base64
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


PRODUCTION_BASE_URL = "https://external-api.kalshi.com"
DEMO_BASE_URL = "https://external-api.demo.kalshi.co"
API_PREFIX = "/trade-api/v2"


class KalshiConfigError(RuntimeError):
    """Raised when required Kalshi configuration is missing or invalid."""


def compact_params(params: dict[str, Any]) -> dict[str, Any]:
    """Drop unset values before passing query parameters or JSON bodies."""
    return {key: value for key, value in params.items() if value is not None}


@dataclass(frozen=True)
class KalshiSettings:
    base_url: str
    key_id: str | None
    private_key_pem: str | None
    enable_trading: bool

    @classmethod
    def from_env(cls) -> "KalshiSettings":
        env = os.getenv("KALSHI_ENV", "demo").strip().lower()
        default_base_url = PRODUCTION_BASE_URL if env in {"prod", "production"} else DEMO_BASE_URL
        base_url = os.getenv("KALSHI_BASE_URL", default_base_url).rstrip("/")

        private_key_pem = os.getenv("KALSHI_PRIVATE_KEY")
        private_key_path = os.getenv("KALSHI_PRIVATE_KEY_PATH")
        if private_key_pem:
            private_key_pem = private_key_pem.replace("\\n", "\n")
        elif private_key_path:
            private_key_pem = Path(private_key_path).read_text(encoding="utf-8")

        enable_trading = os.getenv("KALSHI_ENABLE_TRADING", "").strip().lower()

        return cls(
            base_url=base_url,
            key_id=os.getenv("KALSHI_API_KEY_ID"),
            private_key_pem=private_key_pem,
            enable_trading=enable_trading in {"1", "true", "yes", "on"},
        )


class KalshiClient:
    def __init__(self, settings: KalshiSettings | None = None, timeout: float = 20.0) -> None:
        self.settings = settings or KalshiSettings.from_env()
        self._timeout = timeout
        self._private_key: rsa.RSAPrivateKey | None = None

    async def get(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        authenticated: bool = False,
    ) -> dict[str, Any]:
        return await self.request("GET", path, params=params, authenticated=authenticated)

    async def post(
        self,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        authenticated: bool = True,
    ) -> dict[str, Any]:
        return await self.request("POST", path, json=json, authenticated=authenticated)

    async def delete(
        self,
        path: str,
        *,
        authenticated: bool = True,
    ) -> dict[str, Any]:
        return await self.request("DELETE", path, authenticated=authenticated)

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        authenticated: bool = False,
    ) -> dict[str, Any]:
        full_path = self._normalize_path(path)
        headers = {"Content-Type": "application/json"}
        if authenticated:
            headers.update(self._auth_headers(method, full_path))

        async with httpx.AsyncClient(base_url=self.settings.base_url, timeout=self._timeout) as client:
            response = await client.request(
                method,
                full_path,
                params=compact_params(params or {}),
                json=compact_params(json or {}) if json is not None else None,
                headers=headers,
            )

        if response.status_code >= 400:
            raise RuntimeError(
                f"Kalshi API {method} {full_path} failed with "
                f"{response.status_code}: {response.text}"
            )

        if not response.content:
            return {}
        return response.json()

    def _normalize_path(self, path: str) -> str:
        if not path.startswith("/"):
            path = f"/{path}"
        if not path.startswith(API_PREFIX):
            path = f"{API_PREFIX}{path}"
        return path

    def _auth_headers(self, method: str, path: str) -> dict[str, str]:
        if not self.settings.key_id or not self.settings.private_key_pem:
            raise KalshiConfigError(
                "Authenticated Kalshi tools require KALSHI_API_KEY_ID and either "
                "KALSHI_PRIVATE_KEY or KALSHI_PRIVATE_KEY_PATH."
            )

        timestamp_ms = str(int(time.time() * 1000))
        message = f"{timestamp_ms}{method.upper()}{path.split('?', 1)[0]}"
        signature = self._sign(message)
        return {
            "KALSHI-ACCESS-KEY": self.settings.key_id,
            "KALSHI-ACCESS-SIGNATURE": signature,
            "KALSHI-ACCESS-TIMESTAMP": timestamp_ms,
        }

    def _sign(self, message: str) -> str:
        private_key = self._load_private_key()
        signature = private_key.sign(
            message.encode("utf-8"),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.DIGEST_LENGTH,
            ),
            hashes.SHA256(),
        )
        return base64.b64encode(signature).decode("utf-8")

    def _load_private_key(self) -> rsa.RSAPrivateKey:
        if self._private_key is not None:
            return self._private_key

        if not self.settings.private_key_pem:
            raise KalshiConfigError("KALSHI_PRIVATE_KEY or KALSHI_PRIVATE_KEY_PATH is required.")

        key = serialization.load_pem_private_key(
            self.settings.private_key_pem.encode("utf-8"),
            password=None,
        )
        if not isinstance(key, rsa.RSAPrivateKey):
            raise KalshiConfigError("Kalshi private key must be an RSA private key.")

        self._private_key = key
        return key
