# Physical Board Construction Plan (Fixed 120 cm × 60 cm)

**Fixed Baseboard Dimensions:** **120.0 cm (Length) × 60.0 cm (Width)**  
**Track Status:** Board outer dimensions (`120 × 60 cm`) are **FIXED**. Internal track layout, segment lengths, and clearances below are **PROPOSED** for your approval before cutting wire or drilling holes.

---

## 1. Exact Spatial Layout Inside `120.0 cm × 60.0 cm`

All coordinates below use `(X = 0..120 cm left-to-right, Y = 0..60 cm front-to-back)`:

- **Player Front Margin (`Y = 0.0 – 6.0 cm`):** Clear wrist/handle resting area along the front edge. Loop GND cord strain-relief anchor sits at `(X = 60.0 cm, Y = 3.0 cm)`.
- **Active Track Corridor (`X = 5.0 – 115.0 cm`, `Y = 6.0 – 46.0 cm` → `110 cm × 40 cm`):**
  1. **Left Margin:** `5.0 cm` (`X = 0..5`)
  2. **Start Rest Area:** `8.0 cm` (`X = 5..13`) — Insulated resting cradle at `(9.0, 25.5)` so the loop rests safely without touching Zone 1.
  3. **Zone 1 – Easy Curve (`D2`):** `21.0 cm` (`X = 13..34`) — Smooth arc (`Y = 25.5..33.5 cm`).
  4. **Insulated Gap 1–2:** `2.0 cm` (`X = 34..36`) — Non-conductive nylon/acrylic coupler post.
  5. **Zone 2 – Sharp Corner (`D3`):** `22.0 cm` (`X = 36..58`) — Crisp 90° bends (`Y = 17.5..37.5 cm`).
  6. **Insulated Gap 2–3:** `2.0 cm` (`X = 58..60`) — Non-conductive coupler post.
  7. **Zone 3 – Narrow Zig-Zag (`D4`):** `23.0 cm` (`X = 60..83`) — Tight bends (`Y = 15.0..38.0 cm`, minimum `7.5 cm` peak-to-peak bend spacing).
  8. **Insulated Gap 3–4:** `2.0 cm` (`X = 83..85`) — Non-conductive coupler post.
  9. **Zone 4 – Final Challenge (`D5`):** `21.0 cm` (`X = 85..106`) — Compound wave (`Y = 15.0..36.0 cm`). *(For a **3-Zone** track, omit Zone 4 and extend Zone 3 or place Finish right after Gap 3–Finish.)*
  10. **Insulated Gap 4–Finish:** `2.0 cm` (`X = 106..108`) — Non-conductive separator.
  11. **Finish Pad (`D6`):** `7.0 cm` (`X = 108..115`) — Dedicated `5 × 5 cm` brass/copper plate on an insulated block at `(111.5, 25.5)`.
  12. **Right Margin:** `5.0 cm` (`X = 115..120`)
  - **Total Check:** `5 + 8 + 21 + 2 + 22 + 2 + 23 + 2 + 21 + 2 + 7 + 5 = 120.0 cm`.

- **Rear Electronics & USB Bay (`X = 5.0 – 115.0 cm`, `Y = 47.5 – 58.0 cm`):**
  - **Arduino Uno Enclosure:** Centered at `X = 50..70 cm, Y = 48.5..55.7 cm` with USB port exiting at the rear `Y = 60 cm` edge toward your Windows 11 laptop.
  - **Screw Terminal Strip:** `X = 30..46 cm, Y = 49.5..54.3 cm` connecting concealed under-board wires from `D2–D6` and `GND`.
  - **Optional Physical Push Buttons (`D7 START`, `D8 PAUSE`, `D9 RESET`):** `X = 8..26 cm, Y = 49.0..54.5 cm`.

---

## 2. Clearances & Handheld Loop Ergonomics

- **Vertical Track Elevation:** Track wires stand **`14 cm – 24 cm` above the board** on 9 vertical insulated support posts (anchored with M4 bolts/flanged nylon sockets at `X = 13.2, 34.0, 36.0, 58.0, 60.0, 83.0, 85.0, 106.0, 108.0 cm`, `Y = 25.5 cm`).
- **Handheld Metal Loop:** Proposed **`2.8 – 3.0 cm` inner ring diameter** soldered to a rigid stem inside a **`12 cm` insulated rubber/PVC handle**, trailing a **`150 cm` flexible stranded GND wire** anchored at `(X = 60 cm, Y = 3 cm)` so players move smoothly from Start to Finish without pulling tight.
- **Hand & Arm Clearance:** At least `10 cm` clear space separates the front/rear borders from all bends, and `>= 7.5 cm` separates adjacent zig-zag legs so hands never snag on neighboring segments.

---

## 3. Material & Cutting List

| Item | Material / Specification | Cut Size / Quantity | Purpose |
| :--- | :--- | :--- | :--- |
| **Baseboard** | Plywood or MDF (12–18 mm thick) | **1 × `120.0 cm × 60.0 cm`** | Fixed main tabletop game board |
| **Rear Enclosure Cover** | 4 mm Acrylic or Plywood strip | 1 × `110 cm × 11 cm` (supported by 2 side rails) | Protects Arduino Uno & terminal wiring |
| **Zone 1 Wire** | 8–10 AWG bare copper or GI wire | ~`32 cm` cut length (yields `21 cm` span + arch) | Easy Curve segment (`D2`) |
| **Zone 2 Wire** | 8–10 AWG bare copper or GI wire | ~`46 cm` cut length (yields `22 cm` span + bends) | Sharp Corner segment (`D3`) |
| **Zone 3 Wire** | 8–10 AWG bare copper or GI wire | ~`58 cm` cut length (yields `23 cm` span + zig-zag) | Narrow Zig-Zag segment (`D4`) |
| **Zone 4 Wire** | 8–10 AWG bare copper or GI wire | ~`50 cm` cut length (yields `21 cm` span + waves) | Final Challenge segment (`D5`) |
| **Insulated Support Posts** | Rigid nylon/PVC rods or 3D-printed posts (15–18 cm tall) | **9 posts** (4 double-clamp posts for 2 cm zone gaps + 5 end/mid posts) | Electrically isolates & elevates track |
| **Start Rest Cradle** | Non-conductive wood/plastic block | 1 × `6 cm × 6 cm × 14 cm` tall | Holds metal loop safely before Start |
| **Finish Contact Plate** | Brass or copper sheet (`1 mm` thick) on insulated block | 1 × `5 cm × 5 cm` plate | Dedicated Finish Pad (`D6`) |
| **Handheld Loop Wand** | Copper/brass ring (`Ø 3 cm`) + PVC grip (`12 cm`) + `1.5 m` stranded wire | **1 assembly** | Common `GND` contact wand |
| **Electronics & Hardware** | Arduino Uno, USB-B cable, 8-way terminal block, M4 bolts, heat-shrink, 22 AWG hookup wire | **1 set** | Sensing, routing & USB connection |

> **Diagram:** See [docs/diagrams/board_construction_120x60.png](../diagrams/board_construction_120x60.png) for the dimensioned top-view drawing. Please review and confirm if you approve these proposed track segment lengths and mounting layout before fabrication.
