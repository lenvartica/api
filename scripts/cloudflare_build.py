"""Compatibility entrypoint: `python -m scripts.cloudflare_build`."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / 'prepare_worker.py'), run_name='__main__')
