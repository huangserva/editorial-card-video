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

const outRoot = path.resolve(argValue("--out-dir", path.join(process.cwd(), "editorial-card-video-output", "guizang_cards")));
const liveMediaRoot = path.resolve(argValue("--live-media-dir", path.join(skillRoot, "assets", "card_media_pack")));
const projectRoot = path.join(outRoot, "projects");
const outputRoot = path.join(outRoot, "output");
const gsapSrc = path.resolve(argValue("--gsap", process.env.GSAP_PATH || path.join(skillRoot, "assets", "vendor", "gsap.min.js")));
const CARD_DURATION = 5.8;

const mediaFocus = {
  "quadrant_family_ai_panel_3x4.mp4": "face-top",
  "shenlao_rag_realui_3x4.mp4": "face-top",
  "boycat_close_story_cat_3x4.mp4": "face-top",
  "boycat_bedtime_reading_3x4.mp4": "center",
  "yamdrok_blue_hour_lake_3x4.mp4": "none",
  "yamdrok_prayer_flags_sunrise_3x4.mp4": "none",
  "yamdrok_aerial_mountain_lake_3x4.mp4": "none",
};

const focusObjectPosition = {
  "face-top": "center top",
  "center-top": "center 28%",
  "center": "center center",
  "none": "center center",
};

const cards = [
  {
    id: "gzc_home_brief",
    layout: "single",
    sources: ["quadrant_family_ai_panel_3x4.mp4"],
    focus: mediaFocus["quadrant_family_ai_panel_3x4.mp4"],
    issue: "VOL. 01 · HOME OPS",
    kicker: "HOME BRIEF",
    masthead: "AM",
    title: "全家动态",
    subtitle: "One screen daily family status.",
    lead: "日程、任务、三餐与学习反馈，先被整理成一张能读懂的家庭摘要。",
    aside: "像家庭晨报一样，把今天最重要的状态先压缩成一页。",
    list: [
      ["01", "周历条", "接孩子、钢琴课、足球训练按时间排好。"],
      ["02", "待办池", "完成项和未完成项分层显示。"],
      ["03", "学习反馈", "分数、进度和提醒自动归档。"],
    ],
    footer: "FAMILY AI · DAILY BRIEF · P.01",
  },
  {
    id: "gzc_morning_flow",
    layout: "triptych",
    sources: [
      "yamdrok_blue_hour_lake_3x4.mp4",
      "yamdrok_prayer_flags_sunrise_3x4.mp4",
      "yamdrok_aerial_mountain_lake_3x4.mp4",
    ],
    focus: "none",
    issue: "VOL. 02 · MORNING",
    kicker: "MORNING FLOW",
    masthead: "3X",
    title: "今日节奏",
    subtitle: "Three signals before breakfast.",
    lead: "把早晨最需要先看的三件事放进同一页，打开就知道今天怎么走。",
    aside: "三段动态材料并列，读法从左到右，节奏像一组生活索引。",
    wells: [
      ["01", "日程起点", "先确认接送与课程。"],
      ["02", "餐食提示", "菜单建议同步到本周。"],
      ["03", "出门前", "只保留必须行动项。"],
    ],
    footer: "SCHEDULE · MEALS · TASKS · P.02",
  },
  {
    id: "gzc_bedtime_note",
    layout: "single",
    sources: ["boycat_bedtime_reading_3x4.mp4"],
    focus: mediaFocus["boycat_bedtime_reading_3x4.mp4"],
    issue: "VOL. 03 · EVENING",
    kicker: "FAMILY NOTE",
    masthead: "PM",
    title: "睡前例行",
    subtitle: "Low-noise reminders for home.",
    lead: "轻提醒、低干扰，让家人用一眼确认下一步，而不是翻完整聊天记录。",
    aside: "夜灯、绘本和收尾提醒只保留一个动作入口。",
    list: [
      ["01", "明日安排", "把明早第一件事提前摆出来。"],
      ["02", "家务收尾", "未完成事项不打扰，只留入口。"],
      ["03", "安静提醒", "睡前只显示低噪音信息。"],
    ],
    footer: "ROUTINE · BEDTIME · P.03",
  },
  {
    id: "gzc_action_digest",
    layout: "dark-bleed",
    sources: ["shenlao_rag_realui_3x4.mp4"],
    focus: mediaFocus["shenlao_rag_realui_3x4.mp4"],
    issue: "VOL. 04 · ACTION",
    kicker: "ACTION DIGEST",
    masthead: "NOW",
    title: "待办收口",
    subtitle: "What is done, what is next.",
    lead: "今天做了什么、还差什么，放在深色页里一眼扫完。",
    aside: "深色满版承接行动状态，让完成和待处理更像一张现场记录。",
    list: [
      ["01", "倒垃圾 ✓", "已完成，不再重复提醒。"],
      ["02", "买菜 ✓", "和本周菜单自动关联。"],
      ["03", "缴水电 □", "保留为下一步行动。"],
    ],
    footer: "TASKS · CHECKLIST · P.04",
  },
  {
    id: "gzc_weekly_menu",
    layout: "text",
    issue: "VOL. 05 · MENU PLAN",
    kicker: "WEEK PLAN",
    masthead: "ED",
    title: "本周菜单",
    subtitle: "A small editorial memo for meals.",
    lead: "菜品、用时、偏好和购物清单写在同一页，菜单不再只是一串菜名。",
    aside: "菜单页保留编辑便签感，适合快速扫读和复用。",
    list: [
      ["01", "柠檬香草三文鱼", "适合周一，准备时间 18 分钟。"],
      ["02", "香辣小炒鸡", "适合周三，搭配青菜和米饭。"],
      ["03", "蔬菜意面", "适合周五，清冰箱也能做。"],
    ],
    footer: "MEALS · GROCERY · P.05",
  },
  {
    id: "gzc_learning_loop",
    layout: "dark-bleed",
    sources: ["boycat_close_story_cat_3x4.mp4"],
    focus: mediaFocus["boycat_close_story_cat_3x4.mp4"],
    issue: "VOL. 06 · EDUCATION",
    kicker: "LEARNING LOOP",
    masthead: "81",
    title: "学习反馈",
    subtitle: "Scores become a readable story.",
    lead: "分数、进度和提醒自动汇总，家长看到的是趋势，不是一堆零散消息。",
    aside: "学习反馈像一张夜间报告，保留分数，也保留提醒。",
    list: [
      ["01", "科学小测 81%", "得分 15/20，错题集中在实验题。"],
      ["02", "阅读进度", "睡前故事保持连续三天。"],
      ["03", "下次提醒", "周四复习，周五小测。"],
    ],
    footer: "EDU · PROGRESS · P.06",
  },
];

