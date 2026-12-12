---
path: inference-engineering
day: 8
dot: 
status: drafted
published:
url:
---

# Day 8: The serving data path: disk → CPU → GPU

Week: 2 (Hardware reality, where time goes)
Builds on: day 7 (tokens, not words)
Leads to: day 9 (arithmetic intensity is batch size)
Core insight: Weights move from storage to host RAM, then GPU HBM; each decode step moves weights and KV cache through HBM to the tensor cores. H100: 989 TFLOP/s ÷ 3.35 TB/s ≈ 295 FLOPs per byte, so the slowest link sets latency.

## Note

⚙ Inference Engineering · Week 2 ●○○○○○○ · 08/63

**A generated token takes a journey through four different memories and compute stages.**

When a model starts, its weights are read from storage into CPU memory, then copied across the bus into GPU HBM. The first prompt pass can finally use those weights on the tensor cores.

Decode is different. For every new token, the GPU reads the weights again from HBM, reads the growing KV cache, and runs another matrix-vector step. The tensor cores may be capable of enormous compute, but they cannot work on bytes that have not arrived.

For an H100, peak tensor compute is 989 TFLOP/s and HBM bandwidth is 3.35 TB/s. Their ratio is a useful roofline: how much work must each byte do before compute, rather than memory traffic, becomes the limit.

> 989 TFLOP/s ÷ 3.35 TB/s ≈ 295 FLOPs per byte.

So-what: at batch 1, serving is often a data-movement problem disguised as a compute problem. Day 9 turns that ratio into arithmetic intensity.

← 07/63 Tokens, not words · → 09/63 Arithmetic intensity is batch size

## Animation storyboard

This section is an implementation reference and is not part of the Substack Note. It is written so that an implementer can build the scene without making any design decisions. If something here conflicts with `.github/skills/motion-canvas-animation`, the skill wins; flag the conflict instead of improvising.

---

### Part A: The teaching idea (read this first, do not animate it literally)

#### The misconception we are fixing

Most viewers believe that "the GPU is slow because the maths is hard". The truth for decode is the opposite: **the maths is nearly free. The time goes into moving bytes to the place where the maths happens.**

#### The metaphor (sets the intent, never drawn)

> Imagine the fastest reader in the world. Before each word they write, they must reread the whole 13.5 GB book plus all their notes so far.
> The book was carried from the basement (disk) to the hallway (CPU RAM) to the desk (GPU HBM) **once**, when the reader sat down.
> After that, the book never leaves the desk. But to write each word, every page has to pass under the reader's eyes (HBM → tensor cores).
> The reader's brain can think 295 times faster than their eyes can turn pages. So writing a word takes as long as reading the book. The brain just waits.

This metaphor is the intent behind every visual choice below. **Do not draw a book, a reader, or any illustration.** The style allows only sketch primitives. The metaphor becomes:

| Metaphor | On screen |
|---|---|
| The book | Blue resident bundle `13.5 GB` |
| The notes so far | Red resident bundle `KV`, which grows after each token |
| Carrying the book in once | One bundle that *moves and settles*: disk → CPU RAM → HBM, with the label `once` |
| Pages passing under the eyes | A fresh hatched *copy* (a packet) leaves HBM and is consumed by the tensor cores, every token. The originals never move |
| The brain waiting | A to-scale time bar: a long red "moving bytes" segment and a 4 px blue "maths" sliver |

#### The four ideas the viewer must leave with (one per teaching beat)

1. **Bytes live far from the maths.** There are three hops: disk → CPU RAM → GPU HBM → tensor cores (Beat 1).
2. **Loading happens once.** The bundle physically travels and settles in HBM (Beat 2).
3. **Decode rereads everything for every token.** The originals stay put, a copy streams to the cores each time, and the tally counts up (Beat 3).
4. **The cores are 295× hungrier than HBM can feed them.** At batch 1, a token is mostly waiting (Beats 4 and 5).

#### The key contrast is in the motion grammar

- **Load = the object moves.** The *same* bundle slides from box to box and settles.
- **Decode = a copy streams.** A *new* packet is born at the HBM exit, rides the arrow, and is erased on arrival. The resident bundles never move.

Never mix these two grammars. If the resident weights move during decode, or if a packet is used during load, the lesson breaks.

#### Why the time bar is exactly 295 : 1 (verify, do not change)

At batch 1 in fp16, each parameter is 2 bytes and is used in 2 FLOPs (one multiply-add). That gives about **1 FLOP per byte**.

- Read time = bytes ÷ 3.35 TB/s. For 13.5 GB that is about 4.03 ms.
- Maths time = FLOPs ÷ 989 TFLOP/s. For 13.5 GFLOP that is about 0.0137 ms.
- Ratio = (989 ÷ 3.35) × (1 byte per FLOP) ≈ **295**.

