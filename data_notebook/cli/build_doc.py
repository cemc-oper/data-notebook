"""Doc build subcommands for the unified data-notebook CLI."""

from __future__ import annotations

import argparse
import logging
import shutil
import subprocess
from pathlib import Path

from data_notebook.config import DocsConfig
from data_notebook.server import run_server

logger = logging.getLogger(__name__)


def find_jupyter_book() -> list[str] | None:
    """Return the jupyter-book CLI command as a list, or None if not found."""
    exe = shutil.which("jupyter-book")
    if exe:
        return [exe]
    return None


def cmd_build(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Build documentation with Jupyter Book v1."""
    if not cfg.source_dir.exists():
        logger.error("Documentation source directory missing: %s", cfg.source_dir)
        return 1

    jb_cmd = find_jupyter_book()
    if jb_cmd is None:
        logger.error("jupyter-book CLI not found; ensure jupyter-book is installed")
        return 1

    if args.clean:
        cmd_clean(cfg, args)

    logger.info("Building Jupyter Book site from %s", cfg.source_dir)
    command = [*jb_cmd, "build", str(cfg.source_dir)]
    if args.all:
        command.append("--all")
    if args.no_execute:
        logger.warning(
            "--no-execute is not supported by Jupyter Book v1; "
            "execution is controlled by docs/_config.yml"
        )
    result = subprocess.run(command, cwd=cfg.root_dir)
    return result.returncode


def cmd_clean(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Remove the build directory and run jupyter-book clean."""
    jb_cmd = find_jupyter_book()
    if jb_cmd is not None:
        logger.info("Running jupyter-book clean %s", cfg.source_dir)
        result = subprocess.run([*jb_cmd, "clean", str(cfg.source_dir)], cwd=cfg.root_dir)
        if result.returncode != 0:
            logger.warning("jupyter-book clean exited with code %d", result.returncode)
    else:
        logger.warning("jupyter-book CLI not found; skipping jupyter-book clean")

    if cfg.build_dir.exists():
        logger.info("Removing %s", cfg.build_dir)
        shutil.rmtree(cfg.build_dir, ignore_errors=True)
        return 0

    logger.info("Build directory already absent: %s", cfg.build_dir)
    return 0


def cmd_serve(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Start a local preview server."""
    directory = args.dir if args.dir else cfg.html_dir
    return run_server(directory=directory, host=args.host, port=args.port)


def cmd_deploy(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Deploy built HTML to a target directory."""
    if not cfg.html_dir.exists():
        logger.error("HTML output missing: %s", cfg.html_dir)
        return 1

    target = args.target
    rsync = shutil.which("rsync")
    if rsync:
        command = [
            rsync,
            "-avz",
            "--delete",
            f"{cfg.html_dir}/",
            str(target),
        ]
        if args.dry_run:
            command.append("--dry-run")
        logger.info("Deploying with rsync: %s", " ".join(command))
        result = subprocess.run(command, cwd=cfg.root_dir)
        return result.returncode

    logger.warning("rsync not found; falling back to shutil.copytree")
    shutil.copytree(
        cfg.html_dir,
        Path(target),
        dirs_exist_ok=True,
    )
    return 0


def register_doc_commands(subparsers: argparse._SubParsersAction) -> None:
    """Register build/clean/serve/deploy subcommands on the given subparsers."""
    build_parser = subparsers.add_parser("build", help="Build the documentation")
    build_parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean the build directory before building",
    )
    build_parser.add_argument(
        "--all",
        action="store_true",
        help="Force rebuild of all pages (jupyter-book --all)",
    )
    build_parser.add_argument(
        "--no-execute",
        action="store_true",
        help="Ignored by Jupyter Book v1; execution is controlled by _config.yml",
    )

    subparsers.add_parser("clean", help="Remove the build directory")

    serve_parser = subparsers.add_parser("serve", help="Start a local preview server")
    serve_parser.add_argument(
        "--dir",
        type=Path,
        help="Directory to serve (default: html_dir from config)",
    )
    serve_parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind to (default: 0.0.0.0)",
    )
    serve_parser.add_argument(
        "--port",
        type=int,
        default=0,
        help="Port to listen on (default: auto-select)",
    )

    deploy_parser = subparsers.add_parser(
        "deploy", help="Deploy built HTML to a target directory"
    )
    deploy_parser.add_argument(
        "target",
        help="rsync destination or local path",
    )
    deploy_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what rsync would do without copying",
    )


def run_doc_command(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Dispatch a doc subcommand. Returns 2 for unknown commands."""
    if args.command == "build":
        return cmd_build(cfg, args)
    if args.command == "clean":
        return cmd_clean(cfg, args)
    if args.command == "serve":
        return cmd_serve(cfg, args)
    if args.command == "deploy":
        return cmd_deploy(cfg, args)
    return 2
