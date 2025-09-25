import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict, Any
from .ocr_service import PattaOCRService

router = APIRouter()

# Initialize OCR service
ocr_service = PattaOCRService()

# Create uploads directory if it doesn't exist
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload_patta/")
async def upload_patta(file: UploadFile = File(...)):
    """
    Upload and process Tamil Patta document using OCR
    
    Args:
        file: Image file (JPG, PNG, etc.) containing the Patta document
        
    Returns:
        Dictionary containing extracted data and processing status
    """
    try:
        # Validate file type
        if file.content_type and not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400, 
                detail="File must be an image (JPG, PNG, etc.)"
            )
        
        # Save uploaded file
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb+") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process with OCR
        extracted_data = ocr_service.extract_patta_data(file_location)
        
        # Check for OCR errors
        if "error" in extracted_data:
            raise HTTPException(
                status_code=500,
                detail=f"OCR processing failed: {extracted_data['error']}"
            )
        
        # Save extracted data to JSON
        json_filename = f"patta_data_{file.filename.split('.')[0]}.json"
        json_path = os.path.join(UPLOAD_DIR, json_filename)
        ocr_service.save_extracted_data(extracted_data, json_path)
        
        return {
            "status": "success",
            "filename": file.filename,
            "file_location": file_location,
            "extracted_data": extracted_data,
            "json_output": json_path,
            "message": "Patta document processed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Processing failed: {str(e)}"
        )

@router.get("/health/")
async def health_check():
    """Health check endpoint for the digitization module"""
    return {
        "status": "healthy",
        "module": "digitization",
        "service": "patta_ocr"
    }
