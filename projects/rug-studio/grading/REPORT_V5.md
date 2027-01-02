# Dining Rug Studio — v5 Grading Report

All 35 v5 renders in [`dining-rug-studio-v4/renders/`](/Users/jasonlaster/dining-rug-studio-v4/renders/) were inspected visually and measured against Display P3→sRGB [`photo_7.jpg`](/Users/jasonlaster/dining-rug-studio/ref/room/photo_7.jpg), linear-resampled Wayfair `*_0.jpg`, v3, and v4 ([`measurements_v5.txt`](/Users/jasonlaster/dining-rug-studio-grading-v3/measurements_v5.txt), [`_navy_v3_v4_v5_matched.jpg`](/Users/jasonlaster/dining-rug-studio-grading-v3/_navy_v3_v4_v5_matched.jpg)). **Replace v4 on the owner's page? Yes.**

## 1. Scores (v3 / v4 / v5)

- **Rugs:** `tan` 8.0/8.0/**8.5** (`sunny` ΔE_ab=1.1, `evening` 2.0, organic weave); `gray` 7.5/8.5/**8.5** (neutral all lights, `b*` +3.0/+1.3/+3.2; `plan` mirror fold); `charcoal` 7.0/5.5/**8.0** (`sunny` ΔE_ab=1.3, rich depth/slubbing; `plan` edge band); `navy` 6.0/4.5/**7.5** (`overcast` ΔE_ab=1.5, `sunny` 2.1, true scale, blue restored).
- **Materials (`current` excluded):** walls/ceil 8.0/8.0/**8.0** (`wall_r` dE 2.2); oak 7.5/7.5/**8.0** (`table` dE 4.2, evening `250→236`); floor 5.5/6.5/**7.0** (`floor_fg_side` dE 5.1, R/B 1.64 overcast, 2.66 evening); navy cab/sb 5.0/7.0/**7.0** (`navy_cab` dE 3.2, `navy_sb` 9.2); chair seats 3.5/4.5/**4.5** (`seat_side` dE 19.4, `seat_front` 7.2).
- **Lighting:** `sunny` 6.0/6.5/**8.0** (foyer clip 70.3%→0.0%, all rugs ΔE_ab 1.1–2.1); `overcast` 7.5/6.0/**8.0** (mean dE 5.8, lantern clip 36.4%→3.3%); `evening` 4.5/4.0/**5.5** (lantern clip 60.7%→8.6%, `navy` readable; hotspot/banding remain).
- **Overall usefulness:** 7.5/6.5/**8.0/10**.

## 2. Better Than Both v3 and v4 for `navy` and `charcoal`?

**Yes.** Resampling `navy_0.jpg` in linear light to exact `toward_kitchen` scale (`0.22×0.32 cm/px`, 1.46× foreshortening) barely changed optical mixing (`b*<-10` 62.3%→61.0%); dimming to v5 overcast luminance gave `40.5%` (`blue50% b*=-14.3`, `b_mean=-7.6`, `stdL=10.2`). Against that matched baseline, v5 beats v4 decisively: `b*<-10` rose **3.1%→22.5%** (`overcast`) and **12.6%→56.4%** (`sunny`), `b_mean=-8.4`, `stdL=7.0`, `tan–navy` span recovered (`45.9/37.3/30.6` vs Wayfair `43.7`), and `charcoal–navy` ΔE rose everywhere (`sunny` 16.1, `overcast` 12.0, `evening` 9.3, `across/evening` 7.8). Versus v3, v5 fixes coarse `navy` tiling, orange floor, and `across/evening` black crush (`L*` 3.4→9.5, `b*` -0.5→-2.8), trading only slightly softer `overcast`/`evening` separation and cooler `navy` flecks (`b*` -7.1 vs dimmed Wayfair +3.2).

## 3. Visible Seams & Regressions

- **Mirrored patterns:** Noticeable vertical reflection symmetry ~9 in inside left/right edges of [`gray__plan__overcast.jpg`](/Users/jasonlaster/dining-rug-studio-v4/renders/gray__plan__overcast.jpg) and faint dark top/bottom binding bands in [`charcoal__plan__overcast.jpg`](/Users/jasonlaster/dining-rug-studio-v4/renders/charcoal__plan__overcast.jpg); subtle/unobtrusive in perspective views and on `navy`/`tan`.
- **Worse than v4:** Faint horizontal foyer-wall band in three `across_room` renders (e.g. [`navy__across_room__evening.jpg`](/Users/jasonlaster/dining-rug-studio-v4/renders/navy__across_room__evening.jpg) `y=165`, ΔY=12.9, likely `-3 EV` adaptive-sampling/denoiser boundary); evening floor hotspot contrast (`dL` 24.6→27.0); `navy_sb` (dE 7.8→9.2) and `seat_front` (5.5→7.2).

**Replace v4 on the owner's page? Yes.**
