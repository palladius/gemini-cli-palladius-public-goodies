/**
 * Antigravity Inline D&D BECMI Character Sheet Viewer Sidecar (v0.1.0)
 * Zero-NPM-dependency Node.js server supporting both Antigravity `sidecar_sdk`
 * (Aux Pane) and local standalone preview (`node main.mjs examples/raistlin.character.json`).
 */
import { existsSync, readFileSync, watchFile } from 'node:fs';
import { createServer } from 'node:http';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

try {
  watchFile(fileURLToPath(import.meta.url), { interval: 1000 }, () => {
    console.log('[dnd-character-viewer] main.mjs updated — exiting for auto-restart...');
    process.exit(0);
  });
} catch {
  // ignore
}

const IS_SIDECAR_ENV = Boolean(
  process.env.ANTIGRAVITY_LS_ADDRESS &&
  process.env.ANTIGRAVITY_CSRF_TOKEN &&
  process.env.ANTIGRAVITY_SIDECAR_WEB_PORT
);

const CURRENT_DIR = dirname(fileURLToPath(import.meta.url));
const DEFAULT_SAMPLE = resolve(CURRENT_DIR, '..', 'examples', 'raistlin.character.json');

function becmiModifier(score) {
  const n = Number(score);
  if (Number.isNaN(n)) return '0';
  if (n <= 3) return '-3';
  if (n <= 5) return '-2';
  if (n <= 8) return '-1';
  if (n <= 12) return '0';
  if (n <= 15) return '+1';
  if (n <= 17) return '+2';
  return '+3';
}

function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function loadCharacter(filePath) {
  const target = filePath ? resolve(filePath) : DEFAULT_SAMPLE;
  if (!existsSync(target)) {
    throw new Error(`Character file not found: ${target}`);
  }
  const raw = readFileSync(target, 'utf8');
  return { path: target, filename: basename(target), data: JSON.parse(raw) };
}

