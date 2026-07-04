# Lessons

These are production failures that should not be repeated.

## Static Contact Is Not Enough

A midframe screenshot can look correct while the card media is a frozen poster. Always add a moving-region strip or MAD check.

## Placeholder Blocks Are Not Completion

A correctly sized rectangle in a card well is not a finished live-card system. The card needs the actual video, focus crop, keyframe encoding, and contact evidence.

## Mechanism Without Template Looks Like a Knockoff

Only borrowing "a video in a card" is not enough. The accepted look depends on paper ground, Swiss editorial hierarchy, typography, gutters, issue lines, mastheads, list density, and measured color.

## Center Cover Crops Heads

Talking-head clips often fail under default center cover. Use `face-top` or prepare a better crop.

## Slow Motion Is Not A General Fix

Slow motion can make scenic clips smoother, but it kills talking-head cadence and can make people feel artificial. Record it as an option for scenery only, not a default.

## Live Media Needs Dense GOP

Sparse keyframes caused seek/freeze behavior in HyperFrames. Card clips should be encoded with short GOP, currently around 12 frames.

## Current Recipe Values May Move

The active production branch may still tune well size, dwell time, and entry rhythm. Keep scripts parameterized and sync from the recipe when asked.

## 2026-07-04: stackfix 修漂移引入卡面裁切/科学怪人卡(回归事故)

- 修"卡片随时间跑"时,可读区保护把卡槽尺寸改成动态计算,槽不再是3:4;固定3:4的卡片视频纹理cover填入变形槽 → 四边裁字(VOL→OL, 01→1, 顶部标题整块被吃)。
- 同时 fallback 卡面(旧版简化排版)与视频纹理(新版杂志排版)版式不一致,错位时两层各露一部分拼出"标题在卡底部"的科学怪人卡。
- Gate 也漏了:orch 初筛盯着"位置一致性"(本轮目标),没查卡面完整性(上轮已验项)。
- **规则化**: 槽比例锁死只准移位不准变形;fallback=视频首帧;QC增加卡面完整性四查(边缘字符/标题位置/双层一致/槽比例)+每轮回归全清单。修一个bug的那轮gate,恰恰要防它弄坏别的。
