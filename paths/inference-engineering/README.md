# Path: Inference Engineering

A 63-day path through LLM inference engineering, published as a series on the newsletter.

The path is for ML engineers who understand transformers but have never served one. It starts with what a single `generate()` call does and ends with running a fleet of engines against latency SLOs.

## Cadence

One Substack Note per day, each covering a single concept with a short animation. After every seven notes, one consolidated Substack post gathers the week into a longer piece.

| Week | Theme |
|------|-------|
| 1 | Anatomy of a `generate()` call |
| 2 | Hardware reality: where time goes |
| 3 | Batching: making decode worth it |
| 4 | Attention efficiency: the kernel view |
| 5 | Compression: fewer bytes, faster decode |
| 6 | Speculative and fast decoding |
| 7 | Distributed inference: beyond one GPU |
| 8 | Inside an inference engine |
| 9 | Production: SLOs, capacity, cost |

The full day-by-day list and status is in [CURRICULUM.md](CURRICULUM.md).

## Where things live

```
paths/inference-engineering/CURRICULUM.md      the plan: every day, its core insight, status
notes/inference-engineering/day-NN/            day-NN.md (the note) + media unique to it, e.g. carousel images
posts/week-NN-<slug>/post.md                   weekly consolidated post (renamed 0NN-<slug> once published)
assets/dots/<dot-id>/                          <dot-id>.svg, .png, .gif, from the frontend's `make dot`
templates/note.md, templates/weekly-post.md    starting points
```

Every day in `CURRICULUM.md` has a core insight: one concrete number or mechanism the note must land and the animation must make visible. Animations are dots in `intuitive-dots-frontend`; a note names its dot in frontmatter (`dot:`) and posts `assets/dots/<dot-id>/<dot-id>.gif` (or `.png` for a static dot). Media made for one note only, such as a carousel of images, lives in the note's own folder beside `day-NN.md`, not in `assets/dots/`: `make dot` keeps only one diagram per dot folder and deletes the rest.

## Writing a day

1. Copy `templates/note.md` to `notes/inference-engineering/day-NN/day-NN.md`.
2. Fill in the frontmatter, series tag line (`⚙ Inference Engineering · Day NN`), core insight, hook, concept and so-what. A note shows only its day number: never a week number, a position in the week or a total, because the curriculum can grow or shrink. Notes supports bold, italic, links, bullet lists and block quotes only, so formulas use `× ≈ →` in plain text and code lives in the animation.
3. Check that the note only relies on concepts from earlier days.
4. Build the dot's diagram in the frontend, then publish it there with `make dot ID=<dot-id> SVG=share/<dot-id>/diagrams/<name>.svg`.
5. Update the row in `CURRICULUM.md`.

## Writing a week

After seven notes, copy `templates/weekly-post.md` to `posts/week-NN-<slug>/post.md` and expand each note into a section. Weekly posts continue the existing `#NN |` numbering on the publication; give the folder its `0NN-` prefix when the number is assigned at publish time.
