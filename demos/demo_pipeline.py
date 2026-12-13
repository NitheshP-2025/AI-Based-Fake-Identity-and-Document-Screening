"""Demo: run the full pipeline on a document image (and optional selfie)."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pipeline import ScreeningPipeline

if len(sys.argv) < 2:
    print("Usage: python demos/demo_pipeline.py <document_image> [selfie_image]")
    sys.exit(1)

report = ScreeningPipeline().screen(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
print(json.dumps(report["risk"], indent=2))
