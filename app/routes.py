"""API routes for the OCR application."""

from fastapi import APIRouter, Request, UploadFile
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.settings import settings
from app.schemas import BaseResponse, OCRResponse
from app.utils import extract_text_from_image, get_vision_client
from app.validators import validate_image


router = APIRouter()

limiter = Limiter(key_func=get_remote_address)

vision_client = get_vision_client()


@router.get('/', response_model=BaseResponse)
async def root() -> BaseResponse:
    """Health check endpoint."""
    msg = f'{settings.app_name} - {settings.app_version}, status: healthy'
    return BaseResponse(success=True, text=msg)


@router.get('/health', response_model=BaseResponse)
async def health_check() -> BaseResponse:
    """Detailed health check endpoint."""
    vision_status = 'available' if vision_client else 'unavailable'
    msg = f'{settings.app_name} - {settings.app_version}, google_cloud_vision: {vision_status}'
    return BaseResponse(success=True, text=msg)


@router.post('/extract-text')
@limiter.limit(settings.rate_limit)
async def extract_text(request: Request, image: UploadFile) -> OCRResponse:
    """Extract text from uploaded JPG image.

    Args:
        request: The incoming request
        image: JPG image file (max 10MB)

    Returns:
        JSON response with extracted text, confidence score, and processing time
    """
    validate_image(image)

    image_data = await image.read()

    return extract_text_from_image(image_data, vision_client)
