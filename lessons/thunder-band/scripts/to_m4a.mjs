// Turn the wav files that `egatari tts` wrote into AAC (m4a) for the repository, keeping the cast timing.
// The build measures the open-mouth intervals (cast §2.3 `mouth`) only from WAV, so this script measures them
// from each wav with Studio's own code, and writes {sha256 of the m4a, turns, mouth} into audio/manifest.json,
// as the producer of the audio does (format extension cast §2.3).
//   node scripts/to_m4a.mjs <Studio folder>        (run from the lesson folder; needs ffmpeg)
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const studio = path.resolve(process.argv[2] || '.');
const { mouthFromWav, timingRecord } = await import(pathToFileURL(path.join(studio, 'kit/core/cast-timing.mjs')).href);
const dir = 'audio';
const mf = JSON.parse(fs.readFileSync(path.join(dir, 'manifest.json'), 'utf8'));
for (const [key, s] of Object.entries(mf.segments)) {
  if (!s.file.endsWith('.wav')) continue;
  const wav = path.join(dir, s.file);
  const m4a = wav.replace(/\.wav$/, '.m4a');
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '64k', '-ac', '1', '-map_metadata', '-1', m4a]);
  const sha256 = crypto.createHash('sha256').update(fs.readFileSync(m4a)).digest('hex');
  const mouth = mouthFromWav(fs.readFileSync(wav));
  s.timing = timingRecord({ sha256, turns: s.timing?.turns || null, mouth });
  s.file = path.basename(m4a);
  fs.rmSync(wav);
  console.log(key, s.file, (mouth || []).length, 'mouth intervals');
}
// drop files no segment refers to (earlier takes)
const keep = new Set(Object.values(mf.segments).flatMap((s) => [s.file, s.file.replace(/\.\w+$/, '.json')]));
for (const f of fs.readdirSync(dir)) if (f !== 'manifest.json' && !keep.has(f)) fs.rmSync(path.join(dir, f));
fs.writeFileSync(path.join(dir, 'manifest.json'), JSON.stringify(mf, null, 1) + '\n');
