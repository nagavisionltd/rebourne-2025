/**
 * tools/playthrough.mjs — full campaign autopilot + pacing report.
 *
 * Plays level 1 (lab) → 2 (cyber city) → 3 (bike) → 4 (street + Spire + rooftop)
 * in one headless run and dumps every 150ms snapshot to /tmp/reb_campaign.json.
 * The bot fights real enemies with real inputs, rides the Spire lifts once a
 * floor is clear, and shoots on the bike; only invulnerability is topped up so
 * a pacing read isn't cut short by a death.
 *
 *   node tools/playthrough.mjs
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { ensureServer, openPage, sleep } from "./cdp.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const LEVEL4_ONLY = process.argv.includes("--level4");
const OUT = LEVEL4_ONLY ? "/tmp/reb_level4.json" : "/tmp/reb_campaign.json";
const URL = "http://127.0.0.1:8124/index.html";

const BOT = `
(() => {
  window.__run = { started: performance.now(), samples: [], lastSampleAt: 0 };

  function nearest(maxDy) {
    let best = null, bestD = Infinity;
    for (const e of enemies) {
      if (e.dead || e.dying) continue;
      if (maxDy && Math.abs(e.y - player.y) > maxDy) continue;
      const d = Math.abs(e.x - player.x);
      if (d < bestD) { bestD = d; best = e; }
    }
    if (levelBoss && !levelBoss.dead && !levelBoss.dying) return levelBoss;
    return best;
  }

  function platform() {
    const target = nearest(0);
    if (!target) { keys['arrowright'] = true; return; }
    const dx = target.x - player.x;
    if (Math.abs(dx) > 26) keys[dx > 0 ? 'arrowright' : 'arrowleft'] = true;
    // Only swing inside melee reach; attacking locks movement and a whiff at
    // 150px would otherwise pin the bot in an endless combo loop.
    if (Math.abs(dx) < 100) keys['z'] = true;
  }

  function building() {
    const target = nearest(200);
    if (target) {
      const dx = target.x - player.x;
      if (Math.abs(dx) > 26) keys[dx > 0 ? 'arrowright' : 'arrowleft'] = true;
      if (Math.abs(dx) < 100 && Math.abs(target.y - player.y) < 180) keys['z'] = true;
      return;
    }
    if (level4Lift && level4Lift.active) {
      const lx = level4Lift.x + level4Lift.w / 2;
      if (Math.abs(player.x - lx) > 16) {
        keys[player.x < lx ? 'arrowright' : 'arrowleft'] = true;
      }
      return;
    }
    if (level4Lift && level4Lift.moving) return;
    keys[level4Lift && level4Lift.direction === 'LEFT' ? 'arrowleft' : 'arrowright'] = true;
  }

  window.__bot = setInterval(() => {
    if (!player) return;
    const now = performance.now();
    const t = (now - window.__run.started) / 1000;

    if (gameState === 'playing') {
      player.invulnerable = Math.max(player.invulnerable, 300);
      keys['arrowleft'] = false;
      keys['arrowright'] = false;
      keys['arrowup'] = false;
      keys['arrowdown'] = false;

      if (isBikeLevel()) {
        keys['z'] = true;
      } else if (isBuildingLevel()) {
        building();
      } else {
        platform();
      }
    } else {
      keys['z'] = false;
    }

    if (now - window.__run.lastSampleAt < 150) return;
    window.__run.lastSampleAt = now;
    const boss = levelBoss;
    window.__run.samples.push({
      t: +t.toFixed(2),
      state: gameState,
      level: currentLevel,
      part: (currentLevel === 4 || currentLevel === 5 || currentLevel === 7) ? level4Part : 0,
      levelTime: levelStartedAt ? +((Date.now() - levelStartedAt) / 1000).toFixed(1) : 0,
      floor: isBuildingLevel() ? getLevel4FloorIndex() : 0,
      wave: currentLevel === 1 ? level1WaveIndex
        : currentLevel === 2 ? level2WaveIndex
        : isStreetLevel() ? level4WaveIndex : 0,
      px: Math.round(player.x),
      py: Math.round(player.y),
      hp: Math.round(player.health),
      enemies: enemies.filter(e => !e.dead && !e.dying).length,
      boss: boss ? boss.type : null,
      bossName: boss ? (boss.name || boss.type) : null,
      bossX: boss ? Math.round(boss.x) : null,
      bossHp: boss ? Math.round(boss.health) : null,
      bossDying: boss ? !!boss.dying : false,
      bossDead: boss ? !!boss.dead : false,
      lift: isBuildingLevel() && level4Lift ? {
        id: level4Lift.id, floor: level4Lift.floor, x: Math.round(level4Lift.x),
        direction: level4Lift.direction, active: level4Lift.active,
        moving: level4Lift.moving, phase: level4Lift.phase,
        doors: +level4Lift.doorProgress.toFixed(2)
      } : null,
      cameraX: Math.round(cameraX),
      ground: currentGroundLevel
    });
  }, 80);
})();
`;

function summarize(run) {
  const samples = run.samples;
  const byLevel = new Map();
  for (const s of samples) {
    const key = `${s.level}.${s.part}`;
    if (!byLevel.has(key)) byLevel.set(key, []);
    byLevel.get(key).push(s);
  }

  console.log("\n== CAMPAIGN PACING ==");
  for (const [key, rows] of byLevel) {
    const playing = rows.filter(r => r.state === 'playing');
    if (!playing.length) continue;
    const first = playing[0];
    const last = playing[playing.length - 1];
    const duration = last.levelTime;
    const maxWave = Math.max(...rows.map(r => r.wave || 0));
    const bosses = [];
    let prevBoss = null;
    for (const r of rows) {
      if (r.boss && r.boss !== prevBoss) {
        bosses.push(`${r.bossName}@x=${r.bossX} dist=${Math.abs(r.bossX - r.px)} t=${r.levelTime}s`);
      }
      prevBoss = r.boss;
    }

    // Downtime: playing, no live enemies, no boss.
    let longest = 0, current = 0, totalEmpty = 0;
    for (let i = 1; i < playing.length; i++) {
      const dt = playing[i].levelTime - playing[i - 1].levelTime;
      const empty = playing[i].enemies === 0 && !playing[i].boss;
      if (empty) {
        current += dt;
        totalEmpty += dt;
        longest = Math.max(longest, current);
      } else {
        current = 0;
      }
    }
    console.log(`\nLevel ${key}: ${duration}s played, wave index ${maxWave}`);
    console.log(`  bosses: ${bosses.join(' | ') || 'none'}`);
    console.log(`  empty-ground time: ${totalEmpty.toFixed(1)}s total, ${longest.toFixed(1)}s longest`);
    console.log(`  boss end: ${last.boss ? last.bossName + ' hp ' + last.bossHp : 'cleared'} state=${last.state}`);
  }

  const liftRoutes = [];
  const liftPhases = new Set();
  let lastLiftId = null;
  for (const sample of samples) {
    if (!sample.lift) continue;
    liftPhases.add(sample.lift.phase);
    if (sample.lift.phase === 'closing' && sample.lift.id !== lastLiftId) {
      liftRoutes.push(`F${sample.lift.floor} ${sample.lift.direction} @x${sample.lift.x}`);
      lastLiftId = sample.lift.id;
    }
  }
  console.log(`Lift route: ${liftRoutes.join(' -> ') || 'none'}`);
  console.log(`Lift phases observed: ${[...liftPhases].join(', ') || 'none'}`);

  const clear = samples.filter(s => s.state === 'levelComplete');
  const levels = [...new Set(clear.map(s => s.level))].sort();
  console.log(`\nLevel complete cards: ${levels.join(', ') || 'none'}`);
  console.log(`Final state: ${samples[samples.length - 1].state} | samples: ${samples.length}`);
}

const started = Date.now();
await ensureServer(8124, ROOT);
const page = await openPage({ url: URL, width: 1600, height: 900 });
try {
  await page.waitFor("typeof startGame === 'function'", 30000);
  await page.evaluate("startGame()");
  await page.waitFor("gameState === 'cutscene'", 30000);
  await page.evaluate("skipCutscene()"); // opening -> level 1 start card
  await page.waitFor("gameState === 'playing' && currentLevel === 1", 20000);
  if (LEVEL4_ONLY) await page.evaluate("initLevel4Building(); gameState = 'playing';");
  await page.evaluate(BOT);
  console.log("bot running");

  const deadline = Date.now() + (LEVEL4_ONLY ? 180000 : 10 * 60 * 1000);
  let lastLogged = '';
  let lastDetail = 0;
  while (Date.now() < deadline) {
    if (Date.now() - lastDetail > 4000) {
      lastDetail = Date.now();
      const d = await page.evaluate(`({
        state: gameState, floor: isBuildingLevel() ? getLevel4FloorIndex() : 0,
        px: player ? Math.round(player.x) : null, py: player ? Math.round(player.y) : null,
        hp: player ? Math.round(player.health) : null,
        guards: enemies.filter(e => !e.dead && !e.dying).map(e => e.type + '@' + Math.round(e.x) + ',' + Math.round(e.y) + ' hp' + Math.round(e.health)),
        boss: levelBoss ? levelBoss.type + ' hp' + Math.round(levelBoss.health) : null,
        lift: level4Lift ? {
          id: level4Lift.id, floor: level4Lift.floor, x: Math.round(level4Lift.x),
          y: Math.round(level4Lift.y), target: Math.round(level4Lift.targetY),
          direction: level4Lift.direction, active: level4Lift.active,
          moving: level4Lift.moving, phase: level4Lift.phase,
          doors: +level4Lift.doorProgress.toFixed(2)
        } : null
      })`);
      console.log('   ', JSON.stringify(d));
    }
    const s = await page.evaluate(
      "({ state: gameState, level: currentLevel, part: currentLevel === 4 ? level4Part : 0 })"
    );
    const tag = `${s.state} L${s.level}.${s.part}`;
    if (tag !== lastLogged) {
      console.log(`[${((Date.now() - started) / 1000).toFixed(0)}s] ${tag}`);
      lastLogged = tag;
    }
    if (s.state === 'ending') break;
    if (s.state === 'levelComplete') {
      await page.evaluate("continueFromLevelComplete()");
      await sleep(1400);
      await page.evaluate("skipCutscene()");
      await sleep(700);
    }
    await sleep(700);
  }

  const run = await page.evaluate("({ samples: window.__run ? window.__run.samples : [] })");
  run.errors = page.errors;
  fs.writeFileSync(OUT, JSON.stringify(run, null, 1));
  summarize(run);
  console.log(`\nwrote ${OUT}`);
  if (run.errors.length) {
    console.log("\nPage errors:");
    run.errors.slice(0, 20).forEach(e => console.log(" -", e));
  }
} finally {
  await page.close();
}
