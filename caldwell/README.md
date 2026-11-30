# caldwell

Short vertical reels for Indian Creek Plaza (ICP) and Destination Caldwell (DC), built as HyperFrames templates.

This folder lives in a fork of `heygen-com/hyperframes`. Everything else in the repo is upstream HyperFrames and stays untouched, so the fork can keep pulling upstream updates without conflicts.

**This repository is public.** Anything committed here can be seen by anyone on GitHub. Keep credentials, tokens, private contact details and unapproved drafts out of it.

## What is here

| Path               | Holds                                                |
| ------------------ | ---------------------------------------------------- |
| `CLAUDE.md`        | The 12 house rules. Read first                       |
| `DESIGN.md`        | Fonts, colors, the verified safe band                |
| `briefs/`          | 1 Reel Brief per reel                                |
| `facts/`           | Verified facts, each with source and date checked    |
| `templates/`       | Reusable compositions. Built: `happening-now` (12 s) |
| `reels/`           | 1 folder per reel, copied from a template            |
| `log/reel-log.csv` | 3 numbers per reel                                   |
| `samples/`         | Frame sheets from test renders                       |
| `scripts/`         | Helpers (placeholder test clips)                     |

Planned templates: the-reveal, saturday-is-handled, the-handoff, the-moment, this-week, each in 12 s and 18 s cuts.

## Render the sample

Needs Node 22.19 or newer and FFmpeg.

```bash
caldwell/scripts/make-test-clips.sh caldwell/templates/happening-now
cd caldwell/templates/happening-now
npx hyperframes@0.10.2 check
npx hyperframes@0.10.2 render --output renders/happening-now-sample-12s.mp4
```

## Footage and large files

- Video files are ignored by `.gitignore` in this folder. Raw footage is too large for git: GitHub rejects files over 100 MB, and this repo's own guard rejects any plain file over 500 KB.
- Git LFS is the wrong tool here: LFS pushes to a fork count against the parent repository's storage, which belongs to the upstream project.
- Until a storage decision is made, footage and rendered masters live outside git, and each reel folder lists its clips by filename in its brief.

## Staying in sync with upstream

Only `caldwell/` is ours. Use GitHub's "Sync fork" button on `main` to pull upstream HyperFrames changes. Do not edit files outside this folder.
