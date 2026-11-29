"""Project Redline: rear-reflector visibility detection for low-light Indian road scenes.

Reconstruction of the 2025 working paper by Mihika Singhania. See docs/AUDIT.md for what is
original, reconstructed, and new.
"""

CLASSES = ["reflector_present", "reflector_absent"]
# The original paper also calls these "safe" and "unsafe".
PAPER_ALIASES = {"reflector_present": "safe", "reflector_absent": "unsafe"}
