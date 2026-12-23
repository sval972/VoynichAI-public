"""Local high-resolution UTC boundary for the tool-envelope recorder."""
from datetime import datetime, timezone
print(datetime.now(timezone.utc).isoformat())