function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

function sh(cmd, args, opts = {}) {
  const result = spawnSync(cmd, args, {
    stdio: "inherit",
    cwd: opts.cwd || process.cwd(),
    env: { ...process.env, ...(opts.env || {}) },
  });
  if (result.status !== 0) {
    throw new Error(`${cmd} ${args.join(" ")} failed with exit ${result.status}`);
  }
}

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function sourcesFor(card) {
  return card.sources || (card.source ? [card.source] : []);
}

function objectPositionFor(source, fallback) {
  const focus = mediaFocus[source] || fallback || "center";
  return focusObjectPosition[focus] || "center center";
}

function videoTags(card) {
  return sourcesFor(card).map((source, idx) => {
    const focus = mediaFocus[source] || card.focus || "center";
    return `<video id="${esc(card.id)}-well-${idx}" class="clip live-well live-well-${idx}" src="./assets/${esc(source)}" data-start="0" data-duration="${CARD_DURATION}" data-track-index="${idx + 1}" data-focus="${esc(focus)}" muted playsinline preload="auto"></video>`;
  }).join("\n    ");
}

function numberedList(items = []) {
  return `<div class="note-list">
    ${items.map(([num, title, desc]) => `<div class="note-row">
      <div class="note-num">${esc(num)}</div>
      <div><div class="note-title">${esc(title)}</div><div class="note-desc">${esc(desc)}</div></div>
    </div>`).join("")}
  </div>`;
}

function sideNote(card, className = "") {
  if (!card.aside) return "";
  return `<aside class="side-note ${esc(className)} reveal">${esc(card.aside)}</aside>`;
}

