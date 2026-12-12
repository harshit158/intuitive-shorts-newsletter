---
path: inference-engineering
day: 3
dot: 
status: drafted
published:
url:
---

# Day 3: The KV cache: O(N²) to O(N)

Week: 1 (Anatomy of a `generate()` call)
Builds on: day 2
Leads to: day 4
Core insight: without a cache, 1,000 tokens cost about 500,000 K/V projections per layer; with it, 1,000.

## Note

⚙ Inference Engineering · Week 1 ●●●○○○○ · 3/63

**Run the decode loop naively and step 1,000 recomputes the first 999 tokens.**

Attention at position t needs a key and a value for every position up to t. If each decode step feeds the full sequence back in, the model rebuilds K and V for every earlier token, every step.

Step t costs t projections, so N steps cost 1 + 2 + … + N ≈ N² ÷ 2.

> 1,000 tokens: about 500,000 K/V projections per layer without a cache, 1,000 with one. The gap grows with every token.

The fix: K and V for a past token never change (tomorrow: why), so compute each once, store it, and on every step project only the newest token and append its column. That store is the KV cache. Decode now really is one token per step, and the cost of the past drops from quadratic to linear.

The catch is that the cache has to live somewhere. Day 5 sizes it.

← 2/63 Prefill vs decode · → 4/63 Why only K and V

## Animation

Scene: `animations/src/days/day-03/scenes/day-03.tsx`. 16:9, 1920 x 1080, 30 fps, approximately 60–70 s, and a clean erase back to blank paper. The scene should feel like one continuous transformation: a single token becomes a growing sequence, the sequence becomes two competing decode machines, and the machines finally collapse into the shapes `O(N²)` and `O(N)`.

The animation begins with a concrete generation demonstration before introducing the abstract KV grid. Show the actual text tokens `The`, `model`, and `is` flowing into one decode-step model and producing the next token `thinks`. Add clear annotations for `tokens already seen` and `one decode step`, then transition into the attention-history sketch and the KV-cache comparison.

### Creative direction

Do not present the cache as a faster number first. Present it as a change in the *shape of work*. The viewer should watch identical blue diagonal work appear in both systems, then watch the no-cache system repeatedly paint red copies behind it while the cache simply reads the already-painted blue history.

The emotional arc is:

1. **Attention reaches backward.** A new token points to every earlier token.
2. **The naive loop relives the past.** The same K/V projections are visibly rebuilt in red.
3. **The cache turns history into memory.** Past entries stay blue and are read with a brief pulse.
4. **The picture explains the math.** A triangle transforms into a diagonal.
5. **The small demo expands.** The counters zoom from `36 vs 8` to `≈ 500,000 vs 1,000`.

Every process beat follows the same rhythm: caption first, a short pause for comprehension, work animation, counter update, then a brief visual rest. The caption is always the sentence the viewer should remember; the board is the proof.

### Presentation upgrade: make the cache feel like a change of physics

The impressive moment should not come from more objects or faster motion. It should come from the audience realizing that the two halves obey different rules. Treat the board as a live “memory map” rather than a static infographic:

- The **left machine is a replay machine**. Its red marks should arrive with a deliberate, mechanical rhythm, always rebuilding the past from left to right. Once a red cell appears, it stays behind as evidence of waste.
- The **right machine is a memory machine**. Its blue diagonal is permanent. Reads travel through existing entries as a restrained pulse, then disappear without leaving new marks. The cache should look calm because it does not need to recreate history.
- The **diagonal is the shared heartbeat**. Every step ends with one blue cell landing in both columns on the same visual beat. This repeated landing is more important than any individual caption.
- The **triangle should feel like an accumulation of regret**. Do not reveal all 28 red cells in a single flourish; let the viewer experience the first few repeats, then recognize the accelerating pattern.
- The **final transformation should be spatial**. When the demo scales to 1,000 tokens, keep the proof board stable and let the counters, arrows, and annotations imply that the same geometry continues beyond the page.

Use visual restraint as contrast: no camera shake, particles, glow, or decorative speed lines. The “wow” is the exact lockstep between new work, repeated work, and cached reads.

### Timing architecture

Use five named phases so the scene breathes instead of becoming one long grid fill. The exact frame counts belong in the shared timing tokens; these ratios are the pacing contract for the implementing agent:

| Phase | Approx. share | Viewer experience | Required landing image |
|---|---:|---|---|
| question | 12% | quiet, curious, one arrow reaching backward | attention is visibly looking into history |
| measurement | 14% | deliberate, instructional, ruled by hand | one cell has a clear meaning |
| collision | 42% | rhythmic, escalating, lockstep | triangle and diagonal grow together |
| revelation | 22% | spacious, high-contrast, almost still | shape explains the complexity |
| reset | 10% | orderly reversal, no abrupt cut | paper returns to frame-zero state |

