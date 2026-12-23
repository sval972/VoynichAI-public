from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E896_common import write,now
write('data/metadata/E1067_allowance_observation.json',dict(utc=now(),source='get_usage_limits tool observed at E1067 closure',used_percent=44,remaining_percent=56,window_minutes=10080,resets_at=1793293828,human_target_remaining_percent=1,reset_redeemed=False,goal_active=True))
print('E1067 account observation retained:56%remaining, targetabout1%, no reset.')