function baseCss(card) {
  const dark = card.layout === "dark-bleed";
  const positions = sourcesFor(card)
    .map((source, idx) => `.live-well-${idx}{object-position:${objectPositionFor(source, card.focus)};}`)
    .join("\n");
  return `
    @font-face { font-family: "PingFang SC"; src: local("PingFang SC"); }
    @font-face { font-family: "Hiragino Sans GB"; src: local("Hiragino Sans GB"); }
    @font-face { font-family: "Songti SC"; src: local("Songti SC"); }
    @font-face { font-family: "Noto Serif SC"; src: local("Noto Serif SC"); }
    * { box-sizing: border-box; }
    html, body { margin: 0; width: 720px; height: 960px; overflow: hidden; background: #111; }
    #root {
      position: relative;
      width: 720px;
      height: 960px;
      overflow: hidden;
      color: ${dark ? "#f3efe6" : "#091418"};
      background:
        linear-gradient(90deg, rgba(9,20,24,0.045) 1px, transparent 1px) 48px 0 / 96px 100%,
        linear-gradient(180deg, rgba(9,20,24,0.038) 1px, transparent 1px) 0 68px / 100% 136px,
        radial-gradient(circle at 14% 13%, rgba(255,255,255,0.42), transparent 30%),
        radial-gradient(circle at 86% 72%, rgba(255,255,255,0.24), transparent 36%),
        ${dark ? "linear-gradient(140deg, #14120f, #080807 58%, #24211c)" : "linear-gradient(135deg, #f2efe6, #e8dfcf 64%, #f8f5ec)"};
      font-family: "PingFang SC", "Hiragino Sans GB", sans-serif;
    }
    #root::after {
      content: "";
      position: absolute;
      inset: 0;
      pointer-events: none;
      opacity: ${dark ? 0.22 : 0.18};
      mix-blend-mode: multiply;
      background-image:
        repeating-linear-gradient(0deg, rgba(9,20,24,0.035) 0 1px, transparent 1px 4px),
        repeating-linear-gradient(90deg, rgba(255,255,255,0.16) 0 1px, transparent 1px 5px);
      z-index: 20;
    }
    .issue {
      position: absolute;
      left: 46px;
      right: 46px;
      top: 34px;
      height: 30px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: "Courier New", monospace;
      font-size: 15px;
      line-height: 1;
      letter-spacing: 3.5px;
      font-weight: 800;
      color: ${dark ? "rgba(243,239,230,0.82)" : "#2d42a5"};
      border-bottom: 1px solid ${dark ? "rgba(243,239,230,0.22)" : "rgba(9,20,24,0.22)"};
      padding-bottom: 16px;
      z-index: 8;
    }
    .masthead {
      font-family: "Songti SC", "Noto Serif SC", serif;
      font-size: 40px;
      letter-spacing: 0.02em;
      font-weight: 500;
    }
    .kicker {
      font-family: "Courier New", monospace;
      color: ${dark ? "#f3efe6" : "#002ea6"};
      font-size: 18px;
      line-height: 1;
      letter-spacing: 6px;
      font-weight: 800;
      text-transform: uppercase;
    }
    .title {
      font-family: "Songti SC", "Noto Serif SC", serif;
      font-size: 62px;
      line-height: 1.04;
      letter-spacing: 0.03em;
      font-weight: 500;
      margin: 18px 0 0;
    }
    .subtitle {
      margin-top: 12px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 22px;
      font-style: italic;
      line-height: 1.1;
      color: ${dark ? "rgba(243,239,230,0.74)" : "#66645a"};
    }
    .lead {
      margin-top: 18px;
      width: 570px;
      font-family: "Songti SC", "Noto Serif SC", serif;
      font-size: 23px;
      line-height: 1.56;
      font-weight: 400;
      color: ${dark ? "rgba(243,239,230,0.86)" : "#252321"};
    }
    .side-note {
      position: absolute;
      z-index: 9;
      width: 156px;
      font-family: "Songti SC", "Noto Serif SC", serif;
      font-size: 17px;
      line-height: 1.58;
      font-weight: 400;
      color: ${dark ? "rgba(243,239,230,0.68)" : "rgba(37,35,33,0.72)"};
      border-left: 1px solid ${dark ? "rgba(243,239,230,0.24)" : "rgba(9,20,24,0.22)"};
      padding-left: 18px;
    }
    .live-well {
      position: absolute;
      object-fit: cover;
      opacity: 0;
      z-index: 3;
      background: #d8d0c2;
      border: 1px solid ${dark ? "rgba(243,239,230,0.26)" : "rgba(9,20,24,0.26)"};
      filter: saturate(0.92) contrast(0.98);
      will-change: transform, opacity;
    }
    ${positions}
    .note-list { position: absolute; z-index: 8; }
    .note-row {
      display: grid;
      grid-template-columns: 58px 1fr;
      gap: 18px;
      min-height: 68px;
      border-top: 1px solid ${dark ? "rgba(243,239,230,0.24)" : "rgba(9,20,24,0.22)"};
      padding: 16px 0 14px;
    }
    .note-num {
      font-family: "Courier New", monospace;
      color: ${dark ? "#f3efe6" : "#002ea6"};
      font-size: 18px;
      letter-spacing: 3px;
      font-weight: 800;
    }
    .note-title {
      font-size: 22px;
      line-height: 1.2;
      font-weight: 800;
    }
    .note-desc {
      margin-top: 5px;
      font-size: 15px;
      line-height: 1.45;
      color: ${dark ? "rgba(243,239,230,0.68)" : "#66645a"};
      font-weight: 600;
    }
    .footer {
      position: absolute;
      left: 46px;
      right: 46px;
      bottom: 34px;
      z-index: 8;
      border-top: 1px solid ${dark ? "rgba(243,239,230,0.26)" : "rgba(9,20,24,0.24)"};
      padding-top: 16px;
      font-family: "Courier New", monospace;
      font-size: 14px;
      letter-spacing: 3px;
      font-weight: 800;
      color: ${dark ? "rgba(243,239,230,0.76)" : "#66645a"};
      text-transform: uppercase;
    }
    .reveal { opacity: 0; }
  `;
}

