"""Owner's short-video duration policy, based on measured media, not word count."""
import math
import subprocess

from studio_lib.short_format import SECONDS as _S
MIN_SECONDS, MAX_SECONDS = _S   # 2026-12-09: was 40-70; the channel's data favours about 30-35 s


def require_duration(seconds):
    value = float(seconds)
    if not math.isfinite(value) or not MIN_SECONDS <= value <= MAX_SECONDS:
        raise ValueError('Short video must be %d-%d seconds; measured %.3f seconds. Repair narration and actions, never pad with silence.' % (MIN_SECONDS, MAX_SECONDS, value))
    return value


def require_video_duration(path):
    result = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', str(path)], capture_output=True, text=True, check=True)
    return require_duration(result.stdout.strip())
