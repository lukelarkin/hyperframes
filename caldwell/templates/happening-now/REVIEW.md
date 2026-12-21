# REVIEW: happening-now, 12 s sample (2026-11-30)

Rendered with 6 generated test clips. Zero real footage, zero real facts.

## Timeline

| Time        | Picture                                   | Type                                                                                       |
| ----------- | ----------------------------------------- | ------------------------------------------------------------------------------------------ |
| 0.0 to 2.2  | Shot 1, snap punch-in at 1.1              | Hook on screen at frame 0. Deadline chip at 0.3. Hook bridges the first cut, leaves at 2.4 |
| 2.2 to 3.8  | Shot 2                                    |                                                                                            |
| 3.8 to 5.0  | Shot 3, the spend moment, punch-in at 4.4 | Name tag 3.8 to 5.8                                                                        |
| 5.0 to 5.8  | Shot 4                                    |                                                                                            |
| 5.8 to 6.4  | Shot 5                                    |                                                                                            |
| 6.4 to 9.7  | Shot 6 under a dark scrim                 | Fact card, 4 lines, all readable by 6.8, held to 9.56                                      |
| 9.7 to 12.0 | Shot 1 again                              | Send line and sign-off, still to the last frame                                            |

## Measured

- `npx hyperframes check`: 0 errors, 0 warnings (lint, runtime, layout, safe zone for TikTok, Reels and Shorts, contrast 8 of 8, craft, audio).
- Render: 1080x1920, 30 fps, H.264 with AAC stereo, 12.0 s, 8.4 MB, 52 s on 4 CPUs with no GPU.
- Variables: hook, deadline, facts, accent color and clip paths all swap from a JSON file. Checked with 1 test render.

## Looked at, not measured

- Beat sheet and render frames: hook is on frame 0, each cut lands on a new clip, fact card and send line read at phone width.
- Sound was measured as present on every shot. Nobody listened to it. The test clips carry pink noise, so real ambient sound is untested.

## Calls made

- Hand-built the hook instead of the catalog `headline-slam`: that block starts at 0 opacity, and frame 0 has to show the hook.
- All large type sits between 288 and 840 px down so 1 master clears every app.
- Fact card holds about 2.8 s fully readable inside a 3.3 s slot. The 18 s cut gives it more.
- Hard cuts only. No shader transitions, grain or motion blur yet (effects budget: add 1 after real footage is in).

## Weakest part

- Punch-ins and cut rhythm cannot be judged on gradients. First real-footage test decides shot lengths.
- Placeholder fonts and colors until brand assets arrive.
- A fact longer than 23 characters wraps to 2 lines.