So the bar's red : blue length ratio is the same 295 as the formula. That is the point: the formula and the picture are the same number. The bar ignores KV bytes, which only make reading longer, so 295 : 1 is the *optimistic* case. **Do not print the ms values or "<1%" on screen.** Those belong to Days 11 and 9. Day 8 shows the shape only.

---

### Part B: Global visual contract

- **Format:** 1920 × 1080, 30 fps, loops. The origin is the canvas centre and +y points down. All coordinates below are in this space, the same as `Panel`'s content space.
- **Static from frame 0:** `<Paper />` then `<Watermark />`, added first. Never animated.
- **Everything else** lives inside one `Panel` (title `THE SERVING DATA PATH`, `width={layout.columns.full}`), so `panel().reset()` erases the whole scene in one move.
- **Colour roles. These are fixed and there is no third hue. Do not use `ok`/`warn`.**
  - `palette.accent` (blue pen) = the weights, and anything about maths/compute: the weight bundle, load arrows, `once` labels, weight packet half, active stage outlines, the cores hatch flash, `989 TFLOP/s`, the maths sliver, and the `maths` callout.
  - `palette.accentAlt` (red pen) = the KV cache, the per-token decode traffic, and the bottleneck: the KV bundle, KV packet half, decode arrow, `every token`, the tally `×n`, `3.35 TB/s`, the read time bar, and `moving bytes`.
  - `palette.stroke` (pencil) = inactive stage outlines.
  - `palette.text` = stage names, the formula, and `1 token`.
  - `palette.highlight` = one marker swipe behind `295 FLOPs/byte`, and nowhere else.
- **Fonts:** `hand` for words, `mono` for every number, unit, and tally. Sizes come from `font.size` only. Annotations use `label`, and `small` is used only inside bundles.
- **Line-weight tiers:** add `tier` to `theme.ts` (see Part C) and use `tier.primary` for **exactly one** element, the bold decode arrow in Beat 4. Everything else is `tier.secondary` (`pen.ink`) or `tier.tertiary` (`pen.thin`).
- **Timing:** only `t.fast`, `t.draw`, `t.base`, `t.slow`, `t.hold`, and `easing`. No numeric durations, and no arithmetic on tokens (no `t.base * 2`).
- **Hatching policy:** hatching is used only for **in-flight packets**, the **cores compute flash**, and the **read time bar**. Resident bundles and stage boxes are outline-only, because their labels must stay readable. (The skill marks hatching as optional.)
- **Stage active rule:** a stage outline is blue **while the weight bundle sits in it** (DISK, CPU RAM) or **from the moment it starts doing work until the reset** (GPU HBM after the load, TENSOR CORES after the first packet). DISK and CPU RAM go back to pencil when the bundle leaves.

---

### Part C: Theme changes (`animations/src/theme.ts`)

1. Add a top-level `tier` next to `pen`. Derive it from `pen` (no new literals in the scene):

   ```ts
   const tier = {primary: pen.ink * 2, secondary: pen.ink, tertiary: pen.thin};
   // export: theme = { palette, pen, tier, font, layout, t, easing }
   ```

2. **Replace** the whole existing `layout.serving` block with the block below. Every derived value is computed, not hand-typed, so it cannot drift:

   ```ts
   // Day 8: four stages in one row. Upper lane = weights, lower lane = KV.
   // Decode packets ride the box centre line. Annotation rows A/B sit under the boxes.
   // A to-scale time bar (295 : 1) sits under the formula.
   const servingStageWidth = 270;
   const servingStageX = [-727, -242, 242, 727];
   const servingInset = 8;
   const servingWeightWidth = 170;
   const servingPacketWidth = 110;
   const servingRatio = 295; // 989 TFLOP/s ÷ 3.35 TB/s, at 1 FLOP per byte (batch 1, fp16)
   const servingRead = 1180;

   serving: {
     stageX: servingStageX,
     stageNames: ['DISK', 'CPU RAM', 'GPU HBM', 'TENSOR CORES'],
     stageY: -200,
     stageWidth: servingStageWidth,
     stageHeight: 200,
     stageLabelY: -340,
     arrowInset: servingInset,
     // Gap i sits between stage i and stage i + 1.
     gapStart: (i: number) => servingStageX[i] + servingStageWidth / 2 + servingInset,
     gapEnd: (i: number) => servingStageX[i + 1] - servingStageWidth / 2 - servingInset,
     gapCentre: (i: number) => (servingStageX[i] + servingStageX[i + 1]) / 2,
     // Upper lane: resident weights and the two load arrows.
     weightY: -240,
     weightWidth: servingWeightWidth,
     weightHeight: 52,
     // Lower lane: resident KV, which grows rightward from the weights' left edge.
     kvY: -155,
     kvLeft: servingStageX[2] - servingWeightWidth / 2,
     kvWidth: 80,
     kvHeight: 44,
     kvGrow: 30,
     kvLabelInset: 14,
     // Decode route and packets: the box centre line, gap 2 to the cores.
     decodeY: -200,
     packetWidth: servingPacketWidth,
     packetStartX:
       servingStageX[2] + servingStageWidth / 2 + servingInset + servingPacketWidth / 2,
     packetEndX: servingStageX[3],
     packetWeightY: -16,
     packetWeightHeight: 28,
     packetKvY: 13,
     packetKvHeight: 22,
     // Annotation rows under the boxes.
     rowA: -55,
     rowB: 10,
     // Formula, split in two so "295 FLOPs/byte" can be marked.
     formulaY: 100,
     formulaGap: 20,
     // To-scale time bar for one token.
     timeline: {
       y: 210,
       left: -540,
       read: servingRead,
       maths: servingRead / servingRatio, // ≈ 4 px
       height: 40,
       radius: 4,
       clipPad: 8,
       labelGap: 24,
       labelY: 275,
       calloutAt: [60, 65] as [number, number],
     },
     captionY: 390,
   },
   ```

   Put the `const servingX` helpers above `export const theme`, next to the other per-day constants. Keep `as number[]` / `as string[]` casts if the `as const` on `theme` makes the tuples read-only.

