# src/ihyee/models.py
"""Pydantic response models for the ihyee API."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class ExtractedLink(BaseModel):
    url: str
    text: str
    context: str = ""


class TextContent(BaseModel):
    full_text: Optional[str] = None
    summary: Optional[str] = None
    author: str = "Unknown"
    date_published: str = "Unknown"
    links: List[ExtractedLink] = []
    error: Optional[str] = None


class ImageContent(BaseModel):
    url: str
    alt: str = ""


class DocumentContent(BaseModel):
    s3_url: str
    original_url: str
    content_type: str
    size_bytes: int


class ContentItem(BaseModel):
    type: str
    url: Optional[str] = None
    text: Optional[TextContent] = None
    image_url: Optional[ImageContent] = None
    document: Optional[DocumentContent] = None


class ResponseMeta(BaseModel):
    search_time_ms: Optional[int] = None
    pages_fetched: int = 0
    pages_rendered: int = 0
    content_mode: str = "both"
    degraded: bool = False
    render_skipped: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    results_count: int
    content: List[ContentItem]
    meta: ResponseMeta


class FetchResponse(BaseModel):
    content: List[ContentItem]
    meta: ResponseMeta
