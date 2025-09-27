"""Utility functions for the OCR API."""

import logging
import math
import os
import time

from fastapi import HTTPException
from google.cloud import vision

from app.core.settings import settings
from app.schemas import OCRResponse


logger = logging.getLogger(__name__)


def calculate_processing_time(start_time: float) -> int:
    """Return elapsed time in milliseconds since start_time."""
    elapsed = time.time() - start_time

    if (
        elapsed < 0
        or not isinstance(start_time, (int, float))
        or math.isnan(start_time)
    ):
        raise ValueError('Invalid start_time')

    return int(elapsed * 1000)


def calculate_confidence(texts: list[vision.TextAnnotation] | None) -> float:
    """Calculate confidence from all detected text blocks."""
    if texts is None:
        return 0.0
    if len(texts) == 0:
        return 0.0
    return sum(
        text.confidence if hasattr(text, 'confidence') else 0.95
        for text in texts
    ) / len(texts)


def get_vision_client() -> vision.ImageAnnotatorClient | None:
    """Initialize and return Google Cloud Vision client."""
    # Set Google Cloud credentials if provided
    if not settings.google_application_credentials:
        logger.error(
            'Google Cloud Vision client not initialized: no credentials provided'
        )
        return None
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = (
        settings.google_application_credentials
    )
    if settings.google_cloud_project:
        os.environ['GOOGLE_CLOUD_PROJECT'] = settings.google_cloud_project
    try:
        client = vision.ImageAnnotatorClient()
        logger.info('Google Cloud Vision client initialized successfully')
        return client
    except Exception as e:
        logger.error(f'Failed to initialize Google Cloud Vision client: {e!s}')
        return None


def extract_text_from_image(
    image_data: bytes, client: vision.ImageAnnotatorClient | None
) -> OCRResponse:
    """Extract text from image using Google Cloud Vision API.

    Args:
        image_data: Raw image bytes
        client: Google Cloud Vision client

    Returns:
        OCRResponse with extraction results
    """
    if not client:
        raise HTTPException(
            status_code=500,
            detail='Google Cloud Vision client is not initialized',
        )

    start_time = time.time()
    try:
        # Create Vision API image object
        v_image = vision.Image(content=image_data)

        # Perform text detection
        v_response = client.text_detection(image=v_image)

        # Check for vision API errors
        if v_response.error.message:
            logger.error(
                f'Error processing image: {v_response.error.message!s}'
            )
            raise HTTPException(
                status_code=500, detail=v_response.error.message
            )

        texts = v_response.text_annotations

        if not texts:
            raise HTTPException(
                status_code=400, detail='Image Contains No Text'
            )
        extracted_text = texts[0].description.strip()

        return OCRResponse(
            success=True,
            text=extracted_text,
            confidence=calculate_confidence(texts),
            processing_time_ms=calculate_processing_time(start_time),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f'Error processing image: {e!s}')
        raise HTTPException(status_code=500, detail=str(e)) from e