Within each loop row, reserve the longest pause for the caption and the final blue landing, not for the red fill. The viewer should have time to predict the new diagonal cell before the machines execute. For rows 5–8, increase perceived momentum by shortening only the post-row rest while keeping the same readable left-to-right red sequence.

### Transition language

All transitions should be motivated by the concept currently being taught:

1. **Attention arrow → board:** the arrow endpoint becomes the first grid cell; do not cut away and reintroduce an unrelated board.
2. **Board construction → decode loop:** the temporary blue outline around cell `(1,1)` becomes the first permanent blue cell.
3. **Row → row:** the active token box and row label hand off attention to the next row; the prior row never resets.
4. **Loop → reveal:** stop the read pulse mid-air, let it resolve into stillness, then let the completed shapes speak before adding any formula.
5. **Demo → scale:** grow the meaning of the counters, not the physical board. The proof remains small enough to inspect while the claim becomes enormous.
6. **Scale → blank paper:** reverse the explanatory order: remove the scale claim, remove the labels, remove the work, then remove the board.

Avoid simultaneous rewrites of unrelated regions. At every transition, one visual object should clearly cause the next one.

### Non-negotiable visual truth

- Rows are decode steps `1..8`; columns are tokens `1..8`.
- One cell means “one token's K and V projected at one decode step.”
- Both systems compute the new diagonal cell in blue at the exact same moment.
- `NO CACHE` fills cells `1..t` on row `t`: 36 cells total.
- `KV CACHE` fills only cell `t` on row `t`: 8 cells total.
- Red means recomputation only. Blue means work computed once and kept.
- The right-side idle/read time is intentional. Never fill extra right-side cells to make the animation look busy.

### Scene setup

Use `Paper` and `Watermark` as the first static children. Draw directly on the dot grid; do not add outer cards or decorative frames. Use the existing two-column layout and keep the caption in its pale-yellow note patch beneath the board.

The initial composition is a quiet “empty notebook” state. Reveal the title and the two column headings first, then construct the board as if it is being ruled by hand:

| Region | Content | Motion |
|---|---|---|
| top-left | title: `THE COST OF REMEMBERING` | ink on once, then remain static |
| left board | `NO CACHE` | heading and underline reveal together |
| right board | `KV CACHE` | heading and underline reveal together, slightly after the left |
| each board top | labeled token boxes `x1 x2 x3 x4 x5 x6 x7 x8` | appear as a calm row; labels make each box's token identity explicit |
| each board body | 8 × 8 ruled grid | vertical rules first, horizontal rules second, row numbers last |
| each board bottom | `K/V projections` and a running counter | label writes once; value changes only when a row completes |
| below both boards | shared `Caption` | caption writes before every meaningful work beat |

The grid should be legible before any cell is filled. Use inactive `stroke` rules and step labels in `textMuted`. Keep the grid geometry centralized in `theme.layout.kv`: `n`, `cell`, `grid`, `gridLeft`, `gridTop`, `gridRight`, `gridBottom`, `cellX(i)`, `cellY(t)`, `tokenY`, `tokenSize`, `tokenGap`, `rowLabelX`, `counterY`, `counterWordX`, `counterValueX`, and `captionY`. The token row must hang exactly over the grid columns: `tokenSize + tokenGap = cell`.

### Detailed timeline

Durations below are editorial targets. Implement them with the shared `theme` timing tokens (`t.fast`, `t.draw`, `t.base`, `t.slow`, `t.hold`) rather than literal durations in the scene.

#### Act I — The question: attention looks backward

**Beat 0 — Blank paper to a single question.**

1. Hold the blank paper long enough to establish calm.
2. Ink the title `THE COST OF REMEMBERING` and its thin underline.
3. Show three actual input tokens: `The`, `model`, and `is`.
4. Draw the tokens into a central model block annotated `one decode step`, then draw the output token `thinks` leaving the model.
5. Annotate the input sequence as `tokens already seen`.
6. Write the caption: *generation feeds the sequence back, then predicts one new token*.
7. Let the arrows and labels settle, then erase only this generation demonstration while preserving the title and caption area.
8. Replace the caption with: *to write token t, attention reads K and V for tokens 1..t*.
9. Introduce a single token box `t` above a short horizontal run of three ghost token boxes. Draw one blue `FlowArrow` from the new token toward the history, then split the endpoint into small `K` and `V` labels. The arrow is the first explanation of “looks back”; do not start with the full grid.
10. Add a brief red “rebuild” echo behind the arrow, then immediately cross it out or rewind it. This foreshadows the waste without prematurely explaining the cache.
11. Let the arrow settle. Then erase only this temporary attention sketch, preserving the title and caption area, so the board can take over without a hard scene cut.

**Beat 1 — Turn the idea into a measurable cell.**

