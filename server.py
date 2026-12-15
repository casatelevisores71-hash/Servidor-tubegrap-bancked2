
import os
import shutil
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

app = FastAPI(title="Backend Multimedia Propio")

# Permitir que tu página web (desde Netlify, Tiiny.host o local) se conecte sin errores CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
def health_check():
    """Ruta principal para comprobar que tu servidor está encendido y público."""
    return {
        "estado": "activo",
        "mensaje": "Tu servidor propio en la nube está funcionando correctamente."
    }


@app.post("/api/procesar-archivo")
async def procesar_archivo(archivo: UploadFile = File(...)):
    """
    Ejemplo de endpoint propio: recibe un archivo de audio o video subido por el usuario,
    lo guarda temporalmente y devuelve su enlace de descarga directa.
    """
    if not archivo.filename:
        raise HTTPException(status_code=400, detail="Archivo no válido.")

    ext = os.path.splitext(archivo.filename)[1]
    file_id = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, file_id)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(archivo.file, buffer)

    return {
        "ok": True,
        "nombre_original": archivo.filename,
        "url_descarga": f"/api/descargar/{file_id}"
    }


@app.get("/api/descargar/{file_id}")
def descargar_archivo(file_id: str):
    """Entrega el archivo procesado como descarga directa al navegador o celular."""
    safe_name = os.path.basename(file_id)
    file_path = os.path.join(UPLOAD_DIR, safe_name)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Archivo no encontrado.")

    return FileResponse(
        path=file_path,
        filename=safe_name,
        media_type="application/octet-stream"
       )
   

