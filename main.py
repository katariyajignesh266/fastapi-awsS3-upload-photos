# .venv\Scripts\python.exe -m uvicorn main:app --reload


from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import boto3
import uuid

app = FastAPI()

# Static & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# AWS config (SAFE)
AWS_BUCKET_NAME = "my-fastapi-upload-jignesh"

s3 = boto3.client("s3")  # uses env variables automatically

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    try:
        # Generate unique filename
        ext = file.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{ext}"

        # Upload to S3
        s3.upload_fileobj(
            file.file,
            AWS_BUCKET_NAME,
            filename,
            ExtraArgs={"ContentType": file.content_type}
        )

        image_url = f"https://s3.amazonaws.com/{AWS_BUCKET_NAME}/{filename}"

        return JSONResponse({
            "status": "success",
            "image_url": image_url
        })

    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)})
