#!/usr/bin/env python3
"""Backward-compatibility wrapper for data_notebook.server.

This file preserves the old usage::

    python tool/run_server.py [DIRECTORY]

New code should use the ``data-notebook serve`` command instead.
"""

import sys

from data_notebook.server import main

if __name__ == "__main__":
    sys.exit(main())
