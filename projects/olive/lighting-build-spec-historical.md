# Historical lighting study — superseded

Not the current room plan. Shelf lighting and its budgets are excluded.

# Office lighting — installation specification

Checked 3 October 2026. [Companion lighting page](https://olive.jlast.io/lighting.html).

THE ROOM LIGHTING / BUILD REFERENCE · 03 OCTOBER 2026

## Quiet light. One connected room.

A close-to-ceiling disc, four adjustable heads on a white L-track, brass desk sconces and warm light under every shelf. IKEA anchors the controls; custom COB shelf lighting joins the room through Matter. Each layer works on its own or together.

View image

Office lighting concept / ImageGen. Product photos and electrical schedules below define the hardware. The Blender room’s ceiling lighting has not yet been revised to this installation.

2700 KOne warm starting point

2 shelf zonesBack and right, independently dimmable

1 shared hubNative Matter + DIRIGERA bridging

4 entrance controlsAll · Desk · Shelves · Ceiling

This is the current build plan. Its remaining checks concern the actual ceiling box, fixture fit, stock, cable routes and commissioning. They do not change the intended lighting composition.

[Download the installation specification ↓](https://olive.jlast.io/assets/lighting-build-spec.md)

THE CONTROL SYSTEM

## Matter, with a clear path.

Commission the room in IKEA Home smart with DIRIGERA. An optional Apple, Google or other Matter home can then control the lighting through its supported integration.

Where smart control lives
| Layer | Power & dimming | Matter connection |
| --- | --- | --- |
| Desk sconces | Wall outlet → brass E26 fixtures → KAJPLATS bulbs | Native Matter over Thread, via DIRIGERA’s Thread network |
| Track | 120V rail → four GU10 heads → KAJPLATS bulbs | Each bulb is native Matter; the metal track has no smart electronics |
| Hanging disc | Ceiling feed → NYMÅNE’s integrated electronics | IKEA Zigbee fixture → DIRIGERA Matter bridge |
| Back shelves | 60W 24V supply → Back Matter dimmer → eight parallel shelf runs | One native Matter-over-Thread endpoint: Back shelves |
| Right shelves | 24W 24V supply → Right Matter dimmer → two parallel shelf runs | One native Matter-over-Thread endpoint: Right shelves |
| Entrance controls | Battery-powered BILRESA remotes | Native Matter over Thread; assigned to groups or scenes in IKEA Home smart |

A Matter bridge provides shared on/off and brightness control; it does not turn a Zigbee driver into a native Thread device. The pendant uses the bridge; the shelf dimmers are native Matter. Back and Right power circuits stay separate. The tape and aluminum channels need no radio. [IKEA’s Matter and bridge guide ↗](https://www.ikea.com/us/en/product-guides/ikea-home-smart-system/ikea-matter-compatible-system-pub7ab815e0/)

THE PARTS

## See what we’ll install.

Manufacturer photographs, product IDs and purchase links. US online prices were checked on 03 October 2026; local delivery and stock still depend on the California ZIP code.



IKEA US · SOURCE PHOTO

### NYMÅNE 15″ disc pendant

1 · $99.99

Integrated diffuser and LED electronics; hardwired ceiling fixture. Zigbee lighting reaches Matter through DIRIGERA.

[Product & purchase ↗](https://www.ikea.com/us/en/p/nymane-led-pendant-lamp-wireless-dimmable-white-spectrum-white-80503832/)



SATCO / NUVO · SOURCE PHOTO

### White H-style L-track

1 kit + return + L connector + fourth head · $140–190 allowance

TK348 includes a 4ft rail, feed and three TH315 heads. Add TR118 2ft rail, TP146 L joiner and one TH315. Conventional 120V track; smart control is in the bulbs.

[Product & purchase ↗](https://www.satco.com/products/TK348)



IKEA US · SOURCE PHOTO

### KAJPLATS GU10

4 · $9.99 each

806.114.74. Native Matter over Thread. SATCO specifies GU10 sockets; test body clearance and beam aiming in one actual head.

[Product & purchase ↗](https://www.ikea.com/us/en/p/kajplats-led-bulb-gu10-517-lm-smart-color-and-white-spectrum-80611474/)



IKEA US · SOURCE PHOTO

### KAJPLATS E26

2 · $12.99 each

306.114.62. Native Matter over Thread for two brass plug-in desk sconces. Purchase sconces with E26 sockets and enough shade clearance; fixture bodies are a separate selection.

[Product & purchase ↗](https://www.ikea.com/us/en/p/kajplats-led-bulb-e26-1100-lumen-smart-color-and-white-spectrum-globe-opal-30611462/)



IKEA US · SOURCE PHOTO

### DIRIGERA hub

1 · $139.99

505.034.14. Shared Matter controller, Thread Border Router and bridge for the older IKEA lights. Connect by Ethernet to the home router; keep it powered and ventilated.

[Product & purchase ↗](https://www.ikea.com/us/en/p/dirigera-hub-for-smart-products-white-smart-50503414/)



IKEA US · SOURCE PHOTO

### BILRESA dual-button remote

4 · $6.99 each

806.178.76. Native Matter over Thread. Label the entrance controls All / Desk / Shelves / Ceiling; batteries and mounting are extra.

[Product & purchase ↗](https://www.ikea.com/us/en/p/bilresa-remote-control-white-smart-dual-button-80617876/)



SHELF SYSTEM · SOURCE PHOTO

### RibbonFlex Pro 171110 COB tape

4 × 2.5m · $119.96

24V, 2700K, CRI >90. Four identical reels provide 10m of single-white tape. The manufacturer lists 4.5W/m in the family data sheet and 13W per 2.5m on the selected product listing; our design uses the higher 5.2W/m plus 10%. Use its printed cut marks. This is the 165 lm/ft accent version, not the higher-wattage 315/442 versions.

[Product & ordering details ↗](https://www.armacostlighting.com/products/white-cob-led-light-strip?variant=41183776210980)



SHELF SYSTEM · SOURCE PHOTO

### Recessed channels + diffusers

3 five-packs · $89.97

Armacost 960052N, silver recessed profile, 1m lengths with covers, caps and clips. Twelve lengths are allocated; three remain spare. Each long right shelf has one carefully aligned channel/cover join while its tape remains continuous.

[Product & ordering details ↗](https://www.armacostlighting.com/products/led-channel-strip-light-diffuser?variant=61837186171250)



SHELF SYSTEM · SOURCE PHOTO

### 24V constant-voltage supplies

1 × 60W + 1 × 24W · $74.98

Armacost 850600 for Back and 850240 for Right; detachable AC cords included. Supply full 24V to the downstream dimmers. No wall phase-cut dimmer and no extra IKEA power cord.

[Product & ordering details ↗](https://www.armacostlighting.com/products/standard-led-driver-24v)



SHELF SYSTEM · SOURCE PHOTO

### Sunricher SR-MT1029-DIM

2 · $80–120 pair allowance

Native Matter over Thread, 12–24V constant-voltage PWM dimming. Specify one dimmable zone per controller; CH1 feeds parallel shelf branches. US-delivered pricing, radio documentation, warranty and exact firmware must be confirmed with a supplier.

[Product & ordering details ↗](https://www.sunricher.com/matter-thread-dim-led-cv-controller-sr-mt1029-dim.html)

[2ft return rail ↗](https://www.satco.com/products/TR118)[L connector ↗](https://www.satco.com/products/TP146)[Fourth track head ↗](https://www.satco.com/products/TH315)[Track kit retail listing ↗](https://www.homedepot.com/p/202501619)

THE SHELF SCHEDULE

## Continuous light, cut for the oak.

Eight back shelves and two right shelves. Four reels, two power supplies and two Matter dimmers replace the bar system.

Ten shelf runs · cut targets rounded down to nominal 2-inch intervals
| Location | Quantity | Shelf length | Tape cut target | Design load / shelf | Supply |
| --- | --- | --- | --- | --- | --- |
| Back B1 | 3 | 31¾″ | 28″ | 3.70W | Back · 60W |
| Back B2 | 3 | 30¼″ | 28″ | 3.70W | Back · 60W |
| Back B3 | 2 | 32″ | 30″ | 3.96W | Back · 60W |
| Right gallery | 2 | 60⅛″ | 58″ | 7.66W | Right · 24W |

### One continuous tape run per shelf.

The previous modeled light lengths were 29¾, 28¼, 30 and 58⅛ inches. Nominal 2-inch cut intervals give 28, 28, 30 and 58-inch tape targets. Center each run within the oak. Read the actual printed cut marks before cutting; the nominal inch dimensions are planning targets.

### Two circuits with headroom.

The family data sheet gives 4.5W/m, while the selected SKU page lists 13W per 2.5m. We use the higher 5.2W/m plus a further 10% allowance until a sample is measured. Back: 228 inches / 5.791m, 30.11W design load; 33.13W with the published +10% tolerance. Right: 116 inches / 2.946m, 15.32W design load; 16.85W with tolerance. A 60W and 24W supply provide ample margin. Worst-case currents are 1.39A and 0.71A, each below the controller’s 4A channel limit.

### Warm accent light.

This tape provides 165 lm/ft before the cover. It is selected for gentle shelf illumination; it is not a lumen-for-lumen MITTLED replacement. Sample the longest shelf and tune brightness against the sconces and disc. Changing to higher-output tape requires a new load calculation.

Reel allocation · 8.738m installed from 10m purchased
| Reel · 2.5m each | Cuts | Allocated total |
| --- | --- | --- |
| 1 | 58″ + 28″ | 86″ / 2.184m |
| 2 | 58″ + 28″ | 86″ / 2.184m |
| 3 | 30″ + 28″ + 28″ | 86″ / 2.184m |
| 4 | 30″ + 28″ + 28″ | 86″ / 2.184m |

Each short channel comes from one 1m extrusion; each 58-inch run uses two. Twelve of the fifteen supplied extrusions are allocated. Tape crosses the long-shelf channel join without a splice. Align the milky covers tightly and allow for endcaps and the lead exit. Keep the diffuser removable.

Machine a sample from the actual recessed profile first. Its flange, housing, clips and lead exit define the recess; the older 0.71 × 5/16-inch groove is not automatically approved. Preserve shelf strength and support clearances. [Tape ratings & cut intervals ↗](https://files.plytix.com/api/v1.1/file/public_files/pim/assets/4f/83/3a/5f/5f3a834f4ec13a1b7c75a3f8/texts/4c/09/a6/68/68a6094ccdd28a9aa286d8c3/RibbonFlex-Pro-24V-White-COB-Data-Sheet.pdf) · [Channel details ↗](https://www.armacostlighting.com/products/led-channel-strip-light-diffuser?variant=61837186171250)

CONCEALED, SERVICEABLE WIRING

## Two zones. Ten tidy cable runs.

The supplies make 24V DC; the Matter controllers dim it. Cable lengths are now customizable rather than limited by IKEA proprietary leads.

Accessible 120V outletsSupply AC cords included · mains stays on

BACK / LEFT ZONE

850600 · 60W / 24V supplyFull constant voltage → Matter dimmer input

Sunricher Back dimmer · V+ / CH1−Accessible paired distribution blocks → 8 parallel shelf leads

B1 × 3 · B2 × 3 · B3 × 2Each shelf has its own two-conductor home run

RIGHT ZONE

850240 · 24W / 24V supplyFull constant voltage → Matter dimmer input

Sunricher Right dimmer · V+ / CH1−Accessible paired distribution blocks → 2 parallel shelf leads

Right low · Right highEach shelf has its own two-conductor home run

DIRIGERA ↔ two Matter-over-Thread dimmersBack / Right / combined Shelves groups · wireless control only

### Put the controls where we can reach them.

Mount each supply and dimmer in a ventilated, removable rear service space near its shelf bank. Keep the QR labels, pairing buttons, plug and terminals accessible. The open-back cases provide access; no dedicated full rear panel is required.

### Custom-length cables through the posts.

Plan 18/2 stranded copper, appropriately rated CL2 cable for concealed routes. Buy approximately 100ft initially; measure all ten paths plus service loops before ordering. Each shelf returns separately to its zone. A 25ft one-way branch to a 58-inch strip has roughly 0.11V drop at its +10% load, about 0.4% of 24V. Recalculate for longer leads or a shared trunk.

### Keep the dimmed return intact.

The strip positive goes to the dimmer’s V+ output and its negative returns to CH1− through the distribution blocks. Do not connect the strip negative straight to the supply negative: that bypasses dimming. Do not join Back and Right outputs. Make unpowered connections according to the manufacturer’s diagram.

### Accessible joints, serviceable shelves.

Use compatible 8mm COB connectors or soldered, insulated leads with strain relief. Put bulky connectors in accessible rear lead pockets, not under the narrow diffuser. Label B1/B2/B3 low-mid-high and Right low-high. Separate low-voltage paths from mains; add branch protection appropriate to the wire and supply, and keep all terminations accessible.

Mock up the busiest post before routing the whole set. The existing ⅜-inch rear chase is not verified for multiple jacketed cables; use a wider removable cover if needed and stay clear of bracket screws. Only shelf low-voltage cable runs through the posts. [Exact dimmer wiring diagram ↗](https://www.sunricher.com/media/resources/manual/SR-MT1029-DIM%20instruction.pdf)

THE ELECTRICIAN’S SCOPE

## Replace the ceiling light. Keep the feed simple.

The pendant and L-track are separate fixtures, fed in parallel. Their smart electronics stay powered; dimming happens in the fixture or bulb.

Existing ceiling circuit & accessible boxInspect supply, grounding, box support and switch arrangement

NYMÅNE pendantIndependent ceiling support · integrated LED driver

Listed surface raceway → track feedTK348 + TR118 + TP146 · four GU10 heads

### At the existing light.

Have an electrician isolate the circuit, verify it is de-energized and remove the existing fixture. Inspect the box, grounding, conductor condition and fixture support. Reuse the box for the disc only if its position and support suit the room; add a proper box if the pendant needs moving.

### Feed the L-track.

Use a listed surface-raceway and box arrangement from the ceiling supply to the matching track feed, or a concealed branch if the ceiling is opened. The installer determines the approved transition: the pendant canopy is not assumed to accept an extra raceway or cable. Keep junctions accessible and the SATCO track’s ground/polarity orientation continuous around the L.

### Keep a deliberate short drop.

Target a 5–6-inch total drop below the 95-inch ceiling, about 89–90 inches AFF to the disc’s underside. IKEA supports a closer-to-ceiling placement, but does not list a verified minimum drop here. Check the actual canopy, suspension and permitted cord adjustment. Never alter the supplied strain relief to force the target.

The 4ft + 2ft track begins roughly 24–30 inches off the shelving walls, with final placement marked on the ceiling. Aim three heads across the back shelving and one toward the right gallery; keep beams off the monitor and seated eyes. The pendant provides broad desk/room light. Confirm this arrangement in the actual room before drilling.

### The wall switch.

Remove any conventional phase-cut dimmer from this smart-light feed. Keep a clearly labeled service switch available; use the battery controls for daily lighting. An electrician can arrange a continuously powered smart-light feed or a guarded normally-on switch as permitted locally. Turning off mains makes the ceiling devices unavailable to Matter.

### Sconces and shelf outlets.

Plug the sconces into accessible receptacles and run their factory cords through the visible brass cable runners. Keep cord switches on. Locate accessible outlet capacity for the two shelf-supply plugs before the cabinets go in. Use installed receptacles or a listed accessible distribution solution; no loose extension cord is specified as permanent concealed building wiring.

### California installation review.

Ask the electrician whether this work triggers a permit or lighting/controls requirements for the actual project scope. SATCO’s TK348 listing states it is not T24/JA8 compliant; Matter certification does not establish California energy-code compliance. Resolve that applicability before purchasing ceiling hardware.

[Pendant installation manual ↗](https://www.ikea.com/us/en/assembly_instructions/nymane-led-pendant-lamp-wireless-dimmable-white-spectrum-white__AA-2271446-2-2.pdf)[Track documents & ratings ↗](https://www.satco.com/products/TK348)[Connector specifications ↗](https://www.satco.com/products/TP146)

WALK IN, CHOOSE THE LIGHT

## Four clearly labeled controls.

Mount a quiet row of BILRESA dual-button remotes near the entrance switch. Each has one obvious purpose; no three-mode wheel to remember.

01 / ALL

### Room on. Room off.

Upper button recalls All on. Lower button recalls All off. These are hub scenes across all nine lighting endpoints, assigned through the hub.

02 / DESK

### The two sconces.

On/off the two E26 bulbs together. Hold the assigned brightness button to dim or brighten the desk group.

03 / SHELVES

### The whole oak L.

On/off and dim both shelf dimmers together. The app also exposes Back and Right groups for independent balancing.

04 / CEILING

### Disc and track.

On/off and dim the pendant and four GU10 bulbs as a group. The app retains separate Pendant and Track controls.

Commission these assignments in the current IKEA Home smart app and test one Sunricher dimmer with DIRIGERA and BILRESA before ordering the second. [IKEA documents third-party Matter support](https://www.ikea.com/se/en/customer-service/knowledge/articles/eedg4f80-4032-4g32-9220-3f6gd9304gc2.html), but this exact mixed-brand combination has not been bench-tested. If group/hold dimming is unavailable, validate an external Matter platform and its button automations before committing; that platform is not included in this budget. BILRESA supports groups/scenes, with system-dependent button actions. The direct-pair limit is ten products; the room has nine lighting endpoints. All uses hub scenes; Shelf control targets two dimmers. All-room continuous dimming stays in the app’s room/group brightness control; a preset scene is not a continuous dimmer. [Armacost tape, channel and power-supply manuals ↗](https://www.armacostlighting.com/pages/install-led-lighting)[Button and pairing instructions ↗](https://www.ikea.com/us/en/manuals/bilresa-remote-control-white-smart-dual-button__AA-2664471-1-100.pdf)

Starting scene levels — tune these in the room
| Scene | Desk sconces | Back / right shelves | Pendant | Track |
| --- | --- | --- | --- | --- |
| All on / Welcome | 45% | 35% / 30% | 60% | 35% |
| Work | 60% | 30% / 25% | 80% | 45% |
| Evening | 20% | 20% / 15% | 25% | 10% |
| Display | Off | 50% / 40% | 20% | 40% |
| All off | Off | Off / off | Off | Off |

Keep white-capable lights at 2700K initially. Percentages describe a starting balance, not measured lux or equivalent light output between products. Keep the hub and lighting supplies powered; software off uses standby power.

PARTS & BUDGET

## Lighting budget by section.

Existing US product estimates and planning allowances · checked 03 October 2026. Shared controls are counted once.

### Desk sconces — $25.98

Bulbs for the two desk sconces. Fixture bodies remain a separate selection.

| Item | Quantity | Unit price / allowance | Subtotal |
| --- | --- | --- | --- |
| KAJPLATS E26 | 2 | $12.99 | $25.98 |

### Ceiling — $309.95–389.95

Disc pendant, L-track, four smart bulbs and mounting materials.

| Item | Quantity | Unit price / allowance | Subtotal |
| --- | --- | --- | --- |
| NYMÅNE pendant | 1 | $99.99 | $99.99 |
| SATCO L-track hardware | 1 set | $140–190 allowance | $140–190 |
| KAJPLATS GU10 | 4 | $9.99 | $39.96 |
| Ceiling raceway / mounting | 1 lot | $30–60 allowance | $30–60 |

### Shelf lighting — $414.91–484.91

Back and right shelf zones, including strips, diffusers, supplies, controllers and wiring.

| Item | Quantity | Unit price / allowance | Subtotal |
| --- | --- | --- | --- |
| 171110 COB tape, 2.5m | 4 | $29.99 | $119.96 |
| 960052N recessed profile, five-pack | 3 | $29.99 | $89.97 |
| 850600 Back supply | 1 | $49.99 | $49.99 |
| 850240 Right supply | 1 | $24.99 | $24.99 |
| SR-MT1029-DIM | 2 | $40–60 each allowance | $80–120 |
| 18/2 cable, distribution, joints / protection | 1 lot | $50–80 allowance | $50–80 |

### Shared controls & finishing materials — $227.95–287.95

One hub, four entrance controls and the existing combined small-material allowance. Counted once across the room.

| Item | Quantity | Unit price / allowance | Subtotal |
| --- | --- | --- | --- |
| DIRIGERA, shared | 1 | $139.99 | $139.99 |
| BILRESA controls | 4 | $6.99 | $27.96 |
| Batteries, post covers, grommets, small materials | 1 lot | $60–120 allowance | $60–120 |

**Total room hardware and allowances: $978.79–1,188.79.**

Armacost’s US store listed the chosen 2.5m reels, channels and supplies available when checked. The cheaper 5m/10m 165 lm/ft reels were unavailable, so this schedule uses four 2.5m reels. Reconfirm at checkout. Sunricher’s manufacturer page does not publish a US retail price: $80–120 is a pair allowance, not a delivered quote. Confirm US radio documentation, exact Matter SKU/firmware, shipping, warranty and return terms through [the manufacturer](https://www.sunricher.com/matter-thread-dim-led-cv-controller-sr-mt1029-dim.html); [Domadoo lists the exact model](https://www.domadoo.fr/en/smart-home-products/8787-sunricher-variateur-led-matter-thread-12-24v.html) but is an overseas supplier, not our confirmed California checkout. No bulk purchase is implied.

Excludes sconce bodies, electrical installation and outlet/box additions, permits, shipping, tax and an optional external Matter hub. Wire allowance includes shelf cable and distribution; the separate small-material allowance covers post covers, batteries and grommets. No double-counted IKEA drivers, VÅGDAL leads or ANSLUTA cords remain.

BUILD & COMMISSION

## Prove the details once. Then repeat them.

### 1. Survey and sample.

Mark ceiling placement and outlet/service locations. Check the real sconce socket, one GU10/head fit and the pendant’s shortest permitted drop. Build one long shelf with its tape, channel, end caps, lead and post cover. Trace cable lengths before routing all the shelves.

### 2. Install and label.

The electrician completes the ceiling branch and receptacle work. Fit accessible supply/controller mounts, channel recesses and rear chases. Bench-test every parallel shelf run on its assigned controller, then label both cable ends and keep a service loop. Install brackets and shelf supports clear of those routes.

### 3. Commission the whole room.

Update DIRIGERA and the remotes. Add native Matter bulbs, shelf dimmers and remotes by their QR codes and the IKEA Zigbee pendant through the app’s add-device workflow. Name all nine lighting endpoints, create Back / Right / Shelves / Desk / Pendant / Track / Ceiling groups and assign the four remotes.

### 4. Check daily operation.

Start with one Sunricher controller, one shelf and DIRIGERA/BILRESA. Test All scenes, group dimming and hold behavior before buying the second controller. Then test every installed zone at low brightness for flicker and noise. Power-cycle after commissioning and check recovery. Test an optional external Matter home separately, including individual brightness and bridge endpoints, before treating cross-platform control as commissioned.

The product families have documented integration paths. This page does not claim the specific assembled room has been electrically inspected or paired successfully. The exact mixed-brand remote behavior, shelf machining, power survey and scene assignments remain physical installation checks.

MANUALS & WALKTHROUGHS

## Keep the instructions close.

Exact product manuals for connections and mounting; short tutorials for understanding the sequence. General videos do not override the selected hardware’s instructions.

[Sunricher wiring & Matter commissioning ↗](https://www.sunricher.com/media/resources/manual/SR-MT1029-DIM%20instruction.pdf)[COB tape data sheet ↗](https://files.plytix.com/api/v1.1/file/public_files/pim/assets/4f/83/3a/5f/5f3a834f4ec13a1b7c75a3f8/texts/4c/09/a6/68/68a6094ccdd28a9aa286d8c3/RibbonFlex-Pro-24V-White-COB-Data-Sheet.pdf)[BILRESA button manual ↗](https://www.ikea.com/us/en/manuals/bilresa-remote-control-white-smart-dual-button__AA-2664471-1-100.pdf)[DIRIGERA setup & Matter integration ↗](https://www.ikea.com/us/en/customer-service/product-support/smart-home-dirigera-hub/)
