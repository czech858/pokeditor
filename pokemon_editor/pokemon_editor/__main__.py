"""Command line entry point: ``python -m pokemon_editor``."""

from __future__ import annotations

import argparse
import os
import sys
import webbrowser
from pathlib import Path

from .project import Project, ProjectError
from .server import make_server


def find_project(start: Path) -> Path | None:
    candidates = []
    for base in [start, *start.parents]:
        candidates += [base / "pokeemerald-master", base / "pokeemerald", base]
    for c in candidates:
        if (c / "include" / "constants" / "species.h").is_file():
            return c.resolve()
    return None


def main(argv: list[str] | None = None) -> int:
    if sys.version_info < (3, 10):
        print("error: Python 3.10 or newer is required", file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(
        prog="pokemon_editor",
        description="Browser-based Pokémon editor for pokeemerald decomp projects.")
    ap.add_argument("--project", "-p", help="path to the pokeemerald checkout")
    ap.add_argument("--host", default="127.0.0.1",
                    help="bind address (use 0.0.0.0 to allow other devices)")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--open", action="store_true", help="open the browser")
    ap.add_argument("--verbose", action="store_true", help="log HTTP requests")
    ap.add_argument("--check-deps", action="store_true",
                    help="print the dependency report and exit")
    ap.add_argument("--install-deps", action="store_true",
                    help="install missing build/emulator dependencies")
    ap.add_argument("--skip-deps", action="store_true",
                    help="do not check dependencies at startup")
    args = ap.parse_args(argv)

    if args.project:
        root = Path(args.project).expanduser()
    else:
        root = find_project(Path.cwd())
        if root is None:
            print("error: could not find a pokeemerald checkout; use --project", file=sys.stderr)
            return 2
    try:
        project = Project(root)
    except ProjectError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if not args.skip_deps:
        from .deps import check_dependencies, detect_package_manager, format_report
        if args.check_deps:
            deps = check_dependencies(project)
            print(format_report(deps, detect_package_manager()))
            return 0 if all(d.ok for d in deps if d.required) else 1
        if args.install_deps:
            from .deps import install_dependencies
            install_dependencies(project)
        else:
            from .deps import maybe_install
            maybe_install(project, prompt=True)

    server = make_server(project, args.host, args.port, verbose=args.verbose)
    url = f"http://{'127.0.0.1' if args.host in ('0.0.0.0', '::') else args.host}:{args.port}/"
    print(f"PokéEditor serving {project.root}")
    print(f"  {url}   (Ctrl+C to stop)")
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopping")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