1. Replace the caption with: *one cell = K and V for one token, computed at one step*.
2. Reveal both column headings and rule the two grids.
3. In the first row of each grid, briefly outline the first cell in blue and connect it to token `x1` above it. The connection should make the row/column meaning explicit.
4. Write the step numbers `1..8` down the left side of each grid and the labeled token identities `x1..x8` across the top.
5. Let the outlined cell briefly expand into a tiny `K / V` pair, then collapse back into one cell. This is the only microscopic abstraction: it teaches that the cell represents a projection pair without filling the board with labels.
6. Keep the first cells empty after the explanation; the actual loop begins only after the board is understood.

#### Act II — The loop, shown in lockstep

For each step `t = 1..8`, use the exact order below. The caption must change before any cell changes. This creates a repeatable visual grammar and prevents the viewer from confusing narration with computation.

**Step preamble — announce the work.**

- For step 1, caption: *only token 1 exists, so both compute one projection*.
- For steps 2–8, caption: *no cache redoes tokens 1–(t-1); the cache reads them, then adds t*.
- Tint token `t` in both token rows with the light blue active treatment. Tint row label `t` blue for the duration of the step, then return it to `textMuted` after the row completes.
- Add a small, temporary blue emphasis to the diagonal destination cell `(t,t)` in both grids so the viewer knows where the new work will land.

**Step work — make the difference simultaneous, not sequential.**

1. On the left, for `t ≥ 2`, ink the prefix cells `(t,1)..(t,t-1)` in red. They should fill in a clear left-to-right sequence, like a machine replaying old work. Each red cell gets a compact `K/V` hatch or interior mark; avoid text inside every cell.
2. At the same time on the right, pulse the stored blue diagonal cells `(1,1)..(t-1,t-1)` with a short read treatment. The pulse travels from old entries toward the current row, but it must not create new cells or change their colour.
3. Make the two operations briefly “race” toward the same destination: red marks advance across the old prefix while the blue read pulse advances down the stored diagonal. The race must resolve in favour of neither side; both arrive at the new token together.
4. After the prefix/read begins, fill `(t,t)` blue in both columns on the same frame. This is the visual invariant: the newest token costs one projection in either design.
4. Update the counters only when the blue diagonal cell finishes. Left totals: `1, 3, 6, 10, 15, 21, 28, 36`; right totals: `1, 2, 3, 4, 5, 6, 7, 8`.
5. Leave a short hold after each row. The red prefix should remain visible; the right-side diagonal should remain quiet after its read pulse. The contrast must accumulate rather than reset after every step.

**Step-specific staging for emphasis.**

- **Step 1:** make both cells appear together. No red work and no read pulse; this establishes that the systems begin identically.
- **Step 2:** use the first obvious split: one red repeat on the left, one read pulse on the right, then two matching blue diagonal cells.
- **Step 3:** briefly pause after the left prefix is red so the repeated cell can be recognized before the right pulse resolves.
- **Step 4:** use a slightly stronger blue diagonal completion; this is the midpoint where the left is visibly heavier than the right.
- **Steps 5–7:** compress only the caption hold if needed, never the cell order. The triangle should accelerate naturally because more red cells are being drawn in each row.
- **Step 8:** slow the final row completion. Let the last red prefix finish, then land both final blue cells together and hold on the completed shapes.

#### Act III — The reveal: shape beats arithmetic

**Beat 10 — Freeze the evidence.**

1. Caption: *same new token, different treatment of the past*.
2. Stop all pulses and motion. Hold the complete lower triangle and bare diagonal side by side.
3. Draw a restrained blue bracket or `FlowArrow` from the right diagonal toward the cache heading, and a red bracket from the left triangle toward the no-cache heading. These should clarify the shapes, not decorate them.
4. Add a temporary vertical “present step” marker at the final row, then sweep it upward and back down once. On the left it crosses many red cells; on the right it crosses only one blue cell. Erase the marker immediately after the comparison. This turns the static shapes into a final experiment without adding another data structure.

**Beat 11 — Name the triangle.**

1. Caption: *no cache: 36 projections for 8 steps; 28 are repeats*.
2. Tint only the 28 red cells and the left counter `36` with `accentAlt`; leave the eight blue diagonal cells blue.
3. Briefly trace the red triangle's outer hypotenuse with a heavier red sketch line. The line should reveal the triangular growth pattern and then settle, not orbit or bounce.
4. As the trace reaches the bottom row, write a compact `1 + 2 + ... + 8` beside the left counter before resolving it into `36`. The formula should feel discovered from the shape, not pasted onto it.

**Beat 12 — Name the diagonal.**

