// build-brand.mjs — the favicons and the social card, drawn from the traced figures.
//
//   node source/build-brand.mjs
//
// source/check-brand.mjs draws them again and compares them with the files in brand/icons/.
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';

// The card is lettered with the font in this folder, whatever is installed. Set before sharp draws its first text.
const here = fileURLToPath(new URL('./', import.meta.url)), fonts = mkdtempSync(`${tmpdir()}/fonts-`);
writeFileSync(`${fonts}/fonts.conf`, `<fontconfig><dir>${here}</dir><cachedir>${fonts}</cachedir></fontconfig>`);
process.env.FONTCONFIG_FILE = `${fonts}/fonts.conf`;
const { default: sharp } = await import('sharp');

export const brand = fileURLToPath(new URL('../brand/', import.meta.url));
const clear = { r: 0, g: 0, b: 0, alpha: 0 };

/** Every icon by its file name. The tagline is the one in src/hive.mjs of opencharly/docs. */
export async function icons({ tagline = 'The hive coding tool', drawing = (name) => readFileSync(`${brand}drawings/${name}.svg`, 'utf8') } = {}) {
  const svg = (name) => Buffer.from(drawing(name).replaceAll('currentColor', '#2A2627'));
  const made = {};
  for (const size of [16, 32, 48, 180]) {
    // An app icon has no transparency; the small ones keep the head's own shape.
    const icon = size === 180
      ? sharp({ create: { width: 180, height: 180, channels: 4, background: '#FDB515' } })
        .composite([{ input: await sharp(svg('head')).resize(148, 148, { fit: 'contain', background: clear }).png().toBuffer() }])
      : sharp(svg('head')).resize(size, size, { fit: 'contain', background: clear });
    made[`favicon-${size}.png`] = await icon.png().toBuffer();
  }
  const line = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="620" height="60"><text x="0" y="42" font-family="JetBrains Mono" font-size="36" fill="#2A2627">${tagline}</text></svg>`);
  made['social.png'] = await sharp({ create: { width: 1200, height: 630, channels: 3, background: '#FFF9F0' } })
    .composite([
      { input: await sharp(svg('hero')).resize({ height: 540 }).png().toBuffer(), left: 70, top: 45 },
      { input: await sharp(svg('wordmark')).resize({ width: 600 }).png().toBuffer(), left: 540, top: 220 },
      { input: line, left: 548, top: 365 },
    ]).png({ palette: true }).toBuffer();
  return made;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  for (const [file, bytes] of Object.entries(await icons())) writeFileSync(`${brand}icons/${file}`, bytes);
  console.log('Drew four favicons and the social card.');
}
