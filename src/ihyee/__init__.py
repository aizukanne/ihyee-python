"""ihyee — Python SDK for the ihyee web intelligence API."""
from __future__ import annotations

from ihyee._version import __version__
from ihyee.client import Ihyee
from ihyee.exceptions import (
    AuthError,
    BadRequestError,
    IhyeeError,
    RateLimitError,
    ServerError,
)
from ihyee.models import (
    ContentItem,
    DocumentContent,
    ExtractedLink,
    FetchResponse,
    ImageContent,
    ResponseMeta,
    SearchResponse,
    TextContent,
)

__all__ = [
    "__version__",
    "Ihyee",
    "IhyeeError",
    "AuthError",
    "RateLimitError",
    "BadRequestError",
    "ServerError",
    "SearchResponse",
    "FetchResponse",
    "ContentItem",
    "TextContent",
    "ImageContent",
    "DocumentContent",
    "ExtractedLink",
    "ResponseMeta",
]
