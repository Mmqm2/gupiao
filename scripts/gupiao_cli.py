"""PyInstaller entrypoint for the gupiao CLI."""

from gupiao.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
