# test_installation.py
import sys
print(f"Python version: {sys.version}")

try:
    import pandas as pd
    print(f"✅ pandas {pd.__version__}")
except ImportError as e:
    print(f"❌ pandas: {e}")

try:
    import numpy as np
    print(f"✅ numpy {np.__version__}")
except ImportError as e:
    print(f"❌ numpy: {e}")

try:
    import streamlit as st
    print(f"✅ streamlit {st.__version__}")
except ImportError as e:
    print(f"❌ streamlit: {e}")
    