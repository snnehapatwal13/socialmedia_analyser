import os
import subprocess
import sys

import pandas as pd

_SAMPLE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample.csv")
_GEN_SCRIPT  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "generate_sample.py")


def load_sample() -> pd.DataFrame:
    if not os.path.exists(_SAMPLE_PATH):
        subprocess.run([sys.executable, _GEN_SCRIPT], check=True)
    return pd.read_csv(_SAMPLE_PATH)


def load_csv(file) -> pd.DataFrame:
    return pd.read_csv(file)
