# caldwell: house rules

Read this at the start of every session. Reels for Indian Creek Plaza (ICP) and Destination Caldwell (DC).
Claude drafts. The marketing manager approves. A person posts.

This repository is public. Keep credentials, tokens, private contact details and unapproved drafts out of it.

## The 12 rules

1. Build only from a filled 10-line Reel Brief in `briefs/`, a template name, and a clip list.
2. On-screen facts come only from `facts/`, each with its source and the date it was checked. A fact that is missing stays a placeholder and gets flagged.
3. Real footage for the place, its people and its businesses. Generated graphics for type and shapes only. (House rule proposed to the marketing manager. Treat as binding until answered.)
4. Master: 1080x1920, 30 fps, H.264. Natural sound only. Zero music. Zero generated voice. Music is added inside each app.
5. Frame 0 shows the caps hook with a deadline, over a shot that is already moving.
6. Reading holds: about 0.5 s plus 0.3 s a word. The fact card holds 3 s. The send line holds 2 s or more.
7. 1 emotion, 1 pull, 1 business named, 1 face with a name. Send line on the last shot. The last shot is the first shot again.
8. All words inside the safe band (see `DESIGN.md`) and readable with the sound off.
9. ICP voice: warm, playful, hometown. Leave out: magical, unforgettable, don't miss, hidden gem.
10. Effects budget per reel: 1 transition family and 1 type style.
11. Before reporting: run `npx hyperframes check`, look at the snapshot sheets, run the Masterclass section 8 list, and name the likeliest drop-off point.
12. Version 1 goes to the marketing manager. A third revision is the signal to ship or drop.

## Footage and privacy

- Edits live in this folder. Video stays private: clips and masters never go in git (`.gitignore` covers `assets/`, `renders/` and video files). See `README.md` for where they live and why.
- Zero real plaza footage enters a Claude session until the manager answers the open data question. Until then, use `scripts/make-test-clips.sh`.
- Filming: the plaza and the downtown shops are public places. Anyone there may appear in a reel, kids and teens included. No separate clearance step. Every post still goes through the marketing manager.
- Work only inside `caldwell/`. Every other path in this repo is upstream HyperFrames.

## Layout

```
briefs/      1 Reel Brief per reel
facts/       verified facts, each with source and date checked
templates/   reusable compositions (built: happening-now, motion-kit, ice-look, ice-pair)
reels/       1 folder per reel, copied from a template
log/         reel-log.csv, 3 numbers per reel
samples/     frame sheets from test renders
scripts/     helpers (test clips)
```

## Make a reel

1. Copy `templates/<name>/` to `reels/<YYYY-MM-DD>-<slug>/`.
2. Put the selects in that folder's `assets/`. Re-encode phone clips first: `ffmpeg -i in.mov -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -r 30 -g 30 -c:v libx264 -crf 18 -c:a aac out.mp4`.
3. Write `variables.json` from the brief and `facts/`.
4. `npx hyperframes@0.10.2 check`, then `npx hyperframes@0.10.2 snapshot --review`, then `npx hyperframes@0.10.2 render --variables-file variables.json --output renders/<slug>-v1.mp4`.

Every reel's motion (springs, motion blur, masked type, the 1 seam, chat threads) comes from `templates/motion-kit/`. Read its README before animating anything.

HyperFrames rules for writing compositions are in each template's own `CLAUDE.md`. CLI telemetry is switched off in this workspace (`npx hyperframes telemetry disable`); keep it off.