function singleHtml(card) {
  return `
    <section class="issue reveal"><span>${esc(card.issue)}</span><span class="masthead">${esc(card.masthead)}</span></section>
    <main class="single-head">
      <div class="kicker reveal">${esc(card.kicker)}</div>
      <h1 class="title reveal">${esc(card.title)}</h1>
      <div class="subtitle reveal">${esc(card.subtitle)}</div>
      <p class="lead reveal">${esc(card.lead)}</p>
    </main>
    ${sideNote(card, "single-aside")}
    <div class="single-frame reveal"></div>
    ${numberedList(card.list)}
    <div class="footer reveal">${esc(card.footer)}</div>`;
}

function triptychHtml(card) {
  return `
    <section class="issue reveal"><span>${esc(card.issue)}</span><span class="masthead">${esc(card.masthead)}</span></section>
    <main class="trip-head">
      <div class="kicker reveal">${esc(card.kicker)}</div>
      <h1 class="title reveal">${esc(card.title)}</h1>
      <div class="subtitle reveal">${esc(card.subtitle)}</div>
      <p class="lead reveal">${esc(card.lead)}</p>
    </main>
    ${sideNote(card, "trip-aside")}
    <section class="trip-labels">
      ${(card.wells || []).map(([num, title, desc], idx) => `<div class="trip-copy reveal trip-copy-${idx}">
        <div class="note-num">${esc(num)}</div>
        <div class="note-title">${esc(title)}</div>
        <div class="note-desc">${esc(desc)}</div>
      </div>`).join("")}
    </section>
    <div class="footer reveal">${esc(card.footer)}</div>`;
}

function darkBleedHtml(card) {
  return `
    <div class="dark-overlay"></div>
    <section class="issue reveal"><span>${esc(card.issue)}</span><span class="masthead">${esc(card.masthead)}</span></section>
    <main class="bleed-head">
      <div class="kicker reveal">${esc(card.kicker)}</div>
      <h1 class="title reveal">${esc(card.title)}</h1>
      <div class="subtitle reveal">${esc(card.subtitle)}</div>
      <p class="lead reveal">${esc(card.lead)}</p>
    </main>
    ${sideNote(card, "bleed-aside")}
    ${numberedList(card.list)}
    <div class="footer reveal">${esc(card.footer)}</div>`;
}

