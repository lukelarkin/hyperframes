# Date night skate: which clip goes in which slot

15 s · 1080x1920 · ICP · FEEL hallmark. Shoot vertical, at night, lights on. 1 couple for every slot.

| Slot | File name in `assets/`     | On screen      | What to shoot                                                                                                                       | Shoot at least |
| ---- | -------------------------- | -------------- | ----------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| 1    | `slot-1-icp-profile.mp4`   | 1.5 to 4.5 s   | The plaza at night: ribbon, string lights, adults only or empty ice. No kids anywhere in the dating part (cards, match, blurred backgrounds). It is the plaza's "profile photo", then the match screen behind "IT'S A MATCH". | 4 s            |
| 2    | `slot-2-holding-hands.mp4` | 4.5 to 8.4 s   | The couple skating toward camera, holding hands. Blurred behind the texts, then it pulls into focus full screen. Keep it steady.    | 5 s            |
| 3    | `slot-3-shaky-legs.mp4`    | 8.4 to 9.0 s   | Low shot of wobbly skates, first steps, a grab for the rail or each other.                                                          | 2 s            |
| 4    | `slot-4-laughing.mp4`      | 9.0 to 9.6 s   | Faces, close, a real laugh (a near fall is perfect).                                                                                | 2 s            |
| 5    | `slot-5-cocoa.mp4`         | 9.6 to 10.2 s  | 2 cups of cocoa, steam, mittens. Lights behind.                                                                                     | 2 s            |
| 6    | `slot-6-hands-hero.mp4`    | 10.2 to 11.4 s | THE HERO SHOT. Laced fingers in gloves, close, the ribbon moving under them.                                                        | 3 s            |
| 7    | `slot-7-chalet-kiss.mp4`   | 11.4 to 12.6 s | The kiss inside the Schell Brothers Winter Chalet, lights behind them.                                                              | 3 s            |

Then the logo end card holds 12.6 to 15 s: two-tone blue winter ICP logo, "PICK A SKATE TIME.", "OPEN DAILY THROUGH FEB 14".

Nothing before 1.5 s needs footage: the 2 swiped-left profiles (another superhero movie, Netflix) are drawn.

## Load a clip

From this folder:

```bash
scripts/fill-slots.sh 6 ~/Desktop/date-night/IMG_1234.MOV 2.4   # slot, file, where the good part starts (s)
```

It makes the clip vertical, 30 fps, trims it to the slot length + 1 s and keeps its natural sound. Add a grade on the way in with `LOOK=../../tools/look.sh PRESET=hallmark`. Or replace the file by hand with the same name.

Then `npx hyperframes check` and render. Any slot you haven't filled keeps its labeled placeholder (`python3 scripts/make-placeholders.py` remakes missing ones).

## Change words or timing

- Words: in `index.html` markup (profile names and bios, the 4 texts in `MK.chat`, end card lines).
- Timing: the `T` table at the top of the script. If you move a couple cut, move that slot's `data-start` / `data-duration` to match.
- Sound: slots 2 to 7 keep their natural sound (laughs, blades). Music goes on in the app. The preview's temp track is a placeholder.
