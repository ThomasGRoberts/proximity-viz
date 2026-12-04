const formatter = new Intl.DateTimeFormat("en-US", {
  timeZone: "UTC", month: "short", day: "numeric", year: "numeric",
  hour: "2-digit", minute: "2-digit", hourCycle: "h23",
});

export function formatEpisodeTime(ms) {
  const parts = Object.fromEntries(formatter.formatToParts(new Date(ms)).map(part => [part.type, part.value]));
  return `${parts.month}. ${parts.day}, ${parts.year} at ${parts.hour}:${parts.minute}`;
}
