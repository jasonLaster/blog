# Office — current room specification

**Selected IKEA design · 4 October 2026**

Five shallow white IKEA cases, one connected oak-plywood L counter, a lower cushioned window bench and four unlit floating oak-effect shelves. The full-height olive workstation, shaped live slab and warm creamy walls remain. Direct user measurements and decisions control this design; renders are visualizations, not survey evidence.

[Current native Blender room](ikea-room/office_ikea.blend) · [Separate measured floor plan](ikea-room/office_floor_plan.blend) · [Dimension audit](ikea-room/dimensions-and-checks.json) · [Web-model provenance](ikea-room/model-provenance.json)

## 1. Room layout and orientation

“Back” means the top edge of the hand-drawn plan. The **left desk wall** runs parallel to the **right gallery/bench wall**. An angled entrance-side wall joins the desk wall to the front entrance/closet wall. The room has five wall planes, two distinct windows and two 30-inch opening locations. It is not a rectangle.

| Wall or segment | Current dimension | Basis |
| --- | ---: | --- |
| Back wall, desk corner to outer Window A casing | 18″ | Reported |
| Window A outer casing width | 51″ | Reported; opening is 41″ |
| Back wall, casing to right corner | 100″ | Reported |
| **Back wall total** | **169″** | 18 + 51 + 100 |
| Right wall, back corner to outer Window B casing | **75″** | Reported; controlling dimension |
| Window B outer casing width | 51″ | Reported; opening is 41″ |
| Right wall, casing to front corner | Approximately 5″ | User correction |
| **Right wall total** | **131″** | 75 + 51 + 5 |
| Straight desk wall | **76″** | Reported |
| Entrance-side angled wall | 67.695″ | Solved to close the accepted outline |
| Angle-to-desk interior junction | 144.337° | Solved; not a field measurement |
| Angled-wall rise toward the back | 55″ | 131 − 76 |
| Front entrance opening | 30″ | Reported |
| Wall between entrance and closet | 44½″ | Reported; positions retained |
| Closet opening | 30″ | Reported |
| Closet-to-right-corner tail | 25.033″ | Derived candidate; reported 26″ endpoints unconfirmed |

For reproducible layout, use inches with the origin at the projected front-left intersection, X increasing toward the right and Y toward the back. The current interior boundary is **(39.467, 0) → (169, 0) → (169, 131) → (0, 131) → (0, 55) → close**. The retained entrance begins at X = 39.467. The entire front run is 129.533 inches. These coordinates record the accepted model, including its solved entrance geometry; they are not a new survey.

Full-height front, closet and angled walls remain erect. Door openings and casings remain; swinging door leaves are omitted from the design views. The bike is removed. Do not add an extra closure segment beside the desk or bridge storage over the front openings.

## 2. Windows, rail and ceiling

| Feature | Both windows / room |
| --- | ---: |
| Clear opening | **41″ wide × 52″ high** |
| Outer casing width | **51″** |
| Sill / bottom of clear opening | **25¾″ AFF** |
| Bottom of outer casing | **21½″ AFF** |
| Head of clear opening | **77¾″ AFF** |
| Picture/top rail datum | **78″ AFF**, interpreted as molding top |
| Wall above rail datum | **17″** |
| Ceiling | **95″ AFF**, approximately |

AFF means above finished floor. Window A is in the back wall next to the desk; its outer casing spans X = 18–69. Window B is in the right wall above the bench; its outer casing spans Y = 5–56. The 75-inch gallery portion is to the left of Window B when viewing that wall from inside the room.

The modeled 4¼-inch head casing places the outer casing top at 82 inches AFF. That profile, the 6½-inch frieze, 1.2-inch rail profile, 4½-inch wall thickness and 80-inch door height are **provisional architectural details**. Opening size, sill and casing-bottom heights follow the reported measurements. Full-length curtains are visible in the existing-room photos; their final stack, clearance and treatment have not been designed.

## 3. Workstation