3. Do not touch any other theme block. Run the existing scenes that import `theme` to make sure that removing the old `serving` keys (`decodeLabelY`, `stepY`, `wallX`, …) breaks nothing. Only `day-08.tsx` uses them.

#### Derived positions the implementer should expect (for review, not for typing)

| Thing | Value |
|---|---|
| Stage boxes | x ∈ [-862, -592], [-377, -107], [107, 377], [592, 862]; y ∈ [-300, -100] |
| Gap 0 / 1 / 2 | x ∈ [-584, -385] / [-99, 99] / [385, 584]; centres -484.5 / 0 / 484.5 |
| Packet start / end centre | (440, -200) → (727, -200) |
| KV left edge | x = 157; widths 80 → 110 → 140 → 170 |
| Time bar | x ∈ [-540, 640], y ∈ [190, 230]; maths sliver at x = 644 |
| Formula | about 862 px wide, centred at x = 0, y = 100 |
| Caption | y = 390, about 355..425 tall at the longest line |

---

### Part D: Element inventory (every node, its exact props, and its initial state)

The z-order is the JSX order, top to bottom. Every element inside `Panel` must be **invisible at `panel().reveal()`**. Either use `drawn={false}`, InkText's default unwritten state, `scale 0`, or a zero-width clip mask. If anything shows up during the title reveal, that is a bug.

