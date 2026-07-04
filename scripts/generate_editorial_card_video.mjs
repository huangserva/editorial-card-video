#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const skillRoot = path.resolve(scriptDir, "..");

const args = process.argv.slice(2);
function argValue(flag, fallback) {
  const idx = args.indexOf(flag);
  return idx === -1 ? fallback : args[idx + 1];
}
function hasFlag(flag) {
  return args.includes(flag);
}

const outDir = path.resolve(argValue("--out-dir", path.join(process.cwd(), "editorial-card-video-output")));
const componentsRoot = path.resolve(argValue("--components-dir", path.join(skillRoot, "assets", "components")));
const liveCardsDir = path.resolve(argValue("--live-cards-dir", path.join(outDir, "guizang_cards", "output")));
const extraAssetsDir = argValue("--assets-dir", null);
const defaultSpecPath = path.join(skillRoot, "examples", "family-ai-assistant.content-spec.json");
const defaultProjectRoot = path.join(outDir, "project");
const defaultFinalPath = path.join(outDir, "final", "editorial_card_video_1920x1080.mp4");
const specPath = path.resolve(argValue("--spec", defaultSpecPath));
const projectRoot = path.resolve(argValue("--project", defaultProjectRoot));
const finalPath = path.resolve(argValue("--output", defaultFinalPath));
const shouldRender = hasFlag("--render");
const gsapSrc = path.resolve(argValue("--gsap", process.env.GSAP_PATH || path.join(skillRoot, "assets", "vendor", "gsap.min.js")));

