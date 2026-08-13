"""Unified data-notebook CLI: documentation build and local data management."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from data_notebook.cli.build_doc import register_doc_commands, run_doc_command
from data_notebook.config import ProjectError, load_config
from data_notebook.data import (
    SYSTEMS,
    DataError,
    download_dataset,
    get_data_root,
    list_datasets,
)

logger = logging.getLogger(__name__)


def setup_logging(verbose: int) -> None:
    """Configure logging level from verbosity flags."""
    level = logging.WARNING
    if verbose >= 2:
        level = logging.DEBUG
    elif verbose >= 1:
        level = logging.INFO
    logging.basicConfig(
        level=level,
        format="[%(levelname)s] %(message)s",
    )


def cmd_data_download(args: argparse.Namespace) -> int:
    """Download a system's dataset from CMADAAS into the local data dir."""
    try:
        target_path = download_dataset(
            args.system,
            start_time=args.start_time,
            forecast_time=args.forecast_time,
            storage_base=args.storage_base,
            data_class=args.data_class,
            force=args.force,
            member=args.member,
        )
    except DataError as exc:
        logger.error("%s", exc)
        return 1
    print(target_path)
    return 0


def cmd_data_list(args: argparse.Namespace) -> int:
    """List local datasets with a metadata.yaml."""
    data_root = get_data_root()
    datasets = list_datasets(data_root)
    print(f"数据根目录: {data_root}")
    if not datasets:
        print("（暂无数据，请使用 data-notebook data download <system> 下载）")
        return 0
    for system, metadata in datasets.items():
        query = metadata.get("query", {})
        member = query.get("member")
        member_text = f"  成员: {member}" if member is not None else ""
        print(f"\n[{system}] {metadata.get('description', '')}")
        print(
            f"  起报时次: {query.get('start_time', '-')}"
            f"  预报时效: {query.get('forecast_time', '-')}"
            f"{member_text}"
            f"  下载时间: {metadata.get('downloaded_at', '-')}"
        )
        for entry in metadata.get("files", []):
            size = entry.get("size", 0)
            print(f"  文件: {entry.get('path')} ({size / 1024**3:.2f} GiB)")
    return 0


def register_data_commands(subparsers: argparse._SubParsersAction) -> None:
    """Register the ``data`` subcommand group."""
    data_parser = subparsers.add_parser(
        "data", help="Manage local datasets (download/list)"
    )
    data_parser.set_defaults(command="data")
    data_subparsers = data_parser.add_subparsers(dest="data_command", required=True)

    download_parser = data_subparsers.add_parser(
        "download", help="Download a system's dataset from CMADAAS"
    )
    download_parser.add_argument(
        "system",
        choices=sorted(SYSTEMS),
        help="System identifier (data/<system> directory name)",
    )
    download_parser.add_argument(
        "--start-time",
        help="Start time in YYYYMMDDHH (default: current UTC day minus 2 days)",
    )
    download_parser.add_argument(
        "--forecast-time",
        default="24h",
        help="Forecast time such as 24h (default: 24h)",
    )
    download_parser.add_argument(
        "--storage-base",
        default="/CMADAAS",
        help="CMADAAS storage base directory (default: /CMADAAS)",
    )
    download_parser.add_argument(
        "--data-class",
        default="cmadaas",
        help="reki data class (default: cmadaas)",
    )
    download_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing local file",
    )
    download_parser.add_argument(
        "--member",
        type=int,
        help="Ensemble member number for EPS systems (default: 1 for CMA-GEPS/CMA-REPS)",
    )

    data_subparsers.add_parser("list", help="List local datasets")


def build_parser() -> argparse.ArgumentParser:
    """Build the argparse parser."""
    parser = argparse.ArgumentParser(
        prog="data-notebook",
        description="Build documentation and manage local datasets for data-notebook.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        help="Project root directory (default: auto-discover pyproject.toml)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="Increase verbosity (-v for INFO, -vv for DEBUG)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    register_doc_commands(subparsers)
    register_data_commands(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    setup_logging(args.verbose)

    if args.command == "data":
        if args.data_command == "download":
            return cmd_data_download(args)
        if args.data_command == "list":
            return cmd_data_list(args)
        return 2

    try:
        cfg = load_config(args.root)
    except ProjectError as exc:
        logger.error("%s", exc)
        return 1
    return run_doc_command(cfg, args)


if __name__ == "__main__":
    sys.exit(main())
