from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .db import Base, engine, get_db
from .models import Camera
from .schemas import CameraCreate
from .security import encrypt_secret
from .discovery import router as discovery_router

Base.metadata.create_all(bind=engine)
app = FastAPI(title="CamControl API", version="0.1.0", description="API inicial para gerenciamento de câmeras IP.")
app.include_router(discovery_router)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8080", "http://127.0.0.1:8080"], allow_credentials=True, allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])

@app.get("/health")
def health():
    return {"status": "ok", "app": "CamControl"}

@app.get("/api/cameras")
def list_cameras(db: Session = Depends(get_db)):
    return [{"id": c.id, "name": c.name, "protocol": c.protocol} for c in db.query(Camera).order_by(Camera.id.desc()).all()]

@app.post("/api/cameras", status_code=201)
def add_camera(payload: CameraCreate, db: Session = Depends(get_db)):
    camera = Camera(name=payload.name.strip(), protocol=payload.protocol, stream_ciphertext=encrypt_secret(payload.stream_url))
    db.add(camera)
    db.commit()
    db.refresh(camera)
    return {"id": camera.id, "name": camera.name, "protocol": camera.protocol}

@app.delete("/api/cameras/{camera_id}", status_code=204)
def delete_camera(camera_id: int, db: Session = Depends(get_db)):
    camera = db.get(Camera, camera_id)
    if camera is None:
        raise HTTPException(status_code=404, detail="Câmera não encontrada")
    db.delete(camera)
    db.commit()
    return None