One desk occupies the 76-inch left wall. The single-slab top is a **72″ front × 72″ rear × 36″ depth rectangle**, with **1″ plan corner radii**, at **29½″ AFF**. Both widths are 72 inches; the latest direct user clarification assigns the polygonal design to the neighboring side table. The earlier 72/64 trapezoid is superseded.

The proposed **2″ finished slab thickness** carries a **⅜″ top roundover**, a **½″ straight vertical edge**, a **⅛″ tangent blend** where that edge joins the underside chamfer, and a **5″ overall underside inset**. The half-inch dimension is the straight portion between the two curves. The 5-inch inset includes the small lower blend; the planar bevel starts approximately 0.100 inch inward, runs 4.900 inches and drops 1.003 inches at approximately 11.563°. These profile values come from the actual solid geometry. The underside mounting plane is 27½ inches AFF. Confirm the slab stock can yield the 2-inch finished core before cutting.

The supplied rough-board photograph guides a continuous finished sycamore grain map derived through an ImageGen finish interpretation, UV mapped once across the board. It is not a scan or an exact reconstruction of hidden grain. Native shader coating represents **clear satin polyurethane**, with restrained specular highlights rather than photographic glare painted into the wood. See the [current desktop parameters and checks](design_revision-desk-README.md).

The existing standing base, painted warm white/cream satin,, orange upholstery/white ergonomic chair study and dark gray chair pad remain. The 36-inch desk depth is the latest likely target; hardware, operating heights and stock still require confirmation.

Two warm brass bell-shade sconces flank the workstation. Each now has a slim brass vertical cord cover, ⅝ inch wide and ⅜ inch deep, running from 59¼ to 16½ inches AFF. A short charcoal cable tail and plug remain visible below each runner so the concept reads as plug-in lighting. Receptacles shown at 14 inches AFF are proposed visualization positions; existing outlet locations and fixture cord lengths still need confirmation. Paint the desk and angled walls dark olive from floor to ceiling, including their retained picture rail. Other walls and their rails are very light creamy tan; ceiling and window casings remain warm white. The desk edge profile is modeled as a closed solid; stock selection, finish samples, chair reconstruction, monitor/laptop arrangement and workstation artwork remain detailed design items.


## 4. Selected cabinets and wall-fit chains

Use white SEKTION/VEDDINGE door-only base cabinets. The back run is **30 + 30 + 18 = 78 inches**. The right run is **30 + 24 = 54 inches**. Cases are 30 inches high; nominal 4½-inch legs and 1½-inch counters give **36 inches AFF**. The IKEA body-plus-front depth is 15⅜ inches; the visual model adds a provisional ⅜-inch mounting-rail offset, making the installed front projection **15¾ inches**. Confirm this offset against the purchased rail and actual wall.

The back-wall casing-to-corner chain is **4½ + 78 + 17½ = 100 inches**. The right-wall corner-to-casing chain is **17½ + 54 + 3½ = 75 inches**. The 17½-inch corner setbacks leave a blind void under the connected counter: there is no corner case. Close the exposed inside corner with two fixed white filler strips: nominal 2½ × 30 × ¾ inches on the back run and 1¾ × 30 × ¾ inches on the right, meeting as a square L. Continue the recessed white plinth around that junction. Keep the corner void behind these removable panels; no corner cabinet is added. Cut fillers from the existing paint-grade panel allowance, color-matched to VEDDINGE. Dry fit the hinges/handles and scribe the final widths before cutting. Support the counter at the wall and at the joining edge; retain access for fixing. Corner door and handle sweeps need a physical check before installation.

Stock IKEA thin backs and open-top steel rails belong to this purchased system. Do not manufacture the earlier custom full-height back panels or routed case joints. Remove the baseboard behind the cabinets, retaining exposed room trim. A continuous removable recessed white toe kick, made from nominal ¾-inch painted plywood offcuts, visually connects the tall cases and independently supported bench. Cases must also be attached with IKEA’s specified mounting rail and wall fixings; legs do not replace anchoring.

## 5. Laminated L counter

