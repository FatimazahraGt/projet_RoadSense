import os
import uuid
import cv2
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

app = FastAPI(title="Ingestion Video Service (Python)")

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
FRAMES_DIR = "frames"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

@app.get("/health")
def health():
    return {"status": "ingestion-video-py running"}

@app.post("/video/upload")
async def upload_video(file: UploadFile = File(...)):
    try:
        video_id = str(uuid.uuid4())
        video_filename = f"{video_id}_{file.filename}"
        video_path = os.path.join(UPLOAD_DIR, video_filename)

        with open(video_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extraction des frames (1 image par seconde)
        frames_count = extract_frames(video_path, video_id)

        # === APPEL DETECTION SUR LA PREMIERE FRAME ===
        detection_result = None
        try:
            first_frame_path = os.path.join(FRAMES_DIR, f"{video_id}_frame_0.jpg")
            if os.path.exists(first_frame_path):
                import requests
                with open(first_frame_path, "rb") as f:
                    # Envoi au service de détection (port 8001)
                    # Note: le service de détection attend un champ "file"
                    resp = requests.post(
                        "http://localhost:8001/detect",
                        files={"file": f}
                    )
                    if resp.status_code == 200:
                        detection_result = resp.json()
                        # On enrichit l'URL de l'image annotée pour qu'elle pointe vers le bon service
                        # Le service renvoie "/results/..." on doit ajouter l'host
                        # Mais le frontend s'attend à recevoir data.annotated_image_url
        except Exception as det_err:
            print(f"Detection error: {det_err}")

        return {
            "status": "success",
            "video_id": video_id,
            "frames_count": frames_count,
            "message": "Vidéo uploadée et traitée.",
            "detection": detection_result # Ajout du résultat
        }
    except Exception as e:
        print(f"Error upload: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def extract_frames(video_path, video_id):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise Exception("Impossible d'ouvrir la vidéo")

    count = 0
    frame_rate = 1 # Sauvegarder 1 frame toutes les X frames ? 
    # Pour faire simple : 1 frame par seconde (FPS)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0: fps = 30 # Fallback
    
    frame_interval = int(fps) # 1 image par seconde

    frame_idx = 0
    saved_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_interval == 0:
            frame_name = f"{video_id}_frame_{saved_count}.jpg"
            frame_path = os.path.join(FRAMES_DIR, frame_name)
            cv2.imwrite(frame_path, frame)
            saved_count += 1
        
        frame_idx += 1

    cap.release()
    return saved_count

@app.get("/frames/{filename}")
def get_frame(filename: str):
    path = os.path.join(FRAMES_DIR, filename)
    if os.path.exists(path):
        return FileResponse(path)
    return HTTPException(status_code=404, detail="Frame not found")