function sh(cmd, cmdArgs, opts = {}) {
  const result = spawnSync(cmd, cmdArgs, {
    stdio: "inherit",
    cwd: opts.cwd || process.cwd(),
    env: { ...process.env, ...(opts.env || {}) },
  });
  if (result.status !== 0) {
    throw new Error(`${cmd} ${cmdArgs.join(" ")} failed with exit ${result.status}`);
  }
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function assetSrc(name, fallback = "salmon.png") {
  const base = path.basename(name || fallback);
  return `./assets/${base}`;
}

function imageSrc(name) {
  return assetSrc(name, "salmon.png");
}

function cardPoster(card) {
  return card?.media?.poster || card?.image || "salmon.png";
}

function isGuizangCard(card) {
  return card?.media?.role === "guizang-card";
}

function firstFramePosterName(card) {
  if (!isGuizangCard(card) || !card?.media?.src) return cardPoster(card);
  const ext = path.extname(card.media.src);
  return `${path.basename(card.media.src, ext)}_first.jpg`;
}

function hasVideoMedia(card) {
  return card?.media?.type === "video" && Boolean(card.media.src);
}

function mediaSrc(card) {
  return hasVideoMedia(card) ? assetSrc(card.media.src, "") : "";
}

function mediaSlotId(sceneId, family, slotIndex, batch = "a") {
  return `live-${sceneId}-${family}-${batch}-${slotIndex}`;
}

function copyAllFiles(srcDir, dstDir) {
  if (!fs.existsSync(srcDir)) return;
  for (const file of fs.readdirSync(srcDir)) {
    const src = path.join(srcDir, file);
    if (fs.statSync(src).isFile()) {
      fs.copyFileSync(src, path.join(dstDir, file));
    }
  }
}

function copyAssets() {
  const assetsOut = path.join(projectRoot, "assets");
  ensureDir(assetsOut);
  copyAllFiles(path.join(componentsRoot, "assets"), assetsOut);
  copyAllFiles(liveCardsDir, assetsOut);
  if (extraAssetsDir) copyAllFiles(path.resolve(extraAssetsDir), assetsOut);
  if (!fs.existsSync(gsapSrc)) {
    throw new Error(`Missing GSAP vendor file. Pass --gsap or set GSAP_PATH: ${gsapSrc}`);
  }
  fs.copyFileSync(gsapSrc, path.join(projectRoot, "gsap.min.js"));
}

const CARD_STACK_ORIGIN = { x: 1072, y: 92, w: 710, h: 650 };
const CARD_ASPECT = 3 / 4;
const cardHeight = (width) => width / CARD_ASPECT;

function stackLayoutSlots() {
  // Base positions come from the accepted layoutfix stack. Readability protection
  // only moves cards; it never changes the native 3:4 card slot ratio.
  const slots = [
    { cls: "stack-a", left: 0, top: 118, w: 360, h: cardHeight(360), rot: -3, z: 1 },
    { cls: "stack-b", left: 238, top: 68, w: 330, h: cardHeight(330), rot: 3, z: 2 },
    { cls: "stack-c", left: 410, top: 12, w: 300, h: cardHeight(300), rot: 1, z: 3 },
  ];
  return slots;
}

const STACK_LAYOUT = stackLayoutSlots();
const STACK_SLOTS = STACK_LAYOUT.map((slot) => ({
  x: CARD_STACK_ORIGIN.x + slot.left,
  y: CARD_STACK_ORIGIN.y + slot.top,
  w: slot.w,
  h: slot.h,
  photoH: slot.h * 0.62,
  rot: slot.rot,
  z: slot.z,
}));

function stackSlotCss() {
  return STACK_LAYOUT.map((slot) => {
    return `.${slot.cls} { left: ${slot.left}px; top: ${slot.top}px; width: ${slot.w}px; height: ${slot.h}px; transform: rotate(${slot.rot}deg); z-index: ${slot.z}; }`;
  }).join("\n");
}

function cardEntrance(scene) {
  const isShortFinalStack = scene?.blueprint === "closing-principles";
  return {
    localStart: isShortFinalStack ? 0.30 : 0.88,
    duration: isShortFinalStack ? 0.58 : 0.94,
    stagger: isShortFinalStack ? 0.16 : 0.30,
  };
}

function validateSpec(spec) {
  if (!spec.meta || !Array.isArray(spec.scenes)) throw new Error("content-spec requires meta and scenes");
  if (spec.meta.width !== 1920 || spec.meta.height !== 1080 || spec.meta.fps !== 24) {
    throw new Error("Stage C recipe currently targets exactly 1920x1080/24fps");
  }
  if (spec.scenes.length !== 6) throw new Error("Stage C sample expects exactly six scenes");
  const total = spec.scenes.reduce((sum, scene) => sum + Number(scene.duration || 0), 0);
  if (Math.abs(total - spec.meta.duration) > 0.05) {
    throw new Error(`scene duration sum ${total.toFixed(3)} does not match meta.duration ${spec.meta.duration}`);
  }
}

const sharedCss = String.raw`
@font-face { font-family: "EditorialSans"; src: local("Hiragino Sans GB"); }
:root {
  --paper: #ebe5d7;
  --paper-cool: #f3f0e7;
  --tile: #e9e5d9;
  --ink: #091418;
  --body: #252321;
  --blue: #002ea6;
  --blue-text: #2d42a5;
  --black: #0c0b0a;
  --reverse: #efeee9;
  --line: #b9b3a7;
  --card-line: #bcbbb7;
  --caption: #66645a;
  --orange: #d09778;
  --serif-cn: "EditorialSans", sans-serif;
  --sans-cn: "EditorialSans", sans-serif;
  --mono: "Courier New", monospace;
}
* { box-sizing: border-box; }
html, body { margin: 0; width: 1920px; height: 1080px; background: #111; overflow: hidden; }
body { font-family: var(--sans-cn); }
#root { position: relative; width: 1920px; height: 1080px; overflow: hidden; background: var(--paper); }
.scene { position: absolute; inset: 0; opacity: 0; }
.live-card-video {
  position: absolute;
  display: block;
  object-fit: contain;
  opacity: 0;
  z-index: 12;
  pointer-events: none;
  background: #d8d0c2;
  border: 1px solid rgba(188,187,183,0.68);
  box-shadow: 0 16px 28px rgba(26,22,14,0.12);
  will-change: transform, opacity;
}
.board {
  position: absolute;
  inset: 0;
  overflow: hidden;
  color: var(--ink);
  background:
    linear-gradient(90deg, rgba(9,20,24,0.035) 1px, transparent 1px) 95px 0 / 154px 100%,
    linear-gradient(180deg, rgba(9,20,24,0.035) 1px, transparent 1px) 0 73px / 100% 196px,
    radial-gradient(circle at 16% 18%, rgba(255,255,255,0.35), transparent 34%),
    radial-gradient(circle at 88% 75%, rgba(255,255,255,0.28), transparent 38%),
    linear-gradient(112deg, var(--paper-cool), var(--paper) 58%, #e5decd);
}
.board::before, .board::after {
  content: "";
  position: absolute;
  left: 95px;
  right: 95px;
  height: 1px;
  background: rgba(185,179,167,0.66);
}
.board::before { top: 72px; }
.board::after { bottom: 82px; }
.grain {
  position: absolute;
  inset: 0;
  pointer-events: none;
  opacity: 0.18;
  background-image:
    repeating-linear-gradient(0deg, rgba(9,20,24,0.018) 0 1px, transparent 1px 4px),
    repeating-linear-gradient(90deg, rgba(255,255,255,0.16) 0 1px, transparent 1px 5px);
  mix-blend-mode: multiply;
}
.kicker {
  font-family: var(--mono);
  color: var(--blue-text);
  font-size: 22px;
  font-weight: 800;
  line-height: 1;
  letter-spacing: 8px;
  text-transform: uppercase;
  white-space: nowrap;
}
.hero { position: absolute; left: 95px; top: 88px; width: 980px; }
.hero .title {
  margin: 28px 0 0;
  font-family: var(--serif-cn);
  font-size: var(--title-size, 90px);
  line-height: 1.08;
  font-weight: 600;
  letter-spacing: 0;
}
.hero .accent { color: var(--blue); }
.hero .body {
  width: 890px;
  margin: 34px 0 0;
  font-size: 34px;
  line-height: 1.43;
  color: var(--body);
  font-weight: 500;
}
.blue-bar {
  position: absolute;
  left: 95px;
  top: 520px;
  width: 930px;
  height: 72px;
  display: flex;
  align-items: center;
  padding: 0 30px;
  background: var(--blue);
  color: var(--reverse);
  font-size: 33px;
  font-weight: 800;
}
.step-strip {
  position: absolute;
  left: 95px;
  right: 95px;
  bottom: 78px;
  height: 146px;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  display: grid;
  grid-template-columns: repeat(4, 1fr);
}
.step { padding: 25px 28px 22px 0; border-right: 1px solid rgba(185,179,167,0.58); }
.step:last-child { border-right: 0; }
.step .num { font-family: var(--mono); color: var(--blue); font-size: 24px; letter-spacing: 3px; font-weight: 800; }
.step .label { margin-top: 16px; font-family: var(--mono); font-size: 23px; letter-spacing: 4px; font-weight: 800; }
.step .sub { margin-top: 9px; font-size: 21px; color: var(--caption); font-weight: 700; }
.card-stack { position: absolute; right: 138px; top: 92px; width: 710px; height: 650px; }
.card-batch { position: absolute; inset: 0; }
.card-batch-b { opacity: 0; }
.poster-card {
  position: absolute;
  background: #f2f1ec;
  border: 1px solid var(--card-line);
  box-shadow: 0 22px 38px rgba(26,22,14,0.18);
  overflow: hidden;
}
.poster-card.guizang-card-face,
.reference-card.guizang-card-face,
.diag-thumb.guizang-card-face {
  background: transparent;
}
.poster-card.guizang-card-face .guizang-card-fallback,
.reference-card.guizang-card-face .guizang-card-fallback,
.diag-thumb.guizang-card-face .guizang-card-fallback {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  filter: none;
  transform: none;
}
.poster-card.dark { background: #10100f; color: #f3efe8; }
.poster-card .photo { height: 62%; overflow: hidden; background: #d8d0c2; position: relative; }
.poster-card img { width: 100%; height: 100%; object-fit: cover; display: block; filter: saturate(0.9) contrast(0.98); transform-origin: center center; will-change: transform; }
.poster-card .copy { padding: 22px; color: #2c2a26; }
.poster-card.dark .copy { color: #f3efe8; }
.poster-card .card-kicker {
  display: block;
  font-family: var(--mono);
  color: var(--blue);
  font-size: 12px;
  line-height: 1;
  letter-spacing: 3px;
  font-weight: 800;
  margin-bottom: 14px;
}
.poster-card.dark .card-kicker { color: #f3efe8; }
.poster-card .card-title { display: block; font-family: var(--serif-cn); font-size: 29px; line-height: 1.08; font-weight: 600; }
.poster-card .card-caption { display: block; margin-top: 14px; font-size: 14px; line-height: 1.42; color: var(--caption); }
.poster-card.dark .card-caption { color: #ded8cc; }
${stackSlotCss()}
.stat-pair { position: absolute; left: 105px; top: 500px; width: 930px; display: grid; grid-template-columns: repeat(2, 1fr); column-gap: 96px; }
.stat { border-top: 1px solid var(--line); padding-top: 34px; min-height: 390px; }
.stat .value { font-family: var(--serif-cn); font-size: 224px; line-height: 0.85; font-weight: 500; }
.stat .unit { display: inline-block; margin-left: 10px; font-size: 54px; transform: translateY(-24px); }
.stat .label { margin-top: 34px; font-size: 32px; font-weight: 800; color: var(--body); }
.reference-pair { position: absolute; right: 110px; top: 190px; width: 780px; height: 620px; display: flex; gap: 42px; }
.reference-card {
  position: relative;
  width: 348px;
  height: 464px;
  background: #f2f1ec;
  border: 1px solid var(--card-line);
  box-shadow: 0 16px 26px rgba(26,22,14,0.12);
  overflow: hidden;
}
.reference-card.dark { background: #111; }
.reference-card .photo { height: 62%; overflow: hidden; background: #d8d0c2; position: relative; }
.reference-card .photo img { width: 100%; height: 100%; object-fit: cover; display: block; filter: saturate(0.9) contrast(0.98); transform-origin: center center; will-change: transform; }
.reference-card .copy { padding: 22px; color: #2c2a26; }
.reference-card.dark .copy { color: #f3efe8; }
.reference-card .card-kicker { display: block; font-family: var(--mono); color: var(--blue); font-size: 12px; line-height: 1; letter-spacing: 3px; font-weight: 800; margin-bottom: 14px; }
.reference-card.dark .card-kicker { color: #f3efe8; }
.reference-card .card-title { display: block; font-family: var(--serif-cn); font-size: 29px; line-height: 1.08; font-weight: 600; }
.reference-card .card-caption { display: block; margin-top: 14px; font-size: 14px; line-height: 1.42; color: var(--caption); }
.reference-card.dark .card-caption { color: #ded8cc; }
.list-grid { position: absolute; left: 105px; top: 642px; width: 800px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px 22px; }
.list-tile { min-height: 126px; background: var(--tile); border-left: 10px solid var(--blue); padding: 30px 26px 24px 28px; display: flex; align-items: center; font-size: 31px; font-weight: 800; }
.list-tile.active { background: var(--black); color: var(--reverse); border-left-color: var(--orange); }
.layout-strip { position: absolute; left: 96px; top: 410px; width: 1740px; height: 570px; display: grid; grid-template-columns: repeat(4, 1fr); column-gap: 34px; align-items: end; }
.layout-col { height: 570px; min-height: 0; display: grid; grid-template-rows: minmax(0, 1fr) 54px; overflow: hidden; }
.layout-preview { border: 1px solid var(--card-line); background: #efeee8; overflow: hidden; position: relative; }
.layout-preview img { width: 100%; height: 68%; object-fit: cover; display: block; filter: saturate(0.9) contrast(0.97); transform-origin: center center; will-change: transform; }
.layout-preview .mock-lines { padding: 18px; font-size: 18px; line-height: 1.3; color: var(--body); }
.layout-preview.two { display: grid; grid-template-rows: minmax(0, 1fr) minmax(0, 1fr); gap: 10px; padding: 16px; min-height: 0; }
.layout-preview.two img { height: 100%; }
.layout-preview.three { display: grid; grid-template-columns: 1.25fr 0.85fr; gap: 12px; padding: 14px; min-height: 0; }
.layout-preview.three img { height: 100%; }
.layout-preview.three > div { display: grid; grid-template-rows: 1fr 1fr; gap: 12px; min-height: 0; }
.layout-preview.three > div img { min-height: 0; }
.layout-preview.four { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: minmax(0, 1fr) minmax(0, 1fr); gap: 12px; padding: 14px; min-height: 0; }
.layout-preview.four img { height: 100%; }
.layout-label { align-self: end; font-family: var(--mono); font-size: 29px; letter-spacing: 5px; font-weight: 800; color: var(--caption); text-transform: uppercase; }
.diagnosis-list { position: absolute; left: 95px; bottom: 142px; width: 700px; }
.diag-row { display: grid; grid-template-columns: 86px 1fr; align-items: center; min-height: 76px; border-top: 1px solid var(--line); }
.diag-num { font-family: var(--mono); color: var(--blue); font-size: 26px; letter-spacing: 3px; font-weight: 800; }
.diag-label { font-size: 27px; font-weight: 800; }
.diag-thumbs { position: absolute; right: 125px; top: 168px; width: 670px; height: 760px; }
.diag-thumb { position: absolute; border: 1px solid var(--card-line); background: #f0eee8; box-shadow: 0 14px 24px rgba(26,22,14,0.13); overflow: hidden; }
.diag-thumb img { width: 100%; height: 62%; object-fit: cover; display: block; transform-origin: center center; will-change: transform; }
.diag-thumb .caption { padding: 18px; font-family: var(--mono); font-size: 17px; letter-spacing: 2px; color: var(--caption); font-weight: 800; }
.diag-thumb:nth-child(1) { width: 270px; height: 360px; left: 0; top: 40px; }
.diag-thumb:nth-child(2) { width: 252px; height: 336px; right: 0; top: 0; }
.diag-thumb:nth-child(3) { width: 270px; height: 360px; right: 55px; bottom: 20px; }
.final-grid { position: absolute; left: 95px; bottom: 128px; width: 880px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 22px; }
.final-cell { height: 128px; background: var(--tile); border-top: 10px solid var(--blue); padding: 28px 30px; font-size: 31px; font-weight: 800; }
`;

function titleHtml(scene, opts = {}) {
  const style = opts.style ? ` style="${opts.style}"` : "";
  const title = scene.titleLines
    .map((line) => {
      const escaped = esc(line);
      if (scene.accentText && escaped.includes(esc(scene.accentText))) {
        return escaped.replace(esc(scene.accentText), `<span class="accent">${esc(scene.accentText)}</span>`);
      }
      return escaped;
    })
    .join("<br>");
  return `<div class="hero reveal-title"${style}>
    <div class="kicker">${esc(scene.kicker)}</div>
    <h1 class="title">${title}</h1>
    <p class="body">${esc(scene.body)}</p>
  </div>`;
}

function cardHtml(card, cls) {
  return `<article class="poster-card card-layer ${card.dark ? "dark" : ""} ${isGuizangCard(card) ? "guizang-card-face" : ""} ${cls}" data-layout-allow-overflow>
    ${cardInner(card)}
  </article>`;
}

function cardInner(card) {
  if (isGuizangCard(card)) {
    return `<img class="guizang-card-fallback" src="${imageSrc(firstFramePosterName(card))}" alt="">`;
  }
  return `<div class="photo" data-media-kind="${hasVideoMedia(card) ? "video" : "image"}"><img src="${imageSrc(cardPoster(card))}" alt=""></div>
    <div class="copy" data-layout-allow-overflow>
      <span class="card-kicker" data-layout-allow-overlap>${esc(card.kicker || "CARD")}</span>
      <span class="card-title" data-layout-allow-overlap>${esc(card.title)}</span>
      <span class="card-caption" data-layout-allow-overlap>${esc(card.caption)}</span>
    </div>`;
}

function cardStack(sceneOrCards) {
  const scene = Array.isArray(sceneOrCards) ? { cards: sceneOrCards } : (sceneOrCards || {});
  const c = scene.cards || [];
  const swap = scene.holdPrimaryBatch ? [] : (scene.swapCards || []);
  const swapHtml = swap.length
    ? `<div class="card-batch card-batch-b" data-layout-allow-overflow>
        ${cardHtml(swap[0] || {}, "stack-a")}
        ${cardHtml(swap[1] || {}, "stack-b")}
        ${cardHtml(swap[2] || {}, "stack-c")}
      </div>`
    : "";
  return `<div class="card-stack cards-in" data-layout-allow-overflow>
    <div class="card-batch card-batch-a" data-layout-allow-overflow>
      ${cardHtml(c[0] || {}, "stack-a")}
      ${cardHtml(c[1] || {}, "stack-b")}
      ${cardHtml(c[2] || {}, "stack-c")}
    </div>
    ${swapHtml}
  </div>`;
}

function stepStrip(steps = []) {
  return `<div class="step-strip reveal-late">
    ${steps.map((s) => `<div class="step"><div class="num">${esc(s.number)} /</div><div class="label">${esc(s.label)}</div><div class="sub">${esc(s.sub)}</div></div>`).join("")}
  </div>`;
}

function statPair(stats = []) {
  return `<div class="stat-pair reveal-group">
    ${stats.map((s) => `<div class="stat"><div><span class="value">${esc(s.value)}</span><span class="unit">${esc(s.unit)}</span></div><div class="label">${esc(s.label)}</div></div>`).join("")}
  </div>`;
}

function referencePair(cards = []) {
  return `<div class="reference-pair cards-in">
    ${(cards || []).slice(0, 2).map((card) => `<div class="reference-card card-layer ${card.dark ? "dark" : ""} ${isGuizangCard(card) ? "guizang-card-face" : ""}" data-layout-allow-overflow>${cardInner(card)}</div>`).join("")}
  </div>`;
}

function blueList(items = []) {
  return `<div class="list-grid reveal-group">
    ${items.map((item) => `<div class="list-tile ${item.active ? "active" : ""}">${esc(item.label)}</div>`).join("")}
  </div>`;
}

function layoutStrip(layouts = []) {
  const variants = ["single", "two", "three", "four"];
  return `<div class="layout-strip reveal-group" data-layout-allow-overflow>
    ${layouts.map((layout, idx) => {
      const kind = variants[idx] || "single";
      const img = `<img src="${imageSrc(layout.image)}" alt="">`;
      let body = "";
      if (kind === "single") body = `${img}<div class="mock-lines">${esc(layout.caption)}</div>`;
      if (kind === "two") body = `${img}${img}`;
      if (kind === "three") body = `${img}<div>${img}${img}</div>`;
      if (kind === "four") body = `${img}${img}${img}${img}`;
      return `<div class="layout-col"><div class="layout-preview ${kind}">${body}</div><div class="layout-label">${esc(layout.label)}</div></div>`;
    }).join("")}
  </div>`;
}

function diagnosis(scene) {
  return `<div class="diagnosis-list reveal-group">
    ${(scene.rows || []).map((row) => `<div class="diag-row"><div class="diag-num">${esc(row.number)}</div><div class="diag-label">${esc(row.label)}</div></div>`).join("")}
  </div>
  <div class="diag-thumbs cards-in">
    ${(scene.cards || []).slice(0, 3).map((card) => {
      if (isGuizangCard(card)) {
        return `<div class="diag-thumb card-layer guizang-card-face" data-layout-allow-overflow>${cardInner(card)}</div>`;
      }
      return `<div class="diag-thumb card-layer"><img src="${imageSrc(cardPoster(card))}" alt="" data-layout-allow-overflow><div class="caption">${esc(card.kicker || card.title)}</div></div>`;
    }).join("")}
  </div>`;
}

function finalGrid(scene) {
  return `<div class="final-grid reveal-group">
    ${(scene.cells || []).map((cell) => `<div class="final-cell">${esc(cell)}</div>`).join("")}
  </div>${cardStack(scene)}`;
}

const REFERENCE_SLOTS = [
  { x: 1030, y: 190, w: 348, h: cardHeight(348), photoH: cardHeight(348) * 0.62, rot: 0, z: 1 },
  { x: 1420, y: 190, w: 348, h: cardHeight(348), photoH: cardHeight(348) * 0.62, rot: 0, z: 2 },
];

const DIAG_SLOTS = [
  { x: 1125, y: 208, w: 270, h: cardHeight(270), photoH: cardHeight(270) * 0.62, rot: 0, z: 1 },
  { x: 1475, y: 168, w: 252, h: cardHeight(252), photoH: cardHeight(252) * 0.62, rot: 0, z: 2 },
  { x: 1410, y: 548, w: 270, h: cardHeight(270), photoH: cardHeight(270) * 0.62, rot: 0, z: 3 },
];

function mediaRect(slot, card) {
  if (card?.media?.role === "guizang-card") {
    return { x: slot.x, y: slot.y, w: slot.w, h: slot.h, rot: slot.rot || 0, z: slot.z || 0 };
  }
  return { x: slot.x, y: slot.y, w: slot.w, h: slot.photoH, rot: slot.rot || 0, z: slot.z || 0 };
}

function collectGuizangMedia(spec) {
  const seen = new Map();
  for (const scene of spec.scenes || []) {
    for (const list of [scene.cards || [], scene.swapCards || []]) {
      for (const card of list) {
        if (!isGuizangCard(card) || !card?.media?.src) continue;
        seen.set(card.media.src, card);
      }
    }
  }
  return [...seen.values()];
}

function prepareFirstFrameFallbacks(spec) {
  const cardOut = liveCardsDir;
  for (const card of collectGuizangMedia(spec)) {
    const srcPath = path.join(cardOut, path.basename(card.media.src));
    const outPath = path.join(cardOut, firstFramePosterName(card));
    if (!fs.existsSync(srcPath)) {
      throw new Error(`Missing guizang live-card video for fallback extraction: ${srcPath}`);
    }
    sh("ffmpeg", [
      "-y",
      "-i", srcPath,
      "-frames:v", "1",
      "-update", "1",
      "-q:v", "2",
      outPath,
    ]);
  }
}

function addLiveCardDescriptors(out, { scene, sceneStart, family, slots, cards, batch = "a", localStart = 0.88, localEnd, entranceDuration = 0.94, stagger = 0.30, fadeOut = true }) {
  (cards || []).slice(0, slots.length).forEach((card, idx) => {
    if (!hasVideoMedia(card)) return;
    const rect = mediaRect(slots[idx], card);
    const appearAt = sceneStart + localStart + idx * stagger;
    const exitAt = sceneStart + (localEnd ?? scene.duration - 0.56);
    const mediaStart = appearAt;
    const rawMediaDuration = Math.max(1.25, exitAt - mediaStart + entranceDuration);
    const mediaDuration = rawMediaDuration;
    const driftAmp = card?.media?.role === "guizang-card" ? 4 : 6;
    out.push({
      id: mediaSlotId(scene.id, family, idx, batch),
      src: mediaSrc(card),
      rect,
      appearAt,
      exitAt,
      fadeOut,
      entranceDuration,
      mediaStart,
      mediaDuration,
      driftX: idx === 0 ? -driftAmp : idx === 1 ? driftAmp : -Math.round(driftAmp * 0.65),
      driftY: idx === 0 ? Math.round(driftAmp * 0.55) : idx === 1 ? -driftAmp : Math.round(driftAmp * 0.65),
      scale: card?.media?.role === "guizang-card" ? 1.006 : 1.025,
    });
  });
}

function collectLiveMedia(spec) {
  let t = 0;
  const descriptors = [];
  for (const [sceneIndex, scene] of spec.scenes.entries()) {
    if (scene.blueprint === "intro" || scene.blueprint === "closing-principles") {
      const swapAt = Number(scene.swapAt ?? Math.min(scene.duration - 0.8, 3.75));
      const hasSwap = !scene.holdPrimaryBatch && scene.swapCards?.length;
      const entrance = cardEntrance(scene);
      const isFinalScene = sceneIndex === spec.scenes.length - 1;
      addLiveCardDescriptors(descriptors, {
        scene,
        sceneStart: t,
        family: "stack",
        slots: STACK_SLOTS,
        cards: scene.cards,
        batch: "a",
        localStart: entrance.localStart,
        entranceDuration: entrance.duration,
        stagger: entrance.stagger,
        localEnd: isFinalScene ? scene.duration : hasSwap ? swapAt + 0.75 : undefined,
        fadeOut: !isFinalScene,
      });
      if (hasSwap) {
        addLiveCardDescriptors(descriptors, {
          scene,
          sceneStart: t,
          family: "stack",
          slots: STACK_SLOTS,
          cards: scene.swapCards,
          batch: "b",
          localStart: swapAt + 0.26,
          entranceDuration: 0.44,
          stagger: 0.12,
        });
      }
    }
    if (scene.blueprint === "platform-rules" || scene.blueprint === "information-budget") {
      addLiveCardDescriptors(descriptors, {
        scene,
        sceneStart: t,
        family: "reference",
        slots: REFERENCE_SLOTS,
        cards: scene.cards,
        localStart: 0.88,
      });
    }
    if (scene.blueprint === "long-video-diagnosis") {
      addLiveCardDescriptors(descriptors, {
        scene,
        sceneStart: t,
        family: "diagnosis",
        slots: DIAG_SLOTS,
        cards: scene.cards,
        localStart: 0.88,
      });
    }
    t += scene.duration;
  }
  return descriptors;
}

function liveMediaElements(spec) {
  return collectLiveMedia(spec).map((media, idx) => {
    const style = [
      `left:${media.rect.x.toFixed(1)}px`,
      `top:${media.rect.y.toFixed(1)}px`,
      `width:${media.rect.w.toFixed(1)}px`,
      `height:${media.rect.h.toFixed(1)}px`,
      `transform:rotate(${media.rect.rot.toFixed(3)}deg)`,
      `z-index:${12 + Number(media.rect.z || 0)}`,
    ].join(";");
    return `<video id="${esc(media.id)}" class="clip live-card-video" src="${esc(media.src)}" data-start="${media.mediaStart.toFixed(3)}" data-duration="${media.mediaDuration.toFixed(3)}" data-track-index="${30 + idx}" muted playsinline preload="auto" loop style="${style}"></video>`;
  }).join("\n");
}

function sceneMarkup(scene, idx, duration) {
  let body = "";
  if (scene.blueprint === "intro") {
    body = `${titleHtml(scene)}
      <div class="blue-bar reveal-bar">${esc(scene.highlight)}</div>
      ${cardStack(scene)}
      ${stepStrip(scene.steps)}`;
  } else if (scene.blueprint === "platform-rules") {
    body = `${titleHtml(scene, { style: "--title-size:82px;" })}${statPair(scene.stats)}${referencePair(scene.cards)}`;
  } else if (scene.blueprint === "information-budget") {
    body = `${titleHtml(scene, { style: "--title-size:82px;" })}${blueList(scene.items)}${referencePair(scene.cards)}`;
  } else if (scene.blueprint === "material-layouts") {
    body = `${titleHtml(scene, { style: "--title-size:80px;" })}${layoutStrip(scene.layouts)}`;
  } else if (scene.blueprint === "long-video-diagnosis") {
    body = `${titleHtml(scene, { style: "--title-size:78px;" })}${diagnosis(scene)}`;
  } else if (scene.blueprint === "closing-principles") {
    body = `${titleHtml(scene, { style: "--title-size:86px;" })}${finalGrid(scene)}`;
  } else {
    throw new Error(`Unknown blueprint ${scene.blueprint}`);
  }
  return `<section id="scene-${esc(scene.id)}" class="clip scene scene-${esc(scene.blueprint)}" data-start="0" data-duration="${duration}" data-track-index="${idx + 1}">
    <div class="board"><div class="grain"></div>${body}</div>
  </section>`;
}

function buildTimeline(spec) {
  let t = 0;
  const lines = [];
  for (const scene of spec.scenes) {
    const id = `#scene-${scene.id}`;
    const end = t + scene.duration;
    lines.push(`tl.to("${id}", { opacity: 1, duration: 0.48, ease: "power1.out" }, ${t.toFixed(3)});`);
    lines.push(`tl.from("${id} .reveal-title .kicker", { y: 18, opacity: 0, duration: 0.35, ease: "power2.out" }, ${(t + 0.14).toFixed(3)});`);
    lines.push(`tl.from("${id} .reveal-title .title", { y: 30, opacity: 0, duration: 0.52, ease: "power3.out" }, ${(t + 0.34).toFixed(3)});`);
    lines.push(`tl.from("${id} .reveal-title .body", { y: 18, opacity: 0, duration: 0.42, ease: "power2.out" }, ${(t + 0.72).toFixed(3)});`);
    if (scene.blueprint === "intro") {
      const entrance = cardEntrance(scene);
      lines.push(`tl.from("${id} .reveal-bar", { scaleX: 0, opacity: 0, transformOrigin: "left center", duration: 0.48, ease: "power2.out" }, ${(t + 1.12).toFixed(3)});`);
      lines.push(`tl.from("${id} .cards-in .card-layer", { x: 92, y: 24, opacity: 0, scale: 0.965, rotate: 0, duration: ${entrance.duration.toFixed(3)}, stagger: ${entrance.stagger.toFixed(3)}, ease: "power2.out" }, ${(t + entrance.localStart).toFixed(3)});`);
      lines.push(`tl.set("${id} .cards-in .card-layer, ${id} .card-batch-a", { opacity: 1 }, ${(t + entrance.localStart + entrance.duration + entrance.stagger * 2 + 0.03).toFixed(3)});`);
      if (!scene.holdPrimaryBatch && scene.swapCards?.length) {
        const swapAt = t + Number(scene.swapAt ?? Math.min(scene.duration - 0.8, 3.75));
        lines.push(`tl.to("${id} .card-batch-a", { opacity: 0, y: -14, duration: 0.34, ease: "power2.inOut" }, ${swapAt.toFixed(3)});`);
        lines.push(`tl.fromTo("${id} .card-batch-b", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.42, ease: "power2.out" }, ${(swapAt + 0.20).toFixed(3)});`);
        lines.push(`tl.from("${id} .card-batch-b .card-layer", { x: 64, y: 18, scale: 0.98, rotate: 0, duration: 0.42, stagger: 0.12, ease: "power2.out" }, ${(swapAt + 0.20).toFixed(3)});`);
        lines.push(`tl.set("${id} .card-batch-b, ${id} .card-batch-b .card-layer", { opacity: 1 }, ${(swapAt + 0.68).toFixed(3)});`);
      }
      lines.push(`tl.from("${id} .reveal-late", { y: 28, opacity: 0, duration: 0.45, ease: "power2.out" }, ${(t + 1.48).toFixed(3)});`);
    }
    if (["platform-rules", "information-budget", "material-layouts", "long-video-diagnosis", "closing-principles"].includes(scene.blueprint)) {
      lines.push(`tl.from("${id} .reveal-group > *", { y: 26, opacity: 0, duration: 0.42, stagger: 0.11, ease: "power2.out" }, ${(t + 0.72).toFixed(3)});`);
    }
    if (["platform-rules", "information-budget", "long-video-diagnosis", "closing-principles"].includes(scene.blueprint)) {
      const entrance = cardEntrance(scene);
      lines.push(`tl.from("${id} .cards-in .card-layer", { x: 92, y: 24, opacity: 0, scale: 0.965, rotate: 0, duration: ${entrance.duration.toFixed(3)}, stagger: ${entrance.stagger.toFixed(3)}, ease: "power2.out" }, ${(t + entrance.localStart).toFixed(3)});`);
      lines.push(`tl.set("${id} .cards-in .card-layer, ${id} .card-batch-a", { opacity: 1 }, ${(t + entrance.localStart + entrance.duration + entrance.stagger * 2 + 0.03).toFixed(3)});`);
    }
    if (scene.blueprint === "material-layouts") {
      lines.push(`tl.to("${id} .layout-preview img", { scale: 1.075, x: -8, y: -6, duration: ${Math.max(0.6, scene.duration - 1.05).toFixed(3)}, ease: "sine.inOut" }, ${(t + 0.78).toFixed(3)});`);
    }
    if (scene !== spec.scenes.at(-1)) {
      lines.push(`tl.to("${id}", { opacity: 0, duration: 0.56, ease: "power1.inOut" }, ${(end - 0.56).toFixed(3)});`);
    }
    t = end;
  }
  for (const media of collectLiveMedia(spec)) {
    const fadeOutAt = media.fadeOut ? media.exitAt : null;
    lines.push(`tl.fromTo("#${media.id}", { opacity: 0, x: 76, y: 20, scale: 0.965 }, { opacity: 1, x: 0, y: 0, scale: 1, duration: ${media.entranceDuration.toFixed(3)}, ease: "power2.out" }, ${media.appearAt.toFixed(3)});`);
    const driftStart = media.appearAt + media.entranceDuration + 0.03;
    lines.push(`tl.set("#${media.id}", { opacity: 1, x: 0, y: 0, scale: 1 }, ${driftStart.toFixed(3)});`);
    const driftEnd = fadeOutAt ?? spec.meta.duration;
    const driftDuration = Math.max(0.6, driftEnd - driftStart);
    const firstDriftEnd = driftStart + driftDuration * 0.34;
    const secondDriftEnd = driftStart + driftDuration * 0.68 + 0.024;
    lines.push(`tl.to("#${media.id}", { x: ${media.driftX}, y: ${media.driftY}, scale: ${media.scale}, duration: ${(driftDuration * 0.34).toFixed(3)}, ease: "sine.inOut" }, ${driftStart.toFixed(3)});`);
    lines.push(`tl.to("#${media.id}", { x: ${(-media.driftX * 0.65).toFixed(3)}, y: ${(-media.driftY * 0.65).toFixed(3)}, scale: ${Math.max(0.996, 2 - media.scale).toFixed(3)}, duration: ${(driftDuration * 0.34).toFixed(3)}, ease: "sine.inOut" }, ${(firstDriftEnd + 0.012).toFixed(3)});`);
    lines.push(`tl.to("#${media.id}", { x: 0, y: 0, scale: 1, duration: ${(Math.max(0.2, driftDuration * 0.32 - 0.024)).toFixed(3)}, ease: "sine.inOut" }, ${secondDriftEnd.toFixed(3)});`);
    if (fadeOutAt !== null) {
      lines.push(`tl.to("#${media.id}", { opacity: 0, duration: 0.42, ease: "power1.inOut" }, ${fadeOutAt.toFixed(3)});`);
    }
  }
  return lines.join("\n");
}

function buildHtml(spec) {
  const duration = spec.meta.duration;
  return `<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>${esc(spec.meta.title)}</title>
    <script src="./gsap.min.js"></script>
    <style>
${sharedCss}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="editorial-card-video" data-start="0" data-width="1920" data-height="1080" data-duration="${duration}">
${liveMediaElements(spec)}
${spec.scenes.map((scene, idx) => sceneMarkup(scene, idx, duration)).join("\n")}
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
${buildTimeline(spec)}
      window.__timelines["editorial-card-video"] = tl;
    </script>
  </body>
</html>
`;
}

function writeProject(spec) {
  ensureDir(projectRoot);
  prepareFirstFrameFallbacks(spec);
  copyAssets();
  fs.writeFileSync(path.join(projectRoot, "index.html"), buildHtml(spec));
  fs.writeFileSync(
    path.join(projectRoot, "README.md"),
    `# Editorial Card Video Project\n\nGenerated from \`${path.relative(projectRoot, specPath)}\` by \`scripts/generate_editorial_card_video.mjs\`.\n\n- Canvas: 1920x1080\n- FPS: 24\n- Duration: ${spec.meta.duration}s\n- BGM: ${bgmDescription(spec.meta.bgm)}.\n`,
  );
}

function bgmDescription(bgm = {}) {
  if (bgm.mode === "external-window" && bgm.file) {
    return `external BGM window ${bgm.start ?? 0}s-${bgm.end ?? "end"}s from ${bgm.file}`;
  }
  return "self-generated ambient tone, no reference audio reused";
}

function generateFallbackBgm(duration) {
  const audioDir = path.join(outDir, "audio");
  ensureDir(audioDir);
  const bgmPath = path.join(audioDir, "self_generated_editorial_ambient_bgm.wav");
  const filter = `[0:a]volume=0.050[a0];[1:a]volume=0.028[a1];[2:a]volume=0.018[a2];[a0][a1][a2]amix=inputs=3:duration=first,afade=t=in:st=0:d=0.8,afade=t=out:st=${Math.max(0, duration - 0.9).toFixed(2)}:d=0.9,loudnorm=I=-24:TP=-2:LRA=11[out]`;
  sh("ffmpeg", [
    "-y",
    "-f", "lavfi", "-i", `sine=frequency=220:duration=${duration}:sample_rate=48000`,
    "-f", "lavfi", "-i", `sine=frequency=329.63:duration=${duration}:sample_rate=48000`,
    "-f", "lavfi", "-i", `anoisesrc=color=pink:amplitude=0.02:duration=${duration}:sample_rate=48000`,
    "-filter_complex", filter,
    "-map", "[out]",
    "-ac", "2",
    "-ar", "48000",
    bgmPath,
  ]);
  return bgmPath;
}

function prepareBgm(duration, bgm = {}) {
  if (bgm.mode !== "external-window" || !bgm.file) {
    return generateFallbackBgm(duration);
  }

  const audioDir = path.join(outDir, "audio");
  ensureDir(audioDir);
  const source = path.resolve(bgm.file);
  const start = Number(bgm.start ?? 0);
  const end = Number(bgm.end ?? start + duration);
  const clipDuration = Math.max(0.1, end - start);
  const fadeIn = Number(bgm.fadeIn ?? 0.5);
  const fadeOut = Number(bgm.fadeOut ?? 1.0);
  const targetLufs = Number(bgm.targetLufs ?? -18);
  const sourceStem = path.basename(source, path.extname(source)).replace(/[^a-zA-Z0-9]+/g, "_").replace(/^_+|_+$/g, "");
  const lufsTag = String(Math.abs(Math.round(targetLufs))).padStart(2, "0");
  const outPath = path.join(audioDir, `${sourceStem}_${start.toFixed(1)}s_${end.toFixed(1)}s_lufs${lufsTag}.wav`);
  const filters = [
    `afade=t=in:st=0:d=${fadeIn.toFixed(3)}`,
    `afade=t=out:st=${Math.max(0, clipDuration - fadeOut).toFixed(3)}:d=${fadeOut.toFixed(3)}`,
    `loudnorm=I=${targetLufs}:TP=-2:LRA=11`,
  ];
  if (duration > clipDuration + 0.01) {
    filters.push(`apad=whole_dur=${duration.toFixed(3)}`, `atrim=0:${duration.toFixed(3)}`);
  }
  sh("ffmpeg", [
    "-y",
    "-ss", start.toFixed(3),
    "-t", clipDuration.toFixed(3),
    "-i", source,
    "-vn",
    "-af", filters.join(","),
    "-ac", "2",
    "-ar", "48000",
    outPath,
  ]);
  return outPath;
}

function renderAndMux(spec) {
  const renderDir = path.join(outDir, "renders");
  ensureDir(renderDir);
  const rawPath = path.join(renderDir, "editorial_card_video_only.mp4");
  const bgmPath = prepareBgm(spec.meta.duration, spec.meta.bgm);
  sh("npx", ["hyperframes", "render", projectRoot, "-o", rawPath, "-f", String(spec.meta.fps), "-q", "high", "--browser-timeout", "120"], {
    cwd: process.cwd(),
  });
  ensureDir(path.dirname(finalPath));
  sh("ffmpeg", [
    "-y",
    "-i", rawPath,
    "-i", bgmPath,
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "160k",
    "-ar", "48000",
    "-shortest",
    finalPath,
  ]);
  return { rawPath, bgmPath, finalPath };
}

const spec = readJson(specPath);
validateSpec(spec);
writeProject(spec);

if (shouldRender) {
  renderAndMux(spec);
}

console.log(JSON.stringify({
  spec: specPath,
  project: projectRoot,
  output: shouldRender ? finalPath : null,
  duration: spec.meta.duration,
}, null, 2));