Finished arms are **96 × 17 inches** on the back and **55 × 17 inches** on the right, meeting at the back arm’s front edge. Use one nominal ¾-inch oak-veneered plywood sheet. Glue 2½-inch-wide underside perimeter strips and eight fixing blocks cut from its offcuts; apply solid oak front and exposed-end edging for the nominal **1½-inch slab effect**. The interior field remains ¾ inch thick; there is no full substrate layer. Support the corner and butt seam, and screw through the doubled strips/blocks with lengths matched to actual stock. Oak veneer runs along each arm; match the corner seam deliberately.

With **¾-inch solid front and end edging**, tentative core blanks are **95¼ × 16¼ inches** and **54¼ × 16¼ inches** per layer. The shorter return butts against the back arm. These are model-derived planning dimensions: scribe templates, wall squareness, sheet thickness, kerf and the edging scheme must be verified before cutting. Two 18-mm sheets yield 36 mm, about 1.42 inches, rather than an exact 1½ inches; adjust leg height and edging to keep the counter at 36 inches AFF.

A 48 × 96 sheet is a nominal stock envelope. The 95¼-inch core leaves little trimming room; check the supplier’s actual sheet length and veneer quality before purchase. Do not assume room runs can be taken from an untrimmed 96-inch strip. The [purchase and installation guide](https://olive.jlast.io/build#ikea-plan) records the cutting strategy, shopping list and allowances.

## 6. Connected lower bench

The custom bench is **17 inches deep**, matching the counter. The low span is **54½ inches**: a 51-inch window section plus a fixed 3½-inch connection toward the right case. Its platform is **17½ inches AFF**; the two-inch cushion brings the seat to **19½ inches AFF**, below the 21½-inch casing bottom. A deliberate height step meets the tall cabinet’s white end panel.

Support the bench directly from the floor, with intermediate vertical dividers and a continuous recessed white plinth. It is not a floating IKEA cabinet used as a seat. Three open cubbies, a warm neutral cushion, olive and oatmeal pillows maintain the shared palette. No bench doors, hinges or handles are needed; retain the vertical dividers and seat-support rails. The model illustrates spans and appearance; verify seat loading, joints, floor support and hardware before building. Tall cabinet doors have illustrative opening pivots; the bench remains open underneath.

## 7. Floating shelves

Use **four LACK oak-effect shelves**, two per wall, nominal **43¼ × 10¼ × 2 inches**. Shelf top surfaces are aligned at **50 and 67 inches AFF** on both walls. Upper shelving ends below the retained 78-inch picture rail. The lower shelf underside is **48 inches AFF**, leaving **12 inches clear above the 36-inch counter**. Between the lower top (50) and upper underside (65), the clear gap is **15 inches**. The upper top is **11 inches below the 78-inch rail datum**; this is a datum spacing, not clearance to the underside of the molding. There are no vertical posts, visible brackets, shelf LEDs, post wiring or shelf drivers in this selected plan. LACK’s finish is oak effect, not oak veneer; sample it against the finished counter before buying. Use the manufacturer’s concealed hardware and wall-dependent fixings; confirm anchoring and permitted loading.

## 8. Lighting, paint and other furniture

Retain the plug-in brass desk sconces and slim vertical cord runners. The ceiling visualization includes a compact **48 + 24-inch L track with four adjustable GU10 heads** and a **15-inch opal disc pendant**, targeting its underside at 89 inches AFF beneath the 95-inch ceiling. These are visual targets, not a verified manufacturer fixture set. Confirm fixture minimum suspension, track/feed compatibility and the electrical installation with the selected products. The selected Matter/IKEA control approach remains in the [lighting plan](https://olive.jlast.io/lighting); unlit shelves remove the shelf strip/controller expense.

Desk and angled walls remain dark olive above and below the rail, with the rail painted olive. Other wall faces and rails are nearly white creamy tan. Warm white casings and ceiling, dark hardwood flooring, satin oak tops and restrained brass pulls complete the palette. The entry cabinet is removed from the current room. The Herman Miller chair artwork and light switch remain on the angled wall; the area beneath is open.

## 9. Budget, purchasing and installation

The current cabinet/top/bench/shelf package allowance is **$1,602–1,957**, before tax, delivery and labor. Remaining room materials and furniture allowance is **$2,380.84–2,879.84**. Desktop/slab purchase and entry cabinet purchase are excluded from this working budget. Desk finishing supplies and the polyurethane/abrasives/applicator lot are excluded; the standing base is already owned. Paint and preparation allowance is $100. Curtains, rods, rug and artwork are excluded. No entry cabinet is included in the room or budget. The site shows every line item by material category (including plywood) or use (including built-ins), with quantities, estimates, notes and purchase links. Both views regroup the same costs without double counting. The [live grouped budget](https://olive.jlast.io/specification#budget) and [purchase list](https://olive.jlast.io/build#ikea-shopping) contain line items and purchase links; these are planning allowances rather than a supplier quote.

Measure the room again, remove concealed baseboards, locate studs or blocking, set the mounting rails level, assemble and anchor cases, adjust feet and doors, build and fix the independent bench, template/build up/edge/finish the counter, then install counters, toe kicks, cushion and shelves. Release long counter cuts only after the installed cases and wall templates are verified.

## 10. Verification and limits

The current model audit reports **108 passing geometry/preservation checks, zero failures**, including the 100-inch and 75-inch wall chains, case dimensions, 36-inch counter height, aligned 17-inch counter/bench depth, shelf levels and retained architectural/desk geometry. The [interactive measured room](https://olive.jlast.io/specification#measured-room) displays 35 dimensions in context; [measurement data](ikea-room/measurements.json) records endpoints, offsets and the native source hash. The audit is a design-consistency check, not structural or electrical approval. Actual plywood thickness, wall studs/blocking, bench seating loads, hardware sweeps, minimum pendant suspension and exact IKEA hinge/rail details remain unverified. The supplied 42-inch angled wall and approximate 110-degree room junction were superseded by the closed outline above; a new field survey could revise that solved geometry.

The [earlier custom specification](ikea-room/earlier-custom-room-specification.md) is retained for chronology. Its case library, joinery, posted shelving, lighting routes and older dimensions do not describe the selected IKEA system.


### Open bench and offcut plinth revision — 4 October 2026

Retain all five SEKTION/VEDDINGE cabinets and the four-head L-track. Remove the two custom bench doors and their hinges/pulls, leaving three open cubbies. Retain the independent seat structure, cushion and 17-inch depth. Replace purchased FÖRBÄTTRA plinths with 4½-inch-high, nominal ¾-inch painted plywood offcuts, including returns and corner bridges, using removable attachments. Budget $20–50 for attachments and edge sealing; verify usable offcuts before ordering extra material. The countertop now uses oak-face offcuts for underside perimeter buildup and fixing blocks; no separate substrate sheet. The revised purchase allowance saves approximately $130–140; lumber and custom materials remain estimates.


### Countertop offcut revision — 4 October 2026

The oak sheet supplies the two face panels, four underside strips and eight fixing blocks. The 1½-inch edge appearance remains; the center is ¾ inch. The former $60–100 substrate allowance is removed. Toe kicks use one oak offcut plus bench/panel offcuts, reserved separately; do not reuse the same pieces in both plans. See the purchase guide cutting diagram before releasing cuts.

## Image authority and review

Reviewed 4 October 2026. Current room images are the native IKEA room renders: five white door-only cases, an oak-plywood L with offcut perimeter build-up, an open three-cubby bench, four unlit floating shelves, olive workstation and retained L-track / close-ceiling disc. Earlier full-oak cabinets, enclosed benches, shelf posts, lit shelves and full utility-plywood counter substrates are historical studies. They are not the current purchase or fabrication plan. Desk-profile references have a narrower scope. Entry-console designs and black desk-frame images are historical; the current standing base is warm white/cream satin.

The website image ledger records file hashes, design scope and review timestamps. ImageGen generation dates remain unrecorded where no generation evidence survives; review dates are not generation dates. Re-audit every visible image and caption when the design changes, including the feed, lightbox and downloadable specifications.
