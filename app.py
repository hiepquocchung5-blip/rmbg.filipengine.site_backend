import os
import base64
import tempfile

# ==========================================
# 1 CPU CORE OPTIMIZATION (Crucial for VPS)
# Forces AI libraries to use only 1 thread
# ==========================================
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from rembg import remove, new_session
import vtracer

app = FastAPI(title="VectorAI API")

# --- CORS CONFIGURATION ---
# Allow requests ONLY from your Next.js frontend domain
ALLOWED_ORIGINS = [
    "https://rmbg.filipengine.site",
    "http://localhost:3000", # For local testing
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the AI session once when the server starts
print("Loading AI Model...")
session = new_session("u2net")

# --- ADSTERRA ADS CONFIGURATION ---
@app.get("/api/ads")
async def get_ads():
    """Return Adsterra ad codes to the frontend"""
    return {
        "header": [
            """<!-- Paste your Adsterra Header Script here -->"""
        ],
        "footer": [
            """<!-- Paste your Adsterra Footer Script here -->"""
        ]
    }

# --- AI PROCESSING ENDPOINT ---
@app.post("/api/process-image")
async def process_image(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.png'):
        raise HTTPException(status_code=400, detail="Only .png files are supported")

    try:
        input_data = await file.read()

        # 1. PERFECT CUT: Alpha Matting enabled
        bg_removed_data = remove(
            input_data,
            session=session,
            alpha_matting=True,
            alpha_matting_foreground_threshold=240,
            alpha_matting_background_threshold=10,
            alpha_matting_erode_size=5
        )

        # 2. CREATE TEMPORARY FILES
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_png:
            temp_png.write(bg_removed_data)
            temp_png_path = temp_png.name

        temp_svg_path = temp_png_path + ".svg"

        # 3. CLEAN SVG VECTORIZATION
        vtracer.convert_image_to_svg_py(
            temp_png_path,
            temp_svg_path,
            colormode='color',
            hierarchical='stacked',
            mode='spline',
            filter_speckle=10,
            color_precision=8,
            layer_difference=16,
            corner_threshold=60,
            length_threshold=4.0,
            max_iterations=10,
            splice_threshold=45,
            path_precision=3
        )

        # 4. READ RESULTS
        with open(temp_svg_path, "r") as svg_file:
            svg_content = svg_file.read()

        png_base64 = base64.b64encode(bg_removed_data).decode('utf-8')

        # 5. CLEANUP
        os.remove(temp_png_path)
        os.remove(temp_svg_path)

        return {
            "status": "success",
            "png_base64": f"data:image/png;base64,{png_base64}",
            "svg_content": svg_content
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))