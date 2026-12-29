import os
import subprocess
import sys

from quality import assess_image_quality


def run_pipeline(image_path):

    quality_status, quality_message = assess_image_quality(image_path)

    print(f"Image Quality: {quality_status}", flush=True)
    print(f"Quality Assessment: {quality_message}", flush=True)

    if quality_status != "GRADEABLE":
        print("Screening stopped because the image is not suitable for analysis.")
        return

    print("Image accepted. Running AI screening...", flush=True)

    subprocess.run(
        [sys.executable, "src/report.py", image_path],
        check=True
    )


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python src/pipeline.py <image_path>")
        sys.exit(1)

    image_path = sys.argv[1]

    if not os.path.exists(image_path):
        print(f"Image not found: {image_path}")
        sys.exit(1)

    run_pipeline(image_path)
