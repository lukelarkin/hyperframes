# Design: ICP and DC reels

Status: placeholder look. Brand fonts, colors and logos are an open ask with the designer. Swap the values below when they arrive.

## Safe band (VERIFIED, HyperFrames vertical guide and `check`)

Canvas 1080x1920. Every word stays inside the area TikTok, Reels and Shorts all leave clear:

- 288 to 1248 px down.
- 120 to 888 px across.
- Below 840 px down, the right edge pulls in to 780 px (TikTok's button rail).

Practical rule used by the templates: hooks, fact cards and send lines sit between 288 and 840 px down, where the full 768 px width is clear. Name tags sit lower left, 120 to 780 px across.
`npx hyperframes check` warns `outside_safe_zone` when a word leaves the band.

## Type (placeholder)

| Use           | Face                | Size       | Notes                                                       |
| ------------- | ------------------- | ---------- | ----------------------------------------------------------- |
| Hook          | League Gothic, caps | 208 px     | 2 lines, up to 10 letters a line. White, 10 px dark outline |
| Deadline chip | Inter 900, caps     | 40 px      | Up to 20 characters. Accent fill, dark text                 |
| Name tag      | Inter 900 / 700     | 50 / 38 px | Up to 16 and 28 characters                                  |
| Fact card     | League Gothic, caps | 100 px     | 4 lines, up to 23 characters each                           |
| Send line     | League Gothic, caps | 158 px     | 3 lines                                                     |
| Sign-off      | Inter 900, caps     | 30 px      | Up to 22 characters                                         |

Floor: nothing meant to be read under 28 px.

## Color (placeholder)

- Accent: `#ffc83d`. Outline and dark text: `#0b1d3a`. Words: white.
- Both are template variables (`accent`, `outline`).

## Motion

- Hard cuts between shots. Punch-ins on the shot wrapper, never on the video.
- A title lands in 0.35 s or less, then stays still. Exits are shorter than entrances.
- Budget: 1 transition family and 1 type style per reel.