1. Caption: *with the cache: 8 projections, each computed once*.
2. Let the right diagonal cells pulse once in a single top-to-bottom read of the completed cache.
3. Tint the right counter `8` with `accent` and leave the left triangle visible but visually secondary.
4. Trace the diagonal once from `(1,1)` to `(8,8)` and write `1 each step` at its endpoint. The trace should be shorter and calmer than the triangle trace, making the complexity contrast physical.

#### Act IV — Transform the demo into scale

**Beat 13 — Expand the counters, not the grid.**

1. Caption: *the pattern does not stay small*.
2. Keep the 8 × 8 proof board fixed. Cross-fade the left counter `36` into `≈ 500,000` and the right counter `8` into `1,000`.
3. Use mono styling for both values. The left value writes in red; the right value writes in blue. Do not animate the grid into a 1,000 × 1,000 literal board.
4. Add a short red `1 + 2 + ... + 1,000` annotation near the left counter and a blue `1 each step` annotation near the right counter. These are explanatory marks and should be erased before the final reset.
5. Let the left value briefly overshoot through `36 → 500,500 → ≈ 500,000`, while the right takes the direct route `8 → 1,000`. Keep this as a controlled type/counter transition, not a bouncing number animation; the overshoot communicates that the displayed approximation is deliberate.

**Beat 14 — The transformation sentence.**

1. Caption: *1,000 tokens: about 500,000 vs 1,000*.
2. On the left, hatch the triangle once more from top to bottom, with no new cells. On the right, draw a single blue continuation arrow along the diagonal and stop at `1,000`.
3. Add a final two-part caption emphasis: first underline `about 500,000`, then underline `1,000`. The underlines must appear one after the other, giving the viewer a last comparison path from left to right.
4. Hold the two values and the two shapes together for `t.hold`. This is the thumbnail frame of the lesson: triangle versus diagonal, red repeats versus blue memory.

#### Act V — Clean loop

**Beat 15 — Erase by undoing the argument.**

1. Erase the scale annotations first.
2. Cross-fade the large counters back to their small demo values, then erase all active cells row-by-row from bottom to top. The diagonal should disappear in the same reverse order as the triangle's blue spine; do not leave a stray cell.
3. Erase the step labels and token boxes, then the grid rules, then the two headings and title underline.
4. Erase the caption with `Caption.erase(...)`, including its note patch and rewound text.
5. End with only static paper and watermark, matching frame 0 exactly.

### Layout and colour contract

- Use `accent` blue for new work and retained cache entries.
- Use `accentAlt` red only for recomputed prefixes and the no-cache scale value.
- Use `stroke` for inactive grid rules and `textMuted` for inactive step labels.
- Token boxes are lightly blue when active in both columns; a token is never “free” merely because the cache exists.
- Use `font.hand` for title, caption, and explanatory words. Use `font.mono` for token numbers, step numbers, formulas, and counters.
- The caption is the only note-like surface. Do not add a `SummaryLabel` that repeats the caption.
- All positions, sizes, colours, stroke weights, and timing values come from `theme`; the scene plan is intentionally implementation-ready without introducing new scene-local constants.

### Implementation notes for the next agent

- Scene path: `animations/src/days/day-03/scenes/day-03.tsx`.
- Build the repeated board geometry per column; a Motion Canvas node must have one parent.
- Ink grid rules as two groups: all verticals first, then all horizontals. This makes the table feel intentionally ruled.
- Keep only 44 active cell nodes: 36 left cells and 8 right cells. Empty grid positions are ruled background, not hidden cell nodes.
- Use `TokenRow`'s optional `size` / `gap` and `flowRange(...)` for the token-to-grid explanation and cache-read motion. Use `TokenBox`'s optional `size` for the compact token row.
- Use `Caption.erase(...)` for the final reset so the note patch and text rewind cleanly.
- Do not use bare `Rect`, `Line`, or `Spline` for visible marks. Use the existing sketch primitives and the shared `Panel`, `Paper`, `Watermark`, `FlowArrow`, `Hachure`, and `Caption` components.
- No decorative particles, idle bobbing, camera shake, or animated wobble. Every movement must explain attention, recomputation, storage, reading, or scale.

### Verification checklist

1. Run `cd animations && make start` and open `day-03` in the picker.
2. Confirm the setup can be paused after the attention arrow and the cell explanation without the board becoming ambiguous.
3. Scrub each loop step: caption changes first; token activates; left red prefix and right read pulse run together; both blue diagonal cells land together; counters update after completion.
4. Confirm the final demo board is exactly 36 left cells versus 8 right cells, with 28 red repeats and 8 blue diagonal cells in each column.
5. Confirm the large reveal reads `≈ 500,000` versus `1,000` without attempting to render 1,000 physical cells.
6. Play to the last frame and confirm it is blank paper plus watermark, visually matching frame 0.
7. Do not use `npx tsc --noEmit` as a success signal; it is broken repo-wide by the pre-existing Motion Canvas declaration export issue.
