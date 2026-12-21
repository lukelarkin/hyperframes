# date-night-skate

ICP winter reel template, 15 s. Built Dec 21, 2026 from the marketing specialist's concept: date ideas get swiped left in a dating app, Indian Creek Plaza gets swiped right, a 4-text thread confirms the date, then the texts melt into a real couple on the ice.

| Time        | Beat                                                                                                                                        |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| 0 to 1.5 s  | Profile 1, "Another superhero movie (don't talk the entire time)", already being dragged at frame 0. NOPE.                                  |
| 1.5 to 2.4  | Profile 2, "Netflix, again (asleep by episode 2)". NOPE.                                                                                    |
| 2.4 to 3.6  | Profile 3, Indian Creek Plaza (SLOT 1): "Idaho's only ice ribbon · open daily through Feb 14". LIKE.                                        |
| 3.6 to 4.5  | IT'S A MATCH over SLOT 1, out of focus                                                                                                      |
| 4.5 to 7.5  | The thread over SLOT 2, out of focus: "so... skate date?" / "I literally can't skate" / "perfect. hold my hand" / "ok. it's a date" + heart |
| 7.5         | The 1 seam: the texts lift and blur away, SLOT 2 pulls into focus full screen                                                               |
| 8.4 to 12.6 | Hard cuts on a 100 BPM grid: shaky legs, laughing, cocoa, hands (hero), the chalet kiss                                                     |
| 12.6 to 15  | Two-tone blue winter logo on a solid ground, "PICK A SKATE TIME.", "OPEN DAILY THROUGH FEB 14"                                              |

Rules this follows: no dinner profile and no real theater or business on a profile (dinner belongs to downtown restaurants); "Caldwell, ID" sits in the app bar from frame 0; event and place are readable at 2.4 s (both jokes need their read time); motion is the motion kit, FEEL hallmark.

## Files

- `index.html` composition. Words in the markup, times in the `T` table.
- `SLOTS.md` which clip goes in which slot, and how to load one.
- `scripts/fill-slots.sh` load a real clip into a slot.
- `scripts/make-placeholders.py` labeled placeholder clips for empty slots.
- `motion-kit.js`, `motion-kit.css`, `motion-blur.js`, `gsap.min.js`, `fonts/` copied from `templates/motion-kit/`.
- `assets/` (git-ignored) slot clips and `icp-logo-two-tone-blue.png`, the winter logo from the brand kit. Copy the logo in before rendering.

## Facts on screen

- "Idaho's only ice ribbon", "open daily through Feb 14": indiancreekplaza.com/ice-skating, read Dec 21, 2026 ("open daily from November 20, 2026, through February 14, 2027, weather permitting").