function textHtml(card) {
  return `
    <section class="issue reveal"><span>${esc(card.issue)}</span><span class="masthead">${esc(card.masthead)}</span></section>
    <main class="text-head">
      <div class="kicker reveal">${esc(card.kicker)}</div>
      <h1 class="title reveal">${esc(card.title)}</h1>
      <div class="subtitle reveal">${esc(card.subtitle)}</div>
      <p class="lead reveal">${esc(card.lead)}</p>
    </main>
    <div class="menu-stat reveal"><span>3</span><em>recommended meals</em></div>
    <div class="reverse-note reveal">购物清单、用时、偏好一起回写到本周家庭计划。</div>
    ${numberedList(card.list)}
    <div class="footer reveal">${esc(card.footer)}</div>`;
}

function layoutCss(card) {
  if (card.layout === "single") {
    return `
      .single-head { position:absolute; left:46px; top:86px; right:46px; z-index:8; }
      .single-head .title { font-size:63px; line-height:1.08; letter-spacing:0.045em; }
      .single-head .subtitle { margin-top:12px; }
      .single-head .lead { width:430px; margin-top:17px; font-size:22px; line-height:1.58; }
      .single-aside { right:46px; top:215px; }
      .single-frame { position:absolute; left:46px; top:382px; width:628px; height:340px; z-index:2; background:#d7cfbf; border:1px solid rgba(9,20,24,0.22); }
      .live-well-0 { left:46px; top:382px; width:628px; height:340px; }
      .note-list { left:46px; right:46px; top:744px; }
      .note-list .note-row { min-height:50px; padding:8px 0 8px; }
      .note-list .note-title { font-size:21px; }
      .note-list .note-desc { font-size:13px; line-height:1.3; }
    `;
  }
  if (card.layout === "triptych") {
    return `
      .trip-head { position:absolute; left:46px; top:86px; right:46px; z-index:8; }
      .title { font-size:58px; line-height:1.08; letter-spacing:0.045em; }
      .subtitle { margin-top:12px; }
      .lead { width:430px; margin-top:17px; font-size:22px; line-height:1.56; }
      .trip-aside { right:46px; top:206px; }
      .live-well { top:332px; width:196px; height:384px; }
      .live-well-0 { left:46px; }
      .live-well-1 { left:262px; }
      .live-well-2 { left:478px; }
      .trip-labels { position:absolute; left:46px; right:46px; top:744px; display:grid; grid-template-columns:repeat(3,1fr); column-gap:20px; z-index:8; }
      .trip-copy { border-top:1px solid rgba(9,20,24,0.24); padding-top:13px; }
      .trip-copy .note-title { margin-top:10px; font-size:20px; line-height:1.22; }
      .trip-copy .note-desc { font-size:13px; line-height:1.36; }
    `;
  }
  if (card.layout === "dark-bleed") {
    return `
      .live-well-0 { left:0; top:0; width:720px; height:960px; border:0; filter:saturate(0.85) contrast(0.92) brightness(0.76); }
      .dark-overlay { position:absolute; inset:0; z-index:4; background:linear-gradient(180deg, rgba(5,5,4,0.58), rgba(5,5,4,0.28) 42%, rgba(5,5,4,0.74)); }
      .bleed-head { position:absolute; left:46px; top:96px; width:610px; z-index:8; }
      .title { font-size:66px; text-shadow:0 2px 18px rgba(0,0,0,0.25); }
      .lead { width:480px; line-height:1.56; }
      .bleed-aside { right:46px; top:224px; color:rgba(243,239,230,0.7); }
      .note-list { left:46px; right:46px; bottom:112px; }
      .note-row { background:rgba(9,8,7,0.44); padding-left:14px; padding-right:14px; backdrop-filter:none; }
    `;
  }
  return `
    .text-head { position:absolute; left:46px; top:92px; right:46px; z-index:8; }
    .title { font-size:68px; }
    .menu-stat { position:absolute; left:46px; top:382px; z-index:8; border-top:1px solid rgba(9,20,24,0.24); border-bottom:1px solid rgba(9,20,24,0.24); width:285px; height:220px; padding-top:28px; }
    .menu-stat span { display:block; font-family:"Songti SC","Noto Serif SC",serif; font-size:156px; line-height:.78; font-weight:500; color:#002ea6; }
    .menu-stat em { display:block; margin-top:20px; font-family:"Courier New",monospace; font-size:14px; letter-spacing:3px; font-style:normal; font-weight:800; color:#66645a; text-transform:uppercase; }
    .reverse-note { position:absolute; right:46px; top:404px; width:310px; min-height:176px; z-index:8; background:#0c0b0a; color:#efeee9; padding:30px 28px; font-family:"Songti SC","Noto Serif SC",serif; font-size:27px; line-height:1.35; }
    .note-list { left:46px; right:46px; top:650px; }
  `;
}

