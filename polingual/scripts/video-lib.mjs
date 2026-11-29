export const VIDEO_LANGS = ["en", "es", "fr", "de", "pt", "it", "ja"];

export function toSeconds(stamp) {
  if (typeof stamp === "number") return stamp;
  const parts = String(stamp).split(":").map(Number);
  if (parts.some((n) => Number.isNaN(n))) throw new Error(`bad timestamp ${stamp}`);
  return Math.round(parts.reduce((acc, n) => acc * 60 + n, 0) * 1000) / 1000;
}

export function cuesFrom(chunks, sourceLang) {
  return chunks
    .map((c) => ({ start: toSeconds(c.start), end: toSeconds(c.end), text: { [sourceLang]: String(c.text ?? "").trim() } }))
    .filter((c) => c.text[sourceLang] && c.end > c.start);
}

export function parseVtt(text) {
  const cues = [];
  for (const block of String(text).replace(/\r/g, "").split(/\n{2,}/)) {
    const lines = block.split("\n");
    const at = lines.findIndex((l) => l.includes("-->"));
    if (at < 0) continue;
    const [a, b] = lines[at].split("-->").map((s) => s.trim().split(/\s+/)[0].replace(",", "."));
    const body = lines.slice(at + 1).join(" ").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
    if (body) cues.push({ start: toSeconds(a), end: toSeconds(b), text: body });
  }
  return cues;
}

export function hasHumanTrack(meta, lang) {
  return Object.keys(meta?.subtitles ?? {}).some((k) => k === lang || k.startsWith(`${lang}-`));
}

export function alignTrack(cues, lang, track) {
  return cues.map((c) => {
    const text = track
      .filter((t) => (t.start + t.end) / 2 >= c.start && (t.start + t.end) / 2 < c.end)
      .map((t) => t.text)
      .join(" ")
      .trim();
    return text ? { ...c, text: { ...c.text, [lang]: text } } : c;
  });
}

export function isCreativeCommons(meta) {
  return /creative commons/i.test(String(meta?.license ?? ""));
}

export function buildVideo({ meta, cues, sourceLang, langs }) {
  const have = langs.filter((l) => cues.every((c) => c.text[l]));
  return {
    id: meta.id,
    title: meta.title,
    channel: meta.channel ?? meta.uploader ?? "",
    duration: Math.round(Number(meta.duration) || (cues.at(-1)?.end ?? 0)),
    source_lang: sourceLang,
    license: meta.license ?? "",
    source_url: meta.webpage_url ?? `https://www.youtube.com/watch?v=${meta.id}`,
    langs: have,
    cues,
  };
}

export function indexEntry(video, thumb) {
  return { id: video.id, title: video.title, channel: video.channel, duration: video.duration, langs: video.langs, thumb, license: video.license, source_url: video.source_url };
}

export function validateVideo(v) {
  const errors = [];
  for (const k of ["id", "title", "channel", "duration", "source_lang", "license", "source_url", "langs", "cues"]) if (!(k in v)) errors.push(`missing ${k}`);
  if (!isCreativeCommons(v)) errors.push("license is not Creative Commons");
  if (!/^https:\/\/(www\.)?youtube\.com\//.test(String(v.source_url ?? ""))) errors.push("missing source_url");
  if (!Array.isArray(v.cues) || v.cues.length === 0) errors.push("no cues");
  else
    v.cues.forEach((c, i) => {
      if (!(c.end > c.start)) errors.push(`cue ${i} has end before start`);
      if (i > 0 && c.start < v.cues[i - 1].start) errors.push(`cue ${i} out of order`);
      for (const l of v.langs ?? []) if (!c.text?.[l]) errors.push(`cue ${i} missing ${l}`);
    });
  return errors;
}
