"""Project Redline: rear-reflector visibility detection for low-light Indian road scenes.

Builds on the 2025 working paper by Mihika Singhania. See docs/ORIGINAL_MODEL.md.
"""

CLASSES = ["reflector_present", "reflector_absent"]
# The original paper also calls these "safe" and "unsafe".
PAPER_ALIASES = {"reflector_present": "safe", "reflector_absent": "unsafe"}
