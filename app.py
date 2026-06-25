from fastapi import FastAPI, UploadFile, File, HTTPException
from extractor import extract_metadata
import shutil
import os

app = FastAPI(title="Metadata Extraction API")

@app.post("/extract/")
async def extract_api(file: UploadFile = File(...)):
    # Updated to allow all the file types we encountered
    allowed_extensions = ('.docx', '.png', '.pdf', '.pdf.docx')
    if not file.filename.lower().endswith(allowed_extensions):
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file format. Please upload one of: {allowed_extensions}"
        )
        
    temp_file_path = f"temp_{file.filename}"
    
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        metadata = extract_metadata(temp_file_path)
    except Exception as e:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        raise HTTPException(status_code=500, detail=str(e))
        
    # Clean up the temporary file after processing
    if os.path.exists(temp_file_path):
        os.remove(temp_file_path)
        
    return {"filename": file.filename, "extracted_metadata": metadata}