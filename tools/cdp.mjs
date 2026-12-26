/**
 * tools/cdp.mjs — shared headless-Chrome harness for this project.
 *
 * Every "drive the game and look at it" script should import this instead of
 * rebuilding CDP plumbing. It also guarantees the dev server is up, which was
 * the thing that silently broke throwaway scripts.
 *
 *   import { ensureServer, openPage, sleep } from "./cdp.mjs";
 *   await ensureServer(8124, ROOT);
 *   const page = await openPage({ url: "http://127.0.0.1:8124/index.html" });
 *   await page.waitFor("typeof startGame === 'function'", 20000);
 *   const png = await page.screenshot({ clip });
 *   page.close();
 */
import { spawn, execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const CHROME =
  process.env.CHROME_PATH ||
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

/**
 * Make sure a static file server answers on `port`, starting one if not.
 * Returns { started: boolean, port }.
 */
export async function ensureServer(port = 8124, root = process.cwd()) {
  const probe = async () => {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/index.html`, {
        signal: AbortSignal.timeout(1000),
      });
      return res.ok;
    } catch {
      return false;
    }
  };

  if (await probe()) return { started: false, port };

  const child = spawn(
    "python3",
    ["-m", "http.server", String(port), "--bind", "127.0.0.1"],
    { cwd: root, detached: true, stdio: "ignore" },
  );
  child.unref();

  for (let i = 0; i < 60; i++) {
    await sleep(200);
    if (await probe()) return { started: true, port };
  }
  throw new Error(`dev server never came up on port ${port}`);
}

async function getJson(port, p, tries = 80) {
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}${p}`);
      if (res.ok) return await res.json();
    } catch {}
    await sleep(150);
  }
  throw new Error(`CDP not available on ${port}`);
}

/**
 * Boot a headless Chrome, attach to its page target, optionally navigate.
 * Returns a small page handle: evaluate / waitFor / send / screenshot / close.
 */
export async function openPage({
  url = null,
  headed = false,
  width = 1920,
  height = 900,
  navigate = true,
} = {}) {
  const port = 10000 + Math.floor(Math.random() * 3000);
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "cdp-see-"));

  const proc = spawn(
    CHROME,
    [
      ...(headed ? [] : ["--headless=new"]),
      `--remote-debugging-port=${port}`,
      "--remote-allow-origins=*",
      "--disable-background-timer-throttling",
      "--disable-renderer-backgrounding",
      "--disable-backgrounding-occluded-windows",
      "--disable-features=CalculateNativeWinOcclusion",
      "--hide-scrollbars",
      "--no-first-run",
      "--no-default-browser-check",
      `--window-size=${width},${height}`,
      `--user-data-dir=${profile}`,
      "about:blank",
    ],
    { stdio: ["ignore", "ignore", "ignore"] },
  );

  let ws;
  let nextId = 1;
  const pending = new Map();
  const errors = [];

  try {
    let page = null;
    for (let i = 0; i < 80 && !page; i++) {
      const list = await getJson(port, "/json/list");
      page = list.find((p) => p.type === "page");
      if (!page) await sleep(250);
    }
    if (!page) throw new Error("no page target");

    ws = new WebSocket(page.webSocketDebuggerUrl);
    await new Promise((res, rej) => {
      ws.onopen = res;
      ws.onerror = rej;
    });

    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && pending.has(msg.id)) {
        const p = pending.get(msg.id);
        pending.delete(msg.id);
        msg.error ? p.reject(new Error(msg.error.message)) : p.resolve(msg);
        return;
      }
      if (msg.method === "Runtime.exceptionThrown") {
        errors.push(
          msg.params.exceptionDetails?.exception?.description ||
            msg.params.exceptionDetails?.text,
        );
      }
      if (msg.method === "Log.entryAdded" && msg.params.entry.level === "error") {
        errors.push(`${msg.params.entry.source}: ${msg.params.entry.text}`);
      }
    };

    const send = (method, params = {}) =>
      new Promise((resolve, reject) => {
        const id = nextId++;
        pending.set(id, { resolve, reject });
        ws.send(JSON.stringify({ id, method, params }));
      });

    await send("Page.enable");
    await send("Runtime.enable");
    await send("Log.enable");

    const evaluate = async (expression) => {
      const r = await send("Runtime.evaluate", {
        expression,
        awaitPromise: true,
        returnByValue: true,
      });
      if (r.result?.exceptionDetails) {
        throw new Error(
          r.result.exceptionDetails.exception?.description ||
            r.result.exceptionDetails.text,
        );
      }
      return r.result?.result?.value;
    };

    const waitFor = async (expr, timeoutMs = 20000, label = null) => {
      const started = Date.now();
      while (Date.now() - started < timeoutMs) {
        try {
          if (await evaluate(expr)) return true;
        } catch {}
        await sleep(300);
      }
      throw new Error(`timed out waiting for ${label || expr}`);
    };

    const screenshot = async (clip = null) => {
      const res = await send("Page.captureScreenshot", {
        format: "png",
        ...(clip ? { clip, captureBeyondViewport: false } : {}),
      });
      return Buffer.from(res.result.data, "base64");
    };

    if (url && navigate) await send("Page.navigate", { url });

    return {
      send,
      evaluate,
      waitFor,
      screenshot,
      errors,
      async close() {
        try {
          ws?.close();
        } catch {}
        proc.kill("SIGKILL");
        try {
          fs.rmSync(profile, { recursive: true, force: true });
        } catch {}
      },
    };
  } catch (err) {
    try {
      ws?.close();
    } catch {}
    proc.kill("SIGKILL");
    throw err;
  }
}

/**
 * Shrink any local image to a JPEG the agent can actually attach
 * (read_files refuses files over ~768 KB).
 */
export function toReadableJpeg(src, dest, width = 1400, quality = 72) {
  const run = (w, q) =>
    execFileSync(
      "sips",
      [
        "-s", "format", "jpeg",
        "-s", "formatOptions", String(q),
        "-Z", String(w),
        src,
        "--out", dest,
      ],
      { stdio: "ignore" },
    );

  let w = width;
  run(w, quality);
  while (fs.statSync(dest).size > 700 * 1024 && w > 480) {
    w = Math.round(w * 0.8);
    run(w, Math.max(50, quality - 8));
  }
  return { width: w, bytes: fs.statSync(dest).size };
}