| # | Ref | Component | Props (all from theme) | Initial state |
|---|---|---|---|---|
| 1 | — | `Paper` | — | static |
| 2 | — | `Watermark` | — | static |
| 3 | `panel` | `Panel` | `title="THE SERVING DATA PATH"`, `width={layout.columns.full}` | hidden (Panel default) |
| 4 | `stages[0..3]` | `SketchRect` | `x=stageX[i]`, `y=stageY`, `width=stageWidth`, `height=stageHeight`, `radius=layout.model.radius`, `lineWidth=tier.secondary`, `stroke=palette.stroke`, `drawn={false}`. **Only `stages[3]` (TENSOR CORES) also gets `hatch={palette.accent}`** | undrawn |
| 5 | `stageLabels[0..3]` | `InkText` | `text=stageNames[i]`, `font="hand"`, `size="body"`, `fill=palette.text`, `x=stageX[i]`, `y=stageLabelY`, `align={0}` | unwritten |
| 6 | `loads[0..1]` | `FlowArrow` | `from=[gapStart(i), weightY]`, `to=[gapEnd(i), weightY]`, `stroke=palette.accent`, `lineWidth=tier.secondary`, `drawn={false}` | undrawn |
| 7 | `weightGroup` | `Node` | `x=stageX[0]`, `y=weightY` | — |
| 7a | `weightBox` (child of 7) | `SketchRect` | `width=weightWidth`, `height=weightHeight`, `radius=layout.token.radius`, `lineWidth=tier.secondary`, `stroke=palette.accent`, `drawn={false}`, **no hatch** | undrawn |
| 7b | `weightLabel` (child of 7) | `InkText` | `text="13.5 GB"`, `font="mono"`, `size="small"`, `fill=palette.accent`, `align={0}` at (0, 0) | unwritten |
| 8 | `kvBox` | `SketchRect` | `x=kvLeft`, `y=kvY`, `origin={[-1, 0]}`, `width=kvWidth`, `height=kvHeight`, `radius=layout.token.radius`, `lineWidth=tier.secondary`, `stroke=palette.accentAlt`, `drawn={false}`, **no hatch** | undrawn |
| 9 | `kvLabel` | `InkText` | `text="KV"`, `font="mono"`, `size="small"`, `fill=palette.accentAlt`, `x=kvLeft + kvLabelInset`, `y=kvY`, `align={-1}` | unwritten |
| 10 | `decode` | `FlowArrow` | `from=[gapStart(2), decodeY]`, `to=[gapEnd(2), decodeY]`, `stroke=palette.accentAlt`, `lineWidth=tier.secondary`, `drawn={false}` | undrawn |
| 11 | `decodeBold` | `FlowArrow` | same `from`/`to`/`stroke` as 10, `lineWidth=tier.primary`, `drawn={false}` | undrawn |
| 12 | `packets[0..2]` = `{node, w, k}` refs | `Node` (`node`) with two `SketchRect` children (`w`, `k`), built by `makePacket(refs)` (a factory called once per packet that returns JSX wired to that packet's three refs) | `x=packetStartX`, `y=decodeY`. Children: **(a)** `SketchRect` `y=packetWeightY`, `width=packetWidth`, `height=packetWeightHeight`, `radius=layout.token.radius`, `stroke=palette.accent`, `hatch=palette.accent`, `lineWidth=tier.secondary`, `drawn={false}`; **(b)** `SketchRect` `y=packetKvY`, `height=packetKvHeight`, the same but `stroke`/`hatch` = `palette.accentAlt` | undrawn, opacity 1 |
| 13 | `onceLabels[0..1]` | `InkText` | `text="once"`, `font="hand"`, `size="label"`, `fill=palette.accent`, `x=gapCentre(i)`, `y=rowA`, `align={0}` | unwritten |
| 14 | `everyLabel` | `InkText` | `text="every token"`, `font="hand"`, `size="label"`, `fill=palette.accentAlt`, `x=gapCentre(2)`, `y=rowA`, `align={0}` | unwritten |
| 15 | `tally` | `InkText` | `text="×1"`, `font="mono"`, `size="body"`, `fill=palette.accentAlt`, `x=gapCentre(2)`, `y=rowB`, `align={0}` | unwritten |
| 16 | `hbmBandwidth` | `InkText` | `text="3.35 TB/s"`, `font="mono"`, `size="body"`, `fill=palette.accentAlt`, `x=stageX[2]`, `y=rowB`, `align={0}` | unwritten |
| 17 | `corePeak` | `InkText` | `text="989 TFLOP/s"`, `font="mono"`, `size="body"`, `fill=palette.accent`, `x=stageX[3]`, `y=rowB`, `align={0}` | unwritten |
| 18 | `markNode` | `Node` | `y=formulaY`. A `Highlight` is added into it in the initial-state section (see Part E) | empty |
| 19 | `formulaLeft` | `InkText` | `text="989 TFLOP/s ÷ 3.35 TB/s ≈"`, `font="mono"`, `size="body"`, `fill=palette.text`, `y=formulaY`, `align={-1}` (x set in Part E) | unwritten |
| 20 | `formulaRight` | `InkText` | `text="295 FLOPs/byte"`, the same font/size/fill, `y=formulaY`, `align={-1}` (x set in Part E) | unwritten |
| 21 | `tokenLabel` | `InkText` | `text="1 token"`, `font="hand"`, `size="label"`, `fill=palette.text`, `x=timeline.left - timeline.labelGap`, `y=timeline.y`, `align={1}` | unwritten |
| 22 | `readMask` | `Rect` (**invisible clip mask only**: no fill, no stroke) | `clip`, `x=timeline.left - timeline.clipPad`, `y=timeline.y`, `offset={[-1, 0]}`, `width={0}`, `height=timeline.height + 2 * timeline.clipPad` (the pad keeps the outline wobble and overshoot from being clipped) | width 0 |
| 22a | `readBar` (child of 22) | `SketchRect` | `x={() => timeline.read / 2 + timeline.clipPad - readMask().width() / 2}` (keeps its centre fixed at `left + read/2` while the mask grows; children of a clip `Rect` sit relative to its centre, like `InkText`'s mask), `width=timeline.read`, `height=timeline.height`, `radius=timeline.radius`, `lineWidth=tier.secondary`, `stroke=palette.accentAlt`, `hatch=palette.accentAlt`, **`drawn={true}`** | fully drawn but hidden by the 0-width mask; hatch not yet shown |
| 23 | `movingLabel` | `InkText` | `text="moving bytes"`, `font="hand"`, `size="label"`, `fill=palette.accentAlt`, `x=timeline.left + timeline.read / 2`, `y=timeline.labelY`, `align={0}` | unwritten |
| 24 | `mathsSliver` | `SketchLine` | `points=[[left + read + maths, y - height/2 - 2], [left + read + maths, y + height/2 + 2]]` (all from `timeline`), `stroke=palette.accent`, `lineWidth=tier.secondary`, `drawn={false}` | undrawn |
| 25 | `mathsCallout` | `Callout` | `target={[left + read + maths, y]}`, `text="maths"`, `at={timeline.calloutAt}`, `color={palette.accent}`, `font="hand"`, `size="label"` | dot scale 0 (Callout default) |
| 26 | `caption` | `Caption` | `y={captionY}` | hidden |

Why the time bar uses a clip mask: `SketchRect`'s hatching is centred on the rect, so tweening `width` makes the hatch lines slide sideways (unwanted motion). A fully drawn, fully hatched bar revealed by a growing invisible mask reads as "time filling up" with no sliding.

---

### Part E: Initial-state section (runs once, after `view.add`, before any beat)

1. `kvBox().width(kvWidth)`. It is already the default, but state it explicitly so that a loop replay starts at 80 px.
2. Lay out the split formula from **measured** widths. Text width is available synchronously once the node is in the tree:

   ```ts
   const wL = formulaLeft().txt.width();
   const wR = formulaRight().txt.width();
   const startX = -(wL + formulaGap + wR) / 2;
   formulaLeft().x(startX);
   formulaRight().x(startX + wL + formulaGap);
   markNode().x(startX + wL + formulaGap + wR / 2);
   markNode().add(<Highlight ref={mark} width={wR} height={pen.marker} />);
   ```

   Do **not** pass `x` to `Highlight`. Its constructor centres itself with `x`, and any `x` prop overrides that. `Highlight` starts at `scale.x = 0` (invisible). `markNode` is earlier in z-order than the formula, so the marker sits behind the text.
3. No `waitFor` here. Frame 0 must be blank paper.

---

### Part F: Helpers (one per repeated operation; identical tweens every call)

```ts
// Caption narrates the state that is already on screen.
function* say(line: string, first = false) {
  if (first) { caption().setText(line); yield* caption().show(t.fast); }
  else yield* caption().swap(line, t.fast);
}

// One weight transfer: stage `from` -> stage `from + 1` along loads[from].
// INTENTIONAL SIMULTANEITY: the arrow, the bundle and the source stage going back
// to pencil all describe the same physical copy, so they share one all().
function* load(from: number) {
  yield* all(
    loads[from]().extend(t.base),
    weightGroup().position.x(stageX[from + 1], t.base, easing),
    stages[from]().tint(palette.stroke, t.base),
  );
  // Arrival bookkeeping, after the motion completes.
  yield* all(
    stages[from + 1]().tint(palette.accent, t.fast),
    onceLabels[from]().write(t.fast),
  );
}

// One decode step n (1-based). The originals in HBM never move.
function* decodeStep(n: number) {
  // packets[i] = {node, w, k}: three refs created by makePacket() (see Part D, row 12).
  const p = packets[n - 1].node();
  const w = packets[n - 1].w();
  const k = packets[n - 1].k();
  // 1. A copy is born at the HBM exit.
  yield* all(w.ink(t.fast), w.shade(t.fast), k.ink(t.fast), k.shade(t.fast));
  // 2. It rides the decode arrow into the cores.
  yield* p.position.x(packetEndX, t.base, easing);
  // 3. The cores consume it: the packet erases while the cores flash (intentional overlap).
  //    tint() is a no-op after step 1 but stays in, so every step is identical.
  yield* all(
    p.opacity(0, t.fast, easing),
    stages[3]().shade(t.fast),
    stages[3]().tint(palette.accent, t.fast),
  );
  yield* stages[3]().unshade(t.fast);
  // 4. Counter rule: the tally and KV growth update only after the step's motion is done.
  //    The new token's K/V is appended, so KV grows. Both are step-n bookkeeping, so they share one all().
  yield* all(
    tally().rewrite(`×${n}`, t.fast, palette.accentAlt),
    kvBox().width(kvWidth + n * kvGrow, t.fast, easing),
  );
}
```

The packets are three separate nodes from one `makePacket()` factory (a node has only one parent). Do not reuse one packet by resetting it, because `SketchRect` has no un-ink API.

---

### Part G: Beat-by-beat plan

Each beat is one top-level generator (`pathBeat`, `loadBeat`, `decodeBeat`, `ratioBeat`, `waitBeat`, `resetBeat`), called in order with `yield*`. Nothing runs outside these generators.

#### Beat 0: Blank paper (frame 0)

- **Purpose:** a clean loop start.
- **Visible:** Paper and Watermark only.
- **Entering / changing / exiting:** none.
- **State after:** blank dotted paper and the logo. Every Panel child is unwritten or undrawn, and the Panel opacity is at its default (hidden).
- **Guard:** if *anything* except paper and logo shows on frame 0, stop and fix it.

#### Beat 1: `pathBeat`, "Bytes live far from the maths"

| Step | Yield | Duration |
|---|---|---|
| 1 | `panel().reveal(t.slow)` (title fades in, underline inks) | `t.slow` |
| 2 | `all(...stages.map(s => s().ink(t.draw)), ...stageLabels.map(l => l().write(t.draw)))` (all four at once, a single pen sweep) | `t.draw` |
| 3 | `say('The weights start three hops from the maths.', true)` | `t.fast` |
| 4 | `waitFor(t.base)` (readable hold) | `t.base` |

- **Visible after:** title + underline, four pencil boxes, four names.
- **Entering:** title, underline, boxes, names, caption.
- **Changing / exiting:** none.
- **Persistent from here to the reset:** title, underline, boxes, names, caption note.
- **Guard:** no bundle or arrow is visible yet. All four names must be readable during the hold.
- **Intentional simultaneity:** all four boxes and names ink together (one layout landing, not four events).

#### Beat 2: `loadBeat`, "Loading happens once"

| Step | Yield | Duration |
|---|---|---|
| 1 | `all(weightBox().ink(t.draw), weightLabel().write(t.draw), stages[0]().tint(palette.accent, t.draw))` (the bundle appears in DISK, and DISK turns blue because it holds the weights) | `t.draw` |
| 2 | `load(0)`: DISK → CPU RAM, then `once` under gap 0 | `t.base` + `t.fast` |
| 3 | `load(1)`: CPU RAM → GPU HBM, then `once` under gap 1 | `t.base` + `t.fast` |
| 4 | `say('Start-up copies the weights to the GPU once.')` | `t.fast` |
| 5 | `waitFor(t.base)` | `t.base` |

- **Visible after:** the blue `13.5 GB` bundle at rest inside GPU HBM (upper lane), both blue load arrows, two `once` labels, the HBM outline in blue, and DISK and CPU RAM back to pencil.
- **Entering:** bundle, two arrows, two `once`.
- **Changing:** bundle x: -727 → -242 → 242. Stage tints: DISK blue → pencil, CPU RAM pencil → blue → pencil, HBM pencil → blue.
- **Exiting:** none. The bundle settles; it does not disappear.
- **Persistent from here:** load arrows, `once` ×2, resident weight bundle, blue HBM outline.
- **Guard:** `load(1)` starts only after `load(0)` has fully returned. The caption swaps only after the bundle is at rest in HBM.
- **Intentional overlap:** while it moves, the bundle passes over its own arrow on the same lane. The bundle rides the arrow.

#### Beat 3: `decodeBeat`, "Every token rereads everything"

| Step | Yield | Duration |
|---|---|---|
| 1 | `all(kvBox().ink(t.draw), kvLabel().write(t.draw))` (the prompt's KV appears under the weights in HBM) | `t.draw` |
| 2 | `all(decode().extend(t.base), everyLabel().write(t.base))` (the route and its name arrive together) | `t.base` |
| 3 | `say('Every token rereads the weights and the KV cache.')` | `t.fast` |
| 4 | `decodeStep(1)` | 3 × `t.fast` + `t.base` + 2 × `t.fast` |
| 5 | `decodeStep(2)` | same |
| 6 | `decodeStep(3)` | same |
| 7 | `waitFor(t.base)` | `t.base` |

- **Visible after:** everything from Beat 2, plus the red `KV` bundle at its widest (170 px, now as wide as the weights), the red decode arrow, `every token`, the tally `×3`, and the TENSOR CORES outline in blue with no hatch.
- **Entering:** KV bundle, decode arrow, `every token`, tally, three packets (each one is transient).
- **Changing:** the tally goes `×1` → `×2` → `×3`. KV width goes 80 → 110 → 140 → 170. The cores flash (hatch on, then off) three times. The cores outline turns blue on step 1.
- **Exiting:** each packet erases on arrival (opacity 0).
- **Persistent from here:** KV bundle, decode arrow, `every token`, tally `×3`, blue cores outline.
- **Must NOT change:** the resident weight bundle and the load arrows. If the blue `13.5 GB` bundle moves even 1 px during this beat, the lesson is broken.
- **Guard:** the tally and KV width update only after the packet has erased and the flash has cleared. Each step starts only after the previous one has fully returned.
- **Why the caption swaps before the steps:** the route and KV are already established, and the three steps that follow (≈ 9 s) are exactly what the caption narrates. This gives the most reading time.
- **Intentional overlaps:** (a) the packet rides over the decode arrow; (b) the packet fade and the cores flash overlap, because "consumed" and "computed" are one event; (c) the tally and KV growth update together, because both are step-n bookkeeping.

#### Beat 4: `ratioBeat`, "The cores are 295× hungrier"

| Step | Yield | Duration |
|---|---|---|
| 1 | `all(decodeBold().extend(t.draw), decode().opacity(0, t.draw, easing))` (the bold primary arrow replaces the thin one; both never show at full opacity together after this) | `t.draw` |
| 2 | `hbmBandwidth().write(t.draw)` (`3.35 TB/s` under HBM, red) | `t.draw` |
| 3 | `corePeak().write(t.draw)` (`989 TFLOP/s` under the cores, blue) | `t.draw` |
| 4 | `formulaLeft().write(t.slow)` | `t.slow` |
| 5 | `formulaRight().write(t.draw)` | `t.draw` |
| 6 | `mark().swipe(t.fast)` (yellow marker behind `295 FLOPs/byte`) | `t.fast` |
| 7 | `say('The cores can do 295 FLOPs for every byte that arrives.')` | `t.fast` |
| 8 | `waitFor(t.base)` | `t.base` |

- **Visible after:** everything from Beat 3, but the decode arrow is now the bold primary line. Add `3.35 TB/s` in row B under HBM, `989 TFLOP/s` in row B under the cores, and the full formula with the marker behind `295 FLOPs/byte`.
- **Entering:** bold arrow, two numbers, formula (two parts), marker.
- **Changing:** the thin decode arrow fades out as the bold one inks.
- **Exiting:** thin decode arrow (replaced, not removed from the meaning).
- **Persistent from here to the reset:** all of the above.
- **Guard:** the formula starts only after both numbers have been written, so the viewer has seen where each term lives on the path. The marker swipes only after the full formula is written.
- **Note:** the formula is a technical label in `palette.text`, and the caption is the spoken takeaway. Do not recolour the formula.

#### Beat 5: `waitBeat`, "At batch 1, a token is mostly waiting"

| Step | Yield | Duration |
|---|---|---|
| 1 | `all(tokenLabel().write(t.draw), readBar().shade(t.draw))` (the hatch is prepared while the bar is still masked at width 0; this is a deliberate hidden prep, so nothing new appears except `1 token`) | `t.draw` |
| 2 | `readMask().width(timeline.read + 2 * timeline.clipPad, t.hold, easing)` (the red bar fills left → right over the longest token: the wait) | `t.hold` |
| 3 | `movingLabel().write(t.draw)` | `t.draw` |
| 4 | `mathsSliver().ink(t.fast)` (the 4 px blue maths sliver at the right end) | `t.fast` |
| 5 | `mathsCallout().show(t.draw)` | `t.draw` |
| 6 | `say('At batch 1, a token is mostly waiting for bytes.')` | `t.fast` |
| 7 | `waitFor(t.hold)` (the final readable hold) | `t.hold` |

- **Visible after:** the complete explanation. The `1 token` label, the red hatched bar (1180 px), `moving bytes` under it, the blue sliver (4 px) at its right end, and the `maths` callout with a dot on the sliver, a leader down-right, and the label at about (716, 275).
- **Entering:** all of the above.
- **Changing:** the mask width goes 0 → 1196 (`read + 2 × clipPad`), which reveals the bar plus the clip padding on both sides. The bar itself never resizes.
- **Exiting:** none.
- **Guard:** the sliver inks only after the bar has finished filling. Reading must visibly come first, then the maths. The callout shows only after the sliver exists. The caption swaps only after the callout label is written.
- **Why `t.hold` for the bar and `t.fast` for the sliver:** the duration contrast reinforces the 295 : 1 length contrast. The length is to scale, and the durations are only symbolic.

#### Beat 6: `resetBeat`, loop-safe erase

| Step | Yield | Duration |
|---|---|---|
| 1 | `caption().erase(t.base)` | `t.base` |
| 2 | `panel().reset(t.base)` (fades the whole Panel, including the title, to paper) | `t.base` |

- **State after:** blank paper and logo, identical to frame 0.
- **Guard:** the reset ends the scene. Do not add anything after it. Motion Canvas replays the scene from frame 0, so the next loop starts with fresh nodes.

---

### Part H: Compact state ledger

| Beat | State before | Transition | State after | Guard |
|---|---|---|---|---|
| 0 | Scene mounted | none | Paper + logo only | Nothing else visible |
| 1 | Blank paper | Title; 4 boxes + names; caption | Inactive four-stage path | Names readable; no data yet |
| 2 | Inactive path | Bundle inks in DISK; moves → CPU → HBM; `once` ×2 | Weights resident in HBM; HBM blue | Second load waits for first |
| 3 | Weights resident | KV + route; 3 × (copy → cores → flash → tally, KV grows) | Tally `×3`; KV 170 px; cores blue | Resident weights never move; tally after motion |
| 4 | Three reads shown | Bold route; `3.35 TB/s`; `989 TFLOP/s`; formula; marker | Ratio 295 linked to the path | Formula after both numbers |
| 5 | Ratio visible | Bar fills (`t.hold`); sliver; callout | 295 : 1 time picture | Sliver after bar |
| 6 | Full explanation, held `t.hold` | Caption erase; Panel reset | Paper + logo only | Matches frame 0 |

Captions, in order (exact text, hand, ink, on the note):

1. `The weights start three hops from the maths.`
2. `Start-up copies the weights to the GPU once.`
3. `Every token rereads the weights and the KV cache.`
4. `The cores can do 295 FLOPs for every byte that arrives.`
5. `At batch 1, a token is mostly waiting for bytes.`

Approximate timeline at 30 fps, for review scrubbing:

| Boundary | Time | Frame |
|---|---|---|
| End of Beat 1 | 3.8 s | 114 |
| End of Beat 2 | 9.1 s | 273 |
| End of Beat 3 | 21.4 s | 642 |
| End of Beat 4 | 28.1 s | 843 |
| End of Beat 5 | 37.5 s | 1125 |
| End of Beat 6 / loop | 39.5 s | 1185 |

---

### Part I: Things that will go wrong if you are not careful

- **`createRefArray` entries are refs, not callables.** Use `xs.map(() => createRef<T>())` and call `refs[i]()`.
- **Packet children:** reach them only through the `{node, w, k}` refs wired by `makePacket()`. Never cast `node.children()`.
- **`Highlight` `x` override:** never pass `x`. Wrap it in `markNode`, as in Part E.
- **Hatch sliding:** never tween the width of a hatched `SketchRect`. KV is outline-only, so its width tween is safe. The time bar uses the clip mask.
- **`FlowArrow` jitter:** `decodeBold` has its own seeded wobble, so it will not trace `decode` exactly. That is why `decode` fades out while `decodeBold` inks. Do not leave both at full opacity.
- **Panel reveal leaks:** `readBar` is `drawn={true}`. It is invisible only because the mask width is 0. Do not give `readMask` any fill or stroke.
- **Primary tier:** only `decodeBold` uses `tier.primary`. The sliver, the bar outline, and all arrows are `tier.secondary`.
- **Caption emphasis:** do not mark caption text with `Highlight`, because it is invisible on the note. The captions here need no emphasis.
- **Verification:** `npx tsc --noEmit` is known to be broken in this repo. Verify with the Vite dev server (`cd animations && make start`, HMR, no error overlay) and visual inspection.
- **Do not edit the Note section** of this file, the theme blocks of other days, or shared components. If a component API is missing, stop and report it rather than adding a workaround in the scene.

---

### Part J: Review gate (check every item on the rendered canvas `canvas[width="1920"]`)

1. **Frame 0:** paper + logo only.
2. **The first frame of the title reveal:** no box, label, bar, marker, or callout dot leaks in.
3. **End of Beat 1:** four names centred over the boxes, with at least 12 px between each name and its box top. The title underline does not touch `DISK`.
4. **Mid `load(0)`:** the bundle is on the upper lane, riding the arrow. DISK is fading to pencil.
5. **End of Beat 2:** the bundle is fully inside the HBM box. `once` sits centred under gaps 0 and 1. HBM is blue, and DISK and CPU RAM are pencil.
6. **Mid `decodeStep(1)` motion:** the packet is on the centre line. The resident weights and KV are unmoved. The packet never overlaps the stage labels.
7. **The frame after each step's tally:** the tally reads `×n`, and the KV width is 80 + 30n. KV never pokes out of the HBM box (its right edge is ≤ 327 < 377).
8. **End of Beat 3:** `every token` (row A) and `×3` (row B) do not touch, and neither touches `3.35 TB/s` (which comes later, so check this in Beat 4).
9. **End of Beat 4:** row B reads `3.35 TB/s` · `×3` · `989 TFLOP/s` with clear gaps, and `989 TFLOP/s` stays inside x ≤ 880. The formula is centred, and the marker sits behind `295 FLOPs/byte` only. Only one bold line is visible.
10. **End of Beat 5:** the bar spans -540..640. The sliver is distinct from the bar's right edge. The `maths` callout label and `moving bytes` do not touch, and nothing touches the caption.
11. **The longest caption:** fully inside the 80 px margin, with no overlap of the time bar labels.
12. **Final frame:** identical to frame 0.

After the render passes this gate, set Day 8's animation status in `CURRICULUM.md` to `rendered`.
