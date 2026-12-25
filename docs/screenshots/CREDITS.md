# Credits for the sample files

All photos come from Wikimedia Commons. Each page states CC0 (free to share, no conditions). We checked the licence text on every page on 2026-12-25. The pictures were made smaller (1280 pixels wide).

| File in `samples/` | Source | Author | Licence | What model B finds at confidence 0.25 |
|---|---|---|---|---|
| `koper_buoy.jpg` | [Container ship in Koper 2013](https://commons.wikimedia.org/wiki/File:Container_ship_in_Koper_2013.jpg) (from Unsplash, licence reviewed on Commons in 2015) | Martin Dörsch | CC0 | The small buoy on the right (0.50). **Misses the container ship and the tug** |
| `fjord_buoy.jpg` | [Ice on Gullmarn fjord at Holma boat club 5](https://commons.wikimedia.org/wiki/File:Ice_on_Gullmarn_fjord_at_Holma_boat_club_5.jpg) | W.carter | CC0 | The buoy in front (0.78). **Misses the red poles** |
| `bay_buoys.jpg` | [Trail of sea foam in Brofjorden 7](https://commons.wikimedia.org/wiki/File:Trail_of_sea_foam_in_Brofjorden_7.jpg) | W.carter | CC0 | Two buoys, but in one box (0.64) |
| `failure_sailboat.jpg` | [A sailboat on Adriatic sea](https://commons.wikimedia.org/wiki/File:A_sailboat_on_Adriatic_sea.jpg) | Altitonantis | CC0 | **Nothing. Kept on purpose as an honest failure** |
| `clip.mp4` | Made from `fjord_buoy.jpg` by `scripts/make_sample_clip.py`. A moving window over one photo, not real video | W.carter (photo) | CC0 | The buoy |

## How the samples were picked
We tried 75 CC0 or public-domain photos. Model B drew at least one box in 26 of them, and several of those boxes were wrong (for example on reflections, people or trees). We picked three photos that look like MODD2 and where it finds a buoy. **So the samples look better than the average result on photos from the internet.** For real scores see `results/README.md`.

One good photo was not used: its page also names a second licence (CC BY 2.0) and the person in it.
