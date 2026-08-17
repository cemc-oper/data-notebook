"""Doc build subcommands for the unified data-notebook CLI."""

from __future__ import annotations

import argparse
import logging
import os
import shutil
import signal
import subprocess
from pathlib import Path

from data_notebook.config import DocsConfig
from data_notebook.server import run_server

logger = logging.getLogger(__name__)


def find_book_cli() -> list[str] | None:
    """Return the Jupyter Book (or MyST) CLI command as a list, or None if not found."""
    for name in ("jupyter-book", "myst"):
        exe = shutil.which(name)
        if exe:
            return [exe]
    return None


def _cleanup_orphan_jupyter_servers(source_dir: Path) -> int:
    """Kill jupyter_server processes left running by the book CLI.

    Jupyter Book / MyST spawns ``python -m jupyter_server`` to execute
    notebooks but does not shut it down on exit; the server is orphaned to
    init and keeps listening on a port. Only match the exact invocation the
    book CLI uses (``-m jupyter_server`` + root_dir under the project source
    dir + ``--ServerApp.port_retries``) so a user's own Jupyter server is
    never touched. Returns the number of processes killed.
    """
    if not source_dir.exists():
        return 0
    try:
        out = subprocess.run(
            ["ps", "-eo", "pid=,args="],
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return 0

    root = source_dir.as_posix()
    killed = 0
    for line in out.splitlines():
        if (
            "jupyter_server" not in line
            or "--ServerApp.root_dir" not in line
            or "--ServerApp.port_retries" not in line
            or root not in line
        ):
            continue
        try:
            pid = int(line.split()[0])
        except (ValueError, IndexError):
            continue
        try:
            os.kill(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            continue
        killed += 1
        logger.info("Killed orphaned jupyter_server (pid %d) left by the book build", pid)
    if killed:
        logger.info("Cleaned up %d orphaned Jupyter server(s)", killed)
    return killed


def cmd_build(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Build documentation with Jupyter Book v2 (MyST)."""
    if not cfg.source_dir.exists():
        logger.error("Documentation source directory missing: %s", cfg.source_dir)
        return 1

    book_cmd = find_book_cli()
    if book_cmd is None:
        logger.error("Jupyter Book / MyST CLI not found; ensure jupyter-book is installed")
        return 1

    if args.clean:
        cmd_clean(cfg, args)

    if args.all and not args.clean:
        # Force re-execution of all notebooks by clearing the execution cache
        # (--clean above already clears it).
        logger.info("Clearing MyST execution cache (--all)")
        result = subprocess.run(
            [*book_cmd, "clean", "--execute", "-y"],
            cwd=cfg.source_dir,
        )
        if result.returncode != 0:
            logger.warning("myst clean --execute exited with code %d", result.returncode)

    logger.info("Building MyST site from %s", cfg.source_dir)
    command = [*book_cmd, "build", "--html"]
    if not args.no_execute:
        command.append("--execute")
        command.extend(["--execute-parallel", str(args.execute_parallel)])
    result = subprocess.run(command, cwd=cfg.source_dir)
    # The book CLI (mystmd) leaves its python jupyter_server running after
    # execution; reclaim it so builds don't accumulate orphaned servers.
    _cleanup_orphan_jupyter_servers(cfg.source_dir)
    return result.returncode


def cmd_start(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Start the Jupyter Book (MySTMD) live preview server."""
    if not cfg.source_dir.exists():
        logger.error("Documentation source directory missing: %s", cfg.source_dir)
        return 1

    book_cmd = find_book_cli()
    if book_cmd is None:
        logger.error("Jupyter Book / MyST CLI not found; ensure jupyter-book is installed")
        return 1

    logger.info("Starting MyST dev server from %s", cfg.source_dir)
    result = subprocess.run([*book_cmd, "start"], cwd=cfg.source_dir)
    return result.returncode


def cmd_clean(cfg: DocsConfig, args: argparse.Namespace) -> int:
    """Remove the build directory and, when available, run myst clean."""
    book_cmd = find_book_cli()
    if book_cmd is not None:
        logger.info("Running Jupyter Book clean in %s", cfg.source_dir)
        result = subprocess.run([*book_cmd, "clean", "--all", "-y"], cwd=cfg.source_dir)
        if result.returncode != 0:
            logger.warning("Jupyter Book clean exited with code %d", result.returncode)
    else:
        logger.warning("Jupyter Book / MyST CLI not found; skipping clean")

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
    """Register build/start/clean/serve/deploy subcommands on the given subparsers."""
    build_parser = subparsers.add_parser("build", help="Build the documentation")
    build_parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean the build directory before building",
    )
    build_parser.add_argument(
        "--all",
        action="store_true",
        help="Force re-execution of all notebooks (clears the MyST execution cache)",
    )
    build_parser.add_argument(
        "--no-execute",
        action="store_true",
        help="Skip executing notebooks (use existing outputs)",
    )
    build_parser.add_argument(
        "--execute-parallel",
        type=int,
        default=1,
        metavar="N",
        help="Maximum number of notebooks to execute in parallel (default: 1)",
    )

    subparsers.add_parser("clean", help="Remove the build directory")

    subparsers.add_parser(
        "start", help="Start the Jupyter Book (MySTMD) live preview server"
    )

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
    if args.command == "start":
        return cmd_start(cfg, args)
    if args.command == "clean":
        return cmd_clean(cfg, args)
    if args.command == "serve":
        return cmd_serve(cfg, args)
    if args.command == "deploy":
        return cmd_deploy(cfg, args)
    return 2
