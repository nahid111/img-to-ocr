"""Response schemas for the OCR API."""

from fastapi import UploadFile
from pydantic import BaseModel


class ExtractTextRequest(BaseModel):
    """Request model for text extraction."""

    image: UploadFile


class BaseResponse(BaseModel):
    """Base response model with common functionality."""

    success: bool
    text: str = ''


class OCRResponse(BaseResponse):
    """Response model for OCR extraction."""

    confidence: float = 0.0
    processing_time_ms: int = 0
