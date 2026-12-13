"""Command-line entry point.

Examples:
  python main.py --document data/samples/passport.jpg --selfie data/samples/selfie.jpg
  python main.py --mrz "P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<" "L898902C36UTO7408122F1204159ZE184226B<<<<<10"
"""
import argparse
import json

from src.database import db
from src.pipeline import ScreeningPipeline
from src.validation.passport_validator import validate_passport_mrz


def main():
    parser = argparse.ArgumentParser(description="AI-Based Fake Identity & Document Screening System")
    parser.add_argument("--document", help="Path to document image")
    parser.add_argument("--selfie", help="Path to selfie image (optional)")
    parser.add_argument("--mrz", nargs=2, metavar=("LINE1", "LINE2"), help="Validate MRZ text directly")
    parser.add_argument("--save", action="store_true", help="Save report to the SQLite database")
    args = parser.parse_args()

    if args.mrz:
        print(json.dumps(validate_passport_mrz(*args.mrz).to_dict(), indent=2))
        return
    if not args.document:
        parser.error("provide --document or --mrz")

    report = ScreeningPipeline().screen(args.document, args.selfie)
    if args.save:
        report["id"] = db.save_report(report)
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
