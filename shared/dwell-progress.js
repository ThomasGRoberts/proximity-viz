// Count qualifying time only from the beginning of the active playback window.
export function dwellElapsed(intervals, startMs, currentMs) {
  if (!Number.isFinite(startMs) || !Number.isFinite(currentMs)) return 0;
  return (intervals || []).reduce((total, interval) => {
    const start = Math.max(startMs, interval.start);
    const end = Math.min(currentMs, interval.end);
    return total + Math.max(0, end - start);
  }, 0);
}