function renderSheetHtml(charObj) {
  const d = charObj.data;
  const abilities = d.abilities || {};
  const abilityOrder = [
    ['STR', 'Strength', 'Hit & Damage, Opening Doors'],
    ['INT', 'Intelligence', 'Language(s) & Arcane Lore'],
    ['WIS', 'Wisdom', 'Saving Throws vs. Magic'],
    ['DEX', 'Dexterity', 'Missile Fire & Armor Class'],
    ['CON', 'Constitution', 'Hit Points / Level'],
    ['CHA', 'Charisma', 'Reactions & Party Leadership'],
  ];

  const abilityRows = abilityOrder.map(([key, label, note]) => {
    const val = abilities[key] ?? 10;
    const mod = becmiModifier(val);
    const modCls = mod.startsWith('+') ? 'mod-pos' : mod.startsWith('-') ? 'mod-neg' : 'mod-zero';
    return `
      <div class="stat-row">
        <div class="stat-badge">${esc(key)}</div>
        <div class="stat-num">${esc(val)}</div>
        <div class="stat-mod ${modCls}">${esc(mod)}</div>
        <div class="stat-meta"><strong>${esc(label)}</strong><span>${esc(note)}</span></div>
      </div>`;
  }).join('');

  const saves = Object.entries(d.saving_throws || {}).map(([k, v]) => `
    <div class="save-row"><span class="save-box">${esc(v)}</span><span>${esc(k)}</span></div>
  `).join('');

  const generalSkills = (d.general_skills || []).map((s) => `<li>${esc(s)}</li>`).join('');
  const specialSkills = (d.special_skills || []).map((s) => `<li>${esc(s)}</li>`).join('');

  const equipment = (d.equipment || []);
  const totalEnc = equipment.reduce((acc, e) => acc + (Number(e.enc) || 0), 0);
  const equipRows = equipment.map((e) => `
    <tr><td>${esc(e.item)}</td><td class="num">${esc(e.enc ?? 0)} cn</td></tr>
  `).join('');

  const hpCur = d.hp?.current ?? 10;
  const hpMax = d.hp?.max ?? 10;
  const xp = Number(d.xp ?? 0);
  const nextXp = Number(d.next_level_xp ?? 100000);
  const xpPct = Math.min(100, Math.round((xp / Math.max(1, nextXp)) * 100));

  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>${esc(d.name || 'Character Sheet')} — BECMI Sheet</title>
<style>
  :root {
    --plum: #6d466b;
    --plum-dark: #4c2e4a;
    --paper: #fbf8f1;
    --ink: #1e1b18;
    --muted: #5c534a;
    --border: #3a2d38;
    --gold: #b45309;
    --green: #15803d;
    --red: #b91c1c;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 18px;
    background: var(--plum);
    color: var(--ink);
    font-family: Georgia, 'Times New Roman', serif;
  }
  .sheet {
    max-width: 780px; margin: 0 auto;
    background: var(--paper);
    border: 3px solid var(--border);
    box-shadow: 0 12px 30px rgba(0,0,0,0.35);
    padding: 18px 20px;
  }
  .banner {
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 2.5px solid var(--border);
    padding-bottom: 8px; margin-bottom: 12px;
  }
  .banner h1 {
    margin: 0; font-size: 20px; letter-spacing: 0.6px; text-transform: uppercase;
  }
  .tier-pill {
    font-family: system-ui, sans-serif; font-size: 11px; font-weight: 700;
    background: var(--plum-dark); color: #fff; padding: 4px 10px; border-radius: 999px;
    letter-spacing: 0.5px; text-transform: uppercase;
  }
  .id-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 6px 18px;
    border-bottom: 2px solid var(--border); padding-bottom: 10px; margin-bottom: 12px;
    font-size: 13px;
  }
  .id-field { display: flex; gap: 6px; border-bottom: 1px dotted #9e9185; padding: 2px 0; }
  .id-field label { font-weight: 700; color: var(--muted); min-width: 112px; }
  .mid-grid {
    display: grid; grid-template-columns: 1.55fr 1fr; gap: 14px;
    margin-bottom: 14px;
  }
  .box {
    border: 1.8px solid var(--border); padding: 10px 12px; background: #fffdf8;
  }
  .box h2 {
    margin: 0 0 8px 0; font-size: 13px; text-transform: uppercase; letter-spacing: 0.8px;
    border-bottom: 1px solid #d6cbbd; padding-bottom: 4px; color: var(--plum-dark);
  }
  .stat-row {
    display: grid; grid-template-columns: 44px 42px 38px 1fr; align-items: center;
    gap: 8px; padding: 4px 0; border-bottom: 1px dashed #e6ddd0;
  }
  .stat-row:last-child { border-bottom: none; }
  .stat-badge {
    font-family: system-ui, sans-serif; font-weight: 800; font-size: 12px;
    background: var(--plum-dark); color: #fff; text-align: center; padding: 3px 0; border-radius: 4px;
  }
  .stat-num {
    font-family: system-ui, sans-serif; font-weight: 900; font-size: 18px;
    text-align: center; border: 1.5px solid var(--border); border-radius: 4px; background: #fff;
  }
  .stat-mod {
    font-family: system-ui, sans-serif; font-weight: 800; font-size: 13px; text-align: center;
  }
  .mod-pos { color: var(--green); }
  .mod-neg { color: var(--red); }
  .mod-zero { color: var(--muted); }
  .stat-meta { display: flex; flex-direction: column; font-size: 12px; line-height: 1.25; }
  .stat-meta span { font-size: 11px; color: var(--muted); }
  .combat-stats {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px;
  }
  .kpi {
    border: 1.5px solid var(--border); padding: 6px; text-align: center; background: var(--paper);
  }
  .kpi .k { font-family: system-ui, sans-serif; font-size: 10px; font-weight: 700; color: var(--muted); text-transform: uppercase; }
  .kpi .v { font-family: system-ui, sans-serif; font-size: 18px; font-weight: 900; color: var(--plum-dark); }
  .xp-bar { height: 8px; background: #e5ddd0; border-radius: 999px; overflow: hidden; margin: 6px 0 4px; }
  .xp-fill { height: 100%; background: var(--gold); width: ${xpPct}%; }
  .xp-label { font-family: system-ui, sans-serif; font-size: 11px; color: var(--muted); margin-bottom: 10px; }
  .save-row { display: flex; align-items: center; gap: 8px; font-size: 12px; margin: 4px 0; }
  .save-box {
    font-family: system-ui, sans-serif; font-weight: 800; width: 26px; height: 22px;
    display: inline-flex; align-items: center; justify-content: center;
    border: 1.5px solid var(--border); background: #fff; font-size: 12px;
  }
  .bottom-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  ul.skills { margin: 0; padding-left: 16px; font-size: 12px; line-height: 1.55; }
  table.equip { width: 100%; border-collapse: collapse; font-size: 12px; }
  table.equip td { padding: 4px 2px; border-bottom: 1px dotted #d6cbbd; }
  table.equip td.num { text-align: right; font-family: system-ui, sans-serif; color: var(--muted); }
  .footer {
    margin-top: 12px; padding-top: 8px; border-top: 1px solid #d6cbbd;
    display: flex; justify-content: space-between; font-family: system-ui, sans-serif;
    font-size: 11px; color: var(--muted);
  }
</style>
</head>
<body>
  <div class="sheet">
    <div class="banner">
      <h1>Dungeons &amp; Dragons &mdash; Character Record Sheet</h1>
      <span class="tier-pill">${esc(d.becmi_tier || 'BECMI')} &middot; Lvl ${esc(d.level ?? 1)}</span>
    </div>
    <div class="id-grid">
      <div class="id-field"><label>Character:</label><span>${esc(d.name)}</span></div>
      <div class="id-field"><label>Class:</label><span>${esc(d.class)}</span></div>
      <div class="id-field"><label>Player:</label><span>${esc(d.player)}</span></div>
      <div class="id-field"><label>Alignment:</label><span>${esc(d.alignment)}</span></div>
      <div class="id-field"><label>Dungeon Master:</label><span>${esc(d.dungeon_master)}</span></div>
      <div class="id-field"><label>Source File:</label><span><code>${esc(charObj.filename)}</code></span></div>
    </div>

    <div class="mid-grid">
      <div class="box">
        <h2>Abilities (BECMI Scores &amp; Adjustments)</h2>
        ${abilityRows}
      </div>
      <div class="box">
        <h2>Combat &amp; Experience</h2>
        <div class="combat-stats">
          <div class="kpi"><div class="k">HP</div><div class="v">${esc(hpCur)}/${esc(hpMax)}</div></div>
          <div class="kpi"><div class="k">AC</div><div class="v">${esc(d.ac ?? 9)}</div></div>
          <div class="kpi"><div class="k">Move</div><div class="v" style="font-size:13px;padding-top:4px">${esc(d.movement_rate || "120'")}</div></div>
        </div>
        <div class="xp-bar"><div class="xp-fill"></div></div>
        <div class="xp-label">XP: ${xp.toLocaleString()} / ${nextXp.toLocaleString()} (${xpPct}%)</div>
        <h2 style="margin-top:10px">Saving Throws</h2>
        ${saves}
      </div>
    </div>

    <div class="bottom-grid">
      <div class="box">
        <h2>General Skills (Always-On: GEMINI.md)</h2>
        <ul class="skills">${generalSkills}</ul>
        <h2 style="margin-top:10px">Special / Class Skills (On-Demand: SKILL.md)</h2>
        <ul class="skills">${specialSkills}</ul>
      </div>
      <div class="box">
        <h2>Equipment Carried</h2>
        <table class="equip">
          <tbody>${equipRows}</tbody>
          <tfoot><tr><td><strong>Total Encumbrance</strong></td><td class="num"><strong>${totalEnc} cn</strong></td></tr></tfoot>
        </table>
      </div>
    </div>

    <div class="footer">
      <span>Antigravity UI Sidecar &middot; antigravity-dnd-character-viewer</span>
      <span>Rendered live from JSON</span>
    </div>
  </div>
</body>
</html>`;
}

class StandaloneApp {
  #pages = new Map();
  page(p, h) { this.#pages.set(p, h); }
  run() {
    const port = Number(process.env.PORT || process.env.ANTIGRAVITY_SIDECAR_WEB_PORT || 0);
    const server = createServer(async (req, res) => {
      const url = new URL(req.url, 'http://127.0.0.1');
      if (req.method === 'GET' && this.#pages.has(url.pathname)) {
        try {
          const out = await this.#pages.get(url.pathname)({ query: Object.fromEntries(url.searchParams.entries()) });
          const body = typeof out === 'string' ? out : out.body;
          res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
          res.end(body);
        } catch (err) {
          res.writeHead(400, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end(`Error: ${err.message}`);
        }
        return;
      }
      res.writeHead(404);
      res.end('Not found');
    });
    return new Promise((resolveServer) => {
      server.listen(port, '127.0.0.1', () => {
        const actualPort = server.address().port;
        const argFile = process.argv[2] ? `?path=${encodeURIComponent(resolve(process.argv[2]))}` : '';
        console.log(`[dnd-character-viewer] listening on http://127.0.0.1:${actualPort}/view.html${argFile}`);
        resolveServer(server);
      });
    });
  }
}

let app;
if (IS_SIDECAR_ENV) {
  const sdk = await import('sidecar_sdk');
  app = new sdk.SidecarApp();
} else {
  app = new StandaloneApp();
}

const handler = (req) => {
  const q = req?.query || {};
  const filePath = q.path || q.file || process.argv[2] || DEFAULT_SAMPLE;
  const charObj = loadCharacter(filePath);
  return renderSheetHtml(charObj);
};

app.page('/view.html', handler);
app.page('/', handler);

await app.run();
