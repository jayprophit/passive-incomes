# Signal Harbour

A six-shot storyboard follows a fishing boat home at dusk. You can change the cut, try different sound effects and import the miniature props into a 3D scene. Each download works separately. Extract the ZIP first.

| Choose a starting point | Open first | What to try |
|---|---|---|
| [Editable storyboard](../../products/OP-455/OP-455_The_Last_Crossing_Storyboard.zip) | `Sheet.jpg` | Compare the opening and closing frames. Use `blank.html` for a paper plan. |
| [Cue Desk shot planner](../../products/OP-456/OP-456_Cue_Desk.zip) | `standalone.html` | Change the shot order. Export JSON to move a project or CSV for a crew handover. |
| [Transition masks](../../products/OP-447/OP-447_Signal_Harbour_Transitions.zip) | `index.html` | Overlap two shots for 30 frames and use a mask as a luma matte. Choose portrait or landscape. |
| [Miniature prop models](../../products/OP-458/OP-458_Signal_Harbour_Props.zip) | `Harbour-models.jpg` | Choose a coloured GLB for a scene, a STEP solid for CAD or an STL mesh in millimetres. |
| [Sound effects](../../products/OP-467/OP-467_Signal_Harbour_One_Shots.zip) | `index.html` | Audition 12 mono WAV files at low volume. Substitute a different latch sound in shot two. |

## Two cuts to try

**The last crossing** is the default example in Cue Desk. Its 456 frames run for 19 seconds at 24 fps. The storyboard's `crossing.json` loads the same project. Match each sound cue to a WAV filename without the extension. The reel renderer adds a three-second model slate after the final shot.

**[One object in 30 seconds](product-demo.json)** is a second template for a product listing. Download the raw JSON, open Cue Desk and choose **Import JSON**. This project uses 750 frames at 25 fps. Its cue labels describe sounds to capture during your shoot. Edit the title, replace the six directions and export a copy.

For persistent versions on a computer with Python 3.10 or later, run `python server.py` in the extracted Cue Desk folder and visit [the local planner](http://127.0.0.1:8769). Stop it with Ctrl+C. This single-user app keeps its database beside the server by default. Use `--db` to select a different private path. Keep exported JSON backups, especially on devices that restrict local HTML or clear browser storage. Files do not sync.

## Which paid extension to test first

Start with the production templates. A filmmaker can try a timed project without installing an editing plug-in. Ask five people who make product videos to import the 30-second template, adapt it and hand off the CSV. Note who finishes unaided, what they change and how long it takes. Ask which shoot they plan next.

Show the same proposed £12 pack to each participant. It would include interview, venue and product shot lists with matching handover sheets. Record requests for the pack separately from completed purchases. If two people request the same workflow, build that variant first. Otherwise use the observed difficulties to revise the sample. This threshold is a planning choice. A small trial cannot establish market demand.

The [offer register](../../commercial/offer-candidates.csv) lists four other options. Public prototypes include the MIT licence. Paid proposals add new material, tested integrations or handover formats. No orders are being taken. Review rights and delivery terms before offering a paid edition.

## Rebuild and verify

Use a fresh working folder. The [native report](../../products/evidence/batch-design020-native-tests.json) records tool versions. Generation uses CadQuery, NumPy, Blender, Inkscape and FFmpeg with libx264 and drawtext. The application has no third-party runtime dependencies. Tests also use Node and FFprobe.

```sh
python scripts/design020/boards.py work/020/boards
python scripts/design020/foley.py work/020/sounds --seed 2719
python scripts/design020/mattes.py work/020/fx
python scripts/design020/props.py work/020/models
blender --background --python-exit-code 1 --python scripts/design020/preview.py -- work/020/models
python scripts/design020/reel.py work/020 work/020/demo.mp4
python scripts/design020/package.py
python -m unittest discover -s tests -p test_design020.py -v
node scripts/design020/browser.mjs work/020/cue-desk-browser.json
```

Packaging writes the five archives and their evidence. Native exporters may embed generation dates or different mesh data. Compare rebuilt files with the [published hashes](../../products/evidence/batch-design020-manifest.json) before replacing any release. The Chrome test uses Node 22+, Python 3 and installed Chrome on Linux. Screen widths simulate layouts. Device testing, print proofs, physical fabrication and independent acceptance are still open.
