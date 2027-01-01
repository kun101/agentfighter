// Bundles index.html, the stylesheet and every script into one self-contained offline file: dist/TechFighter.html
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const pkg = JSON.parse(read('package.json'));
let html = read('index.html'), count = 0;

html = html.replace(/<script src="([^"]+)"><\/script>/g, (m, src) => {
  let code = read(src);
  // models and arenas load on demand when hosted; a single file has to carry them, ahead of the renderer that looks for them
  if (src === 'js/three3d.js') { const d = fs.readdirSync(path.join(ROOT, 'js/data')).filter(f => f.endsWith('.js')).sort(); code = d.map(f => read('js/data/' + f)).join('\n') + '\n' + code; console.log(`  + ${d.length} models and arenas`); }
  if (code.includes('</script')) throw new Error(`${src} contains a closing script tag`);
  count++;
  return `<script>/* ${src} */\n${code}\n</script>`;
});
html = html.replace(/<link rel="stylesheet" href="([^"]+)">/, (m, src) => `<style>\n${read(src)}</style>`);
// a single file has nothing to install or fetch
html = html.replace(/<link rel="(manifest|apple-touch-icon)"[^>]*>\n/g, '');
html = html.replace('</title>', `</title>\n<!-- Tech Fighter v${pkg.version}, single-file build -->`);
if (/(src|href)="(?!data:|#)[^"]+"/.test(html.replace(/<script>[\s\S]*?<\/script>/g, ''))) throw new Error('the build still points at an external file');

const out = path.join(ROOT, 'dist', 'TechFighter.html');
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, html);
console.log(`Built ${path.relative(ROOT, out)} (${count} scripts inlined, ${(Buffer.byteLength(html) / 1048576).toFixed(1)} MB)`);
if (Buffer.byteLength(html) > 16 * 1048576) throw new Error('over 16 MB: re-render the arenas smaller');
