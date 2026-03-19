# src/ihyee/client.py
"""Synchronous ihyee API client."""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import httpx

from ihyee.exceptions import (
    AuthError,
    BadRequestError,
    IhyeeError,
    RateLimitError,
    ServerError,
)
from ihyee.models import FetchResponse, SearchResponse


def _resolve_api_key(api_key: Optional[str]) -> str:
    if api_key:
        return api_key
    key = os.environ.get("IHYEE_API_KEY")
    if key:
        return key
    raise AuthError(
        code="missing_key",
        message="No API key provided. Pass api_key= or set IHYEE_API_KEY environment variable.",
        status_code=401,
    )


def _build_payload(required: Dict[str, Any], **kwargs: Any) -> Dict[str, Any]:
    payload = dict(required)
    for key, value in kwargs.items():
        if value is not None:
            payload[key] = value
    return payload


def _handle_errors(response: httpx.Response) -> None:
    if response.is_success:
        return

    try:
        body = response.json()
        error = body.get("error", {})
        code = error.get("code", "unknown")
        message = error.get("message", response.text)
    except Exception:
        code = "unknown"
        message = response.text
        error = {}

    if response.status_code == 429:
        retry_after = error.get("retry_after_seconds")
        raise RateLimitError(code, message, retry_after)
    elif response.status_code in (401, 403):
        raise AuthError(code, message, response.status_code)
    elif response.status_code == 400:
        raise BadRequestError(code, message, response.status_code)
    else:
        raise ServerError(code, message, response.status_code)


class Ihyee:
    """Synchronous client for the ihyee web intelligence API.

    Usage::

        from ihyee import Ihyee

        client = Ihyee(api_key="your_key")
        results = client.search("transformer architecture")
        print(results.content[0].text.summary)
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://ihyee.delta-telematics.ca",
        timeout: float = 60.0,
    ) -> None:
        resolved_key = _resolve_api_key(api_key)
        self._http = httpx.Client(
            base_url=base_url,
            headers={"Authorization": f"Bearer {resolved_key}"},
            timeout=timeout,
        )

    def search(
        self,
        query: str,
        *,
        max_results: int = 5,
        content_mode: str = "both",
        render: bool = False,
        summarize_sentences: int = 10,
        before: Optional[str] = None,
        after: Optional[str] = None,
        date_restrict: Optional[str] = None,
        must_have: Optional[str] = None,
        intext: Optional[str] = None,
        and_condition: Optional[str] = None,
    ) -> SearchResponse:
        """Search the web and return extracted content from top results."""
        payload = _build_payload(
            {"query": query, "max_results": max_results, "content_mode": content_mode,
             "render": render, "summarize_sentences": summarize_sentences},
            before=before, after=after, date_restrict=date_restrict,
            must_have=must_have, intext=intext, and_condition=and_condition,
        )
        response = self._http.post("/v1/search", json=payload)
        _handle_errors(response)
        return SearchResponse.model_validate(response.json())

    def fetch(
        self,
        urls: List[str],
        *,
        content_mode: str = "both",
        render: bool = False,
        summarize_sentences: int = 10,
    ) -> FetchResponse:
        """Fetch and extract content from specific URLs."""
        payload = {
            "urls": urls,
            "content_mode": content_mode,
            "render": render,
            "summarize_sentences": summarize_sentences,
        }
        response = self._http.post("/v1/fetch", json=payload)
        _handle_errors(response)
        return FetchResponse.model_validate(response.json())

    def render(
        self,
        url: str,
        *,
        wait_for: str = "networkidle",
        wait_selector: Optional[str] = None,
        timeout_ms: int = 30000,
        content_mode: str = "both",
        summarize_sentences: int = 10,
    ) -> FetchResponse:
        """Force full Playwright render of a URL."""
        payload = _build_payload(
            {"url": url, "wait_for": wait_for, "timeout_ms": timeout_ms,
             "content_mode": content_mode, "summarize_sentences": summarize_sentences},
            wait_selector=wait_selector,
        )
        response = self._http.post("/v1/render", json=payload)
        _handle_errors(response)
        return FetchResponse.model_validate(response.json())

    def close(self) -> None:
        """Close the HTTP client."""
        self._http.close()

    def __enter__(self) -> Ihyee:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