function htmlFor(card) {
  const body = card.layout === "single" ? singleHtml(card)
    : card.layout === "triptych" ? triptychHtml(card)
    : card.layout === "dark-bleed" ? darkBleedHtml(card)
    : textHtml(card);
  const liveMotion = sourcesFor(card).length ? `
    tl.to(".live-well", { opacity: 1, duration: 0.62, stagger: 0.12, ease: "power2.out" }, 0.06);
    tl.fromTo(".live-well", { y: 22, scale: 0.992 }, { y: 0, scale: 1, duration: 0.82, stagger: 0.12, ease: "power2.out" }, 0.04);
    tl.to(".live-well", { scale: 1.035, x: -7, y: -5, duration: 4.28, ease: "sine.inOut" }, 0.98);` : "";
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=720, height=960" />
  <script src="./gsap.min.js"></script>
  <style>
${baseCss(card)}
${layoutCss(card)}
  </style>
</head>
<body>
  <div id="root" data-composition-id="${esc(card.id)}" data-start="0" data-width="720" data-height="960" data-duration="${CARD_DURATION}">
    ${videoTags(card)}
    ${body}
  </div>
  <script>
    window.__timelines = window.__timelines || {};
    const tl = gsap.timeline({ paused: true });
${liveMotion}
    tl.fromTo(".reveal", { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.62, stagger: 0.075, ease: "power2.out" }, 0.18);
    tl.to(".note-list, .trip-labels, .footer", { y: -5, duration: 2.5, ease: "sine.inOut" }, 1.1);
    window.__timelines["${card.id}"] = tl;
  </script>
</body>
</html>`;
}

function renderCard(card) {
  const dir = path.join(projectRoot, card.id);
  const assets = path.join(dir, "assets");
  ensureDir(assets);
  ensureDir(outputRoot);
  if (!fs.existsSync(gsapSrc)) {
    throw new Error(`Missing GSAP vendor file. Pass --gsap or set GSAP_PATH: ${gsapSrc}`);
  }
  fs.copyFileSync(gsapSrc, path.join(dir, "gsap.min.js"));
  for (const source of sourcesFor(card)) {
    const mediaSource = path.join(liveMediaRoot, source);
    if (!fs.existsSync(mediaSource)) {
      throw new Error(`Missing live media source: ${mediaSource}`);
    }
    sh("ffmpeg", [
      "-y",
      "-stream_loop", "1",
      "-i", mediaSource,
      "-t", CARD_DURATION.toFixed(3),
      "-an",
      "-c:v", "libx264",
      "-crf", "18",
      "-preset", "medium",
      "-g", "1",
      "-keyint_min", "1",
      "-sc_threshold", "0",
      "-pix_fmt", "yuv420p",
      path.join(assets, source),
    ]);
  }
  fs.writeFileSync(path.join(dir, "index.html"), htmlFor(card));
  const raw = path.join(outputRoot, `${card.id}_raw.mp4`);
  const intra = path.join(outputRoot, `${card.id}_intra.mp4`);
  const key = path.join(outputRoot, `${card.id}_key.jpg`);
  sh("npx", ["hyperframes", "render", dir, "-o", raw, "-f", "24", "-q", "high", "--browser-timeout", "120"], { cwd: process.cwd() });
  sh("ffmpeg", [
    "-y",
    "-i", raw,
    "-an",
    "-c:v", "libx264",
    "-crf", "18",
    "-preset", "medium",
    "-g", "1",
    "-keyint_min", "1",
    "-sc_threshold", "0",
    "-pix_fmt", "yuv420p",
    intra,
  ]);
  sh("ffmpeg", ["-y", "-ss", "1.8", "-i", intra, "-frames:v", "1", "-q:v", "2", "-update", "1", key]);
  return { id: card.id, raw, intra, key };
}

ensureDir(projectRoot);
ensureDir(outputRoot);
const rendered = cards.map(renderCard);
fs.writeFileSync(path.join(outRoot, "manifest.json"), JSON.stringify({ cards, rendered }, null, 2));
console.log(JSON.stringify({ outputRoot, rendered }, null, 2));
