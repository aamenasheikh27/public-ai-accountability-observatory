"""Command-line entry point for the local AIA dataset workflow."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .extract_metadata import extract_candidates
from .inventory import inventory_sources, validate_manifest
from .prepare_mysql import prepare_mysql
from .promote_verified import promote
from .validate_dataset import validate_staging


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aia-dataset")
    subparsers = parser.add_subparsers(dest="command", required=True)

    inventory = subparsers.add_parser("inventory")
    inventory.add_argument("--raw-dir", type=Path, default=Path("data/raw/aia_reports"))
    inventory.add_argument("--manifest", type=Path, default=Path("data/staging/source_manifest.csv"))

    manifest = subparsers.add_parser("validate-manifest")
    manifest.add_argument("--raw-dir", type=Path, default=Path("data/raw/aia_reports"))
    manifest.add_argument("--manifest", type=Path, default=Path("data/staging/source_manifest.csv"))

    extract = subparsers.add_parser("extract-metadata")
    extract.add_argument("--raw-dir", type=Path, default=Path("data/raw/aia_reports"))
    extract.add_argument("--manifest", type=Path, default=Path("data/staging/source_manifest.csv"))
    extract.add_argument("--staging-dir", type=Path, default=Path("data/staging"))

    validate = subparsers.add_parser("validate")
    validate.add_argument("--raw-dir", type=Path, default=Path("data/raw/aia_reports"))
    validate.add_argument("--staging-dir", type=Path, default=Path("data/staging"))
    validate.add_argument("--verified-dir", type=Path)
    validate.add_argument("--require-verified", action="store_true")

    promotion = subparsers.add_parser("promote")
    promotion.add_argument("--raw-dir", type=Path, default=Path("data/raw/aia_reports"))
    promotion.add_argument("--staging-dir", type=Path, default=Path("data/staging"))
    promotion.add_argument("--verified-dir", type=Path, default=Path("data/verified"))

    prepare = subparsers.add_parser("prepare-mysql")
    prepare.add_argument("--release-dir", type=Path, required=True)

    importer = subparsers.add_parser("import-mysql")
    importer.add_argument("--verified-dir", type=Path, default=Path("data/verified"))
    importer.add_argument("--release", required=True)
    importer.add_argument("--imported-by", required=True)
    importer.add_argument("--transactional", action="store_true", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "inventory":
            rows = inventory_sources(args.raw_dir, args.manifest)
            print(f"Inventoried {len(rows)} raw source files; originals were not modified.")
            return 0
        if args.command == "validate-manifest":
            errors = validate_manifest(args.raw_dir, args.manifest)
            if errors:
                print("\n".join(errors), file=sys.stderr)
                return 1
            print("Source manifest matches the raw corpus and hashes.")
            return 0
        if args.command == "extract-metadata":
            rows = extract_candidates(args.manifest, args.raw_dir, args.staging_dir)
            print(f"Wrote {len(rows)} literal metadata candidates for human verification.")
            return 0
        if args.command == "validate":
            directory = args.verified_dir or args.staging_dir
            errors = validate_staging(
                directory,
                args.raw_dir,
                require_verified=args.require_verified or args.verified_dir is not None,
            )
            if errors:
                print("\n".join(errors), file=sys.stderr)
                return 1
            if args.require_verified or args.verified_dir is not None:
                print(f"Verified release validation passed for {directory}.")
            else:
                print(
                    f"Staging validation passed for {directory}; this does not certify "
                    "dataset completeness or eligibility for promotion/import."
                )
            return 0
        if args.command == "promote":
            release_path = promote(args.staging_dir, args.raw_dir, args.verified_dir)
            print(f"Created immutable verified release: {release_path}")
            return 0
        if args.command == "prepare-mysql":
            records_path, report_path = prepare_mysql(args.release_dir)
            print(f"Prepared verified MySQL projection: {records_path}")
            print(f"Preparation report: {report_path}")
            return 0
        if args.command == "import-mysql":
            from .import_mysql import import_release

            release_path = args.verified_dir / "releases" / args.release
            affected = import_release(
                release_path,
                expected_release_id=args.release,
                imported_by=args.imported_by,
            )
            print(f"Imported verified release {args.release} transactionally; affected IDs: {affected}")
            return 0
    except (OSError, ValueError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
