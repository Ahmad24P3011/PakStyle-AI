"""PakStyle-AI entry point — launches the Streamlit UI."""

import subprocess
import sys
from pathlib import Path


def main() -> None:
    """Launch the Streamlit application."""
    app_path = Path(__file__).parent / "ui" / "app.py"
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(app_path), "--server.headless", "true"],
        check=True,
    )


if __name__ == "__main__":
    main()
