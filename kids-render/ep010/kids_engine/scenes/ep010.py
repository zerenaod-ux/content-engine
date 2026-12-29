"""Geary Town ep010: Hop, Hop, Hop! Count to Three with Dot (2026-12-29). Built by the scene compiler:
the picture comes from ep010.stage.json (a few stage words per beat) and the prop library, not from hand-written 3D code.
PUBLIC once sent to the render: no key, email, name or computer path in here."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geary_compile  # noqa: E402

geary_compile.run(__file__)
