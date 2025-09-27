from io import BytesIO

from PIL import Image, UnidentifiedImageError
from fastapi import HTTPException, UploadFile

from app.core.settings import settings


def validate_image_format(file: UploadFile) -> None:
    """Validate uploaded image file using PIL.

    Args:
        file: The uploaded file to validate

    Raises:
        HTTPException: If image is unreadable or not JPEG
    """
    image_data = file.file.read()
    file.file.seek(0)  # Reset pointer for future use

    # Try to open the image
    try:
        with Image.open(BytesIO(image_data)) as img:
            if img.format != 'JPEG':
                raise HTTPException(
                    status_code=400,
                    detail=f"Image format is '{img.format}', but only JPEG is supported",
                )
    except UnidentifiedImageError as e:
        raise HTTPException(
            status_code=400,
            detail=f'Uploaded file is not a valid image or is corrupted: {e!s}',
        ) from e


def validate_image(file: UploadFile) -> None:
    """Validate uploaded image file.

    Args:
        file: The uploaded file to validate

    Raises:
        HTTPException: If file validation fails
    """
    # Check content type
    if (
        not file.content_type
        or file.content_type.lower() not in settings.allowed_mime_types
    ):
        allowed_types = ', '.join(settings.allowed_mime_types)
        raise HTTPException(
            status_code=400,
            detail=f'Only these file types are supported: {allowed_types}',
        )

    # Check file extension
    if not file.filename or not any(
        file.filename.lower().endswith(ext)
        for ext in settings.allowed_extensions
    ):
        allowed_extensions = ', '.join(settings.allowed_extensions)
        raise HTTPException(
            status_code=400,
            detail=f'File must have one of these extensions: {allowed_extensions}',
        )

    # Check file size
    if file.size is not None and file.size > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f'File size exceeds {settings.max_file_size_mb}MB limit',
        )

    validate_image_format(file)
