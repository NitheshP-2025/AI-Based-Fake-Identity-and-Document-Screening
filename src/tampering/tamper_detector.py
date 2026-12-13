"""Combines all tampering signals into a single ModuleResult."""
from src.models import ModuleResult, Finding
from src.ocr.preprocess import load_image
from src.tampering.ela import error_level_analysis
from src.tampering.metadata_check import inspect_metadata
from src.tampering.copy_move import detect_copy_move
from src.tampering.noise_analysis import noise_inconsistency

SIGNAL_WEIGHTS = {"ela": 0.35, "metadata": 0.25, "copy_move": 0.20, "noise": 0.20}


def detect_tampering(image_path) -> ModuleResult:
    result = ModuleResult(module="tampering")
    img = load_image(image_path)

    ela = error_level_analysis(image_path)
    meta = inspect_metadata(image_path)
    cm = detect_copy_move(img)
    noise = noise_inconsistency(img)

    signals = {
        "ela": ela["suspicion"],
        "metadata": meta["suspicion"],
        "copy_move": cm["suspicion"],
        "noise": noise["suspicion"],
    }
    details = {
        "ela": f"p99={ela['ela_p99']}, mean={ela['ela_mean']}",
        "metadata": f"software={meta['software'] or 'n/a'}, flagged={meta['flagged_software']}",
        "copy_move": f"{cm['matches']} suspicious keypoint matches",
        "noise": f"log-variance spread={noise['log_var_std']}",
    }
    for name, value in signals.items():
        result.findings.append(Finding("tampering", f"{name}_check", value < 0.5,
                                       "high" if value >= 0.8 else "medium", details[name]))
    result.suspicion = sum(SIGNAL_WEIGHTS[k] * v for k, v in signals.items())
    result.suspicion = max(result.suspicion, max(signals.values()) * 0.6)
    result.extra = {"signals": {k: round(v, 3) for k, v in signals.items()}, "metadata": meta}
    return result
