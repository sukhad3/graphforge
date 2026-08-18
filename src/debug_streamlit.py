"""
Launcher for debugging a Streamlit app in PyCharm.

PyCharm's debugger can't attach cleanly to `streamlit run` directly because
Streamlit's CLI (click-based) doesn't understand PyCharm's injected debugger
flags. Running Streamlit programmatically through this script avoids that.

Usage in PyCharm:
    1. Create a plain "Python" run/debug configuration (NOT "uv run").
    2. Script path: this file (e.g. debug_streamlit.py)
    3. Interpreter: your project's .venv (uv-managed)
    4. Working directory: project root
    5. Click Debug (bug icon) as normal — breakpoints in app_v2.py will work.
"""

import sys
from streamlit.web import cli as stcli

if __name__ == "__main__":
    sys.argv = ["streamlit", "run", "src/app_v2.py"]
    sys.exit(stcli.main())