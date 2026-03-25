import os
import base64
import tempfile

# ==========================================
# 1 CPU CORE OPTIMIZATION
# These environment variables force ONNX, NumPy, and SciPy 
# to only use 1 CPU thread to save server resources.
# ==========================================
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

from rembg import remove, new_session
import vtracer

# Initialize the AI session once in memory
session = new_session("u2net")

def process_image_to_vector(input_bytes):
    # 1. PERFECT CUT: Alpha Matting enabled
    # This prevents jagged edges, especially on white backgrounds or fine details.
    bg_removed_data = remove(
        input_bytes,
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
    # Tweaked parameters (filter_speckle, color_precision) for cleaner vector lines
    vtracer.convert_image_to_svg_py(
        temp_png_path,
        temp_svg_path,
        colormode='color',
        hierarchical='stacked',
        mode='spline',
        filter_speckle=10,     # Removes tiny noise/artifacts
        color_precision=8,     # Smoother color grouping
        layer_difference=16,
        corner_threshold=60,
        length_threshold=4.0,
        max_iterations=10,
        splice_threshold=45,
        path_precision=3
    )

    # 4. READ RESULTS AND CLEANUP
    with open(temp_svg_path, "r") as svg_file:
        svg_content = svg_file.read()

    png_base64 = base64.b64encode(bg_removed_data).decode('utf-8')

    os.remove(temp_png_path)
    os.remove(temp_svg_path)

    return png_base64, svg_content