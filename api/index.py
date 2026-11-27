import os
import sys

# Ensure backend directory is in sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
candidates = [
    os.path.join(root_dir, 'backend'),
    os.path.join(current_dir, 'backend'),
    os.path.join(os.getcwd(), 'backend'),
    root_dir,
]

for p in candidates:
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

from app.main import app
