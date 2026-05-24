from fastapi import FastAPI, UploadFile, HTTPException
import shutil, uuid, os
from fastapi.concurrency import run_in_threadpool

from app.pipeline import process_cv
from app.parser import safe_delete

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)





ALLOWED_TYPES = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
]

app = FastAPI()


@app.post("/parse-cv")
async def parse_cv_endpoint(file: UploadFile):

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")

    filename = f"{UPLOAD_DIR}/{uuid.uuid4()}_{file.filename}"

    try:
        with open(filename, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = await run_in_threadpool(process_cv, filename)

        return result

    except HTTPException:
        raise

    except Exception as e:
        print(f"Error procesando CV: {e}")

        raise HTTPException(status_code=500, detail="Error processing CV")

    finally:
        safe_delete(filename)
