# Furniture Animation Plan

Animate employees against stationary furniture first. Start with the Compact Walk-Up Copier. It already has a front-facing standing use point, and the button press and paper pickup give us two clear hand contacts. Prove those contacts with a manually triggered actor sequence before adding autonomous use or moving copier parts.

The inventory follows the [furniture catalog](../docs/furniture/index.html), checked against the [furniture source](../Source/Furniture) and its code companions. The source scan found 271 active placeable definitions and two deprecated definitions. The catalog also includes styles registered on stock entries by code. Variants share a row when they can use the same action, with separate notes where the grip, posture, or timing changes. The two legacy drafting definitions stay out of the new animation target list. Their active counterparts are the Tilting Drafting Board surface and the Cel Animation Desk surface.

**Stock** means keep the existing actor action or fit it to our model. **New** means author an actor clip or pose. **Optional** means a low-priority gesture that needs a reason for an employee to perform it. **None** means the item needs no dedicated actor action. The furniture column calls out existing movement to keep and proposed movement to schedule later.

## Desks, tables, seating and dividers

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Pedestal Desk and Bench Desk, including Cubicle Panel Desk, Writing Desk, Crank-Frame Desk and Steel Loop Bench styles | Stock seated work. Fit thighs, forearms and reach to the chair and desk anchors. An optional standing crank turn applies only to the Crank-Frame style. | Static for ordinary work. Reserve a turning handle and moving top for a future crank interaction. |
| Pedestal Corner Desk (Left), Pedestal Corner Desk (Right), Bench Corner Desk (Left), Bench Corner Desk (Right) | Stock seated work. Check the inside-corner clearance and approach separately on left and right configurations. | Static. |
| Tubular Sled Chair, Molded Shell Chair, Split-Back Mesh Chair, Ribbed Executive Chair | Stock sit and rise. Match seat height and back angle. A small executive-chair recline is optional. | Keep fixed frames static. Add swivel or back tilt only on a style with a plausible pivot and a matching body pose. |
| Office Cubicle Wall and its fabric, glass and rail variants | None. | Static. |
| Chamfered Timber End, Chamfered Timber Middle, Racetrack Laminate End, Racetrack Laminate Middle, Steel-Frame Project Table End, Steel-Frame Project Table Middle | Stock sitting or meeting pose at the available seat. Optional page turn and short explanatory gesture for meeting participants. | Static across the complete assembled run. |
| Lounge Couch, Lounge Leather Couch, Lounge Modern Couch, Lounge Waiting Chairs, Lounge Padded Chair | Stock sitting. Check the low sofas and linked waiting seats individually. Optional relaxed weight shift or lean. | Static frames. Cushion compression is optional. |
| Lounge Table | Stock seated eating or conversation only where the arrangement already supports it. | Static. |

## Computers and workstation gear

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Starter Computer, 90s Office Computer, 2000 Office Tower, RGB Mesh Tower, 2030 Office Computer | Stock typing, work idle and repair. Fit hand targets to the actual keyboard and pointing device, including integrated desktops. | Keep screen and case power feedback. A later pass may add a subtle fan or activity light where it reads. |
| 1995 Office Laptop, 2000 Office Laptop, RGB Office Laptop, 2030 Office Laptop | Stock seated work as baseline. New compact typing and pointing poses for tight keyboards, trackball, trackpad and kickstand layouts. Optional open or close only on clamshells. | Follow existing screen power. A hinged lid can track a hand if the model supports opening and closing. Keep kickstand style separate. |
| 2000 Office Monitor, RGB Widescreen Monitor, 2030 Office Monitor | Stock screen gaze. Shift the head and eyes between panes on paired or stacked styles. | Keep existing power and display behavior. No stand motion during ordinary work. |
| 2000 Office Keyboard, RGB Compact Keyboard, 2030 Office Keyboard, Slim Aluminum Keyboard | Stock typing to start. New finger and wrist placements for split halves, compact layouts and the side control deck. | Leave keycaps static in the first pass. Later depress a few visible keys or turn the side dial at contact. |
| 2000 Office Mouse, RGB Mouse, 2030 Office Mouse | New pointing variations over a shared seat pose. Slide ordinary mice, roll a trackball with the appropriate finger or thumb, and glide two fingers on a trackpad. | Small translations for loose mice and rotation for visible balls. Trackpad stays in place. Keep powered lighting. |
| Tilting Drafting Board, Parallel-Rule Drafting Board, Edge-Lit Drafting Station, Drafting Stand | New seated drafting. Brace the sheet, place the pencil, and draw long strokes. Add a ruler slide or grip change where appropriate. The stand borrows the action from the mounted surface. | Later slide the parallel rule and light the edge-lit panel. Tilt only a board with a matching latch and hand grip. Keep the stand static. |
| Cel Animation Desk, Storyboard Desk | New seated drawing. Pin or flip a cel at the registration pegs, then trace. On the storyboard desk, move between boxes and turn the page. | Lightbox glow or lifted cel later. Let paper or cels follow the hand, then settle back to their anchors. |
| Starter Drafting Supply Kit, Cel Animation Supply Kit, 2000 Drafting Supply Kit, 2015 Storyboard Supply Kit, 2030 Precision Drafting Kit | Optional pick up and replace a pencil, eraser or ruler as part of the parent drafting action. | Fixed kit. Move only the selected prop. |
| Spiral-bound Sketchbook, Reference-Card Stand | Optional hold and flip a sketchbook page or glance at the reference card while drawing. | Page turn or small card swap later. Stand stays fixed. |
| Compact Synth Workstation, Studio Music Workstation, Compact MIDI Keyboard, Weighted-Key Scoring Console | New seated playing. Use chords and one-handed knob adjustments on the compact synth. Use a wider two-handed span and longer phrases on studio gear and weighted keys. | Later move visible keys and knobs together with the fingers. Keep display and meter cues tied to the station state. |
| Desktop Patch Bay, Nearfield Monitor Speaker | Optional plug or remove a patch lead. The speaker only needs a listening glance if part of the studio action. | Later move a cable end with the hand. Meter or power light on the speaker if visible. |
| Printing Calculator, Pocket Calculator, Graphing Calculator, Flip-Cover Scientific Calculator, Programmable Numeric Pad, Round-Key Desktop Calculator, Thumbwheel Calculator | New short one-handed entry sequence. Pull a print strip, flip the cover or roll the thumbwheel only on the relevant style. | Later add paper feed, the cover hinge or thumbwheel rotation. Other calculators can update a display. |
| Illuminated Tracing Board, Desktop Digitizer, Compact Pen Tablet, Tilted Pen Display, Studio Pen Display, Ultrathin Pen Display | New seated stylus loop. Rest one hand at the edge and fit pen-tip and wrist angles to flat or tilted surfaces. | Keep the existing powered display where present. A later cursor or stroke can follow the stylus tip. |
| Padded Studio Headphones, Wired Headphones on Stand, Folding Wired Headphones, Wireless Headphones with Charging Cradle, Wireless Earbuds with Charging Case | Optional lift and wear or remove. Use both hands for headbands and fingertip placement for earbuds. | Later transfer the held prop to the head and back. Hinge the earbud case only if separately modeled. |
| Wire Inbox, Stacked In/Out Tray, Upright File Sorter | Optional retrieve or file a sheet. Use horizontal pulls for trays and an upward pull for the sorter. | Paper moves with the hand. Trays and sorter stay fixed. |
| Desktop Task Display, Desktop Kanban Board, E-Paper Task Rail | Optional short glance, tap or card reposition. Fit physical card grips separately from display taps. | Later change the display or transfer a card. |
| Rotary Desk Phone, Push-Button Desk Phone, Multiline LCD Phone, Call-Center Handset, Conference Speakerphone, Desktop Communications Hub | New seated answer, listen and hang up for handsets. Add a rotary finger sweep, button press or line select as appropriate. Speakerphone and hub use a tap and short speaking gesture. | Later move the handset and cradle contact, dial or line lights. Speakerphone stays in place. |

## Office equipment

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Compact Walk-Up Copier | **First new clip.** Stand at the control panel, press Start, wait briefly, then take a page from the output tray. Test the two reaches with everything fixed. | Later light the panel and feed out a sheet. Add a lid only once ordinary pickup works. |
| Analog Pedestal Copier, Side-Sorter Copier, Digital Multifunction Tower, Department Copier with Finisher | New shared copier sequence with separate panel and output targets per model. Reach to the side sorter or finisher where fitted. Add a two-handed original-paper placement only for a lid pass. | Later move paper, indicator lights and any style-specific lid or sorter parts that have separate meshes. |
| Dot-Matrix Printer, Compact Inkjet Printer, Boxy Office Laser, Desktop All-in-One, Ink-Tank Printer, Low-Profile Office Printer | New short standing or seated paper pickup based on placement. Tear a continuous form on the dot-matrix model. Optional reload paper or scan on the applicable model. | Later add feed, paper emerging and a brief status light. Lid movement only on an accessible scanner. |
| Overhead Projector Cart | New standing place, adjust and remove a transparency, then point toward the screen. | Later switch on the light and update the projected image with the sheet. |
| Portable Tabletop Projector, Ultra-Short-Throw Projector, Ceiling-Mounted Conference Projector, Ceiling Ultra-Short-Throw Projector | Optional tabletop button press or presenter remote gesture. Use the remote for ceiling units. | Later switch on the lens and projected image. Keep housings fixed in ordinary use. |
| Pull-Down Projection Screen | New standing reach, grip and pull. Release upward in a separate reset action. | Later drop and retract the screen following the pull bar. |
| Rolling Team Board, Wide Rolling Team Board, Small A-Frame Chalkboard, Wide Wood-Frame Chalkboard, Slim Rail Whiteboard, Wide Slim Rail Whiteboard, Compact Wall Chalkboard, Wide Wall Chalkboard | New standing write, step back and erase. Share the pose across wall and floor boards and set the hand target by writing height. | Board remains fixed while writing. Later show marks and animate wheels only if a separate push action is added. |
| Compact Corkboard | Optional reach to pin or remove a notice. | Move only the notice or pin. |
| Square Quartz Clock | None. | Optional minute-hand step on styles with visible hands and a separate pivot. |

## Lighting

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Banker's Desk Lamp and its gooseneck and swing-arm styles | Optional pull-chain, switch press or shade adjustment where a style has a reachable control. | Preserve normal light operation. Later pivot only separately modeled shades or arms. |
| Lounge Floor Lamp, Twin-Post Floor Lamp | Optional floor-switch or reachable stem-switch tap. | Preserve normal light operation. Static frames. |
| Capsule Wall Sconce, Ribbed Opal Drum, Suspended Louver Strip, Brass-Ring Floor Puck, Louvered Path Bollard, Low Hooded Deck Light, Oval Bulkhead Sconce, Folded-Steel Downlight | None in ordinary use. Reuse stock repair at the appropriate height where supported. | Keep normal light switching, including existing outdoor low-light behavior. |

## Storage

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Folded Steel Shelf, Lounge Bookshelf | Optional shelf reach or book pickup at the appropriate height. | Static shelves. Move only a held item. |
| Steel Filing Cabinet, One-Drawer Filing Cabinet, Two-Drawer Filing Cabinet, Three-Drawer Filing Cabinet, Four-Drawer Filing Cabinet | New reusable grip, pull, file and push sequence at low, middle and high handle positions. For the steel cabinet's other styles, swap in a tambour lift or open-shelf reach where appropriate. | Later slide only the selected drawer or tambour. A bookcase has no moving door. |
| Office Storage Cabinet | New standing side-slide and file reach for the sliding-door credenza. | Later slide one leaf inside its own unit. Adjacent cabinet-run modules stay fixed. |

## Décor and finishes

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Spiral Notepad, Yellow Legal Pad, Planner with Sticky Notes | Optional short writing, page turn or sticky-note placement at a desk. | Move the page or note with the hand. |
| Mesh Pen Cup, Ribbed Ceramic Pencil Cup, Low Stationery Caddy | Optional pinch and lift a pen during another action. | Fixed container. Only the chosen prop moves. |
| Brick Phone Stand, Flip Phone Cradle, Candy-Bar Phone, Smartphone on Charging Puck, Pen PDA, Early Tablet in Folding Case, Tablet Folio | Optional lift, glance and dock. Use a thumb on phones, a hinge on flip devices or a stylus on PDA and tablet styles. These are decorative devices. | Later animate applicable hinge, screen cue or docked and held prop states. |
| Archive Box Stack, Open Equipment Tote, Rolled Plan Bin, Work Bag, Office Supply Trolley, Copy Paper and Toner | Optional select a folder, tool, rolled plan or supply. Use a lower reach for floor props and a push only if a trolley route exists. | Static by default. Later animate a handled item, flap or trolley wheels only during a matching action. |
| Office Wall Art, Game Art, Product Art, carpet patterns, Laurel Medallion, Faceted Column | None. | Static, including artwork, carpet patterns and award finishes. |
| Cane Palm, Low Split-Leaf Planter and Square ZZ style, Glazed Jade Pot, Terracotta Barrel Cactus | None in ordinary use. | Static. |

## Kitchens, canteens and breakrooms

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Kitchen Fridge, Kitchen Mini Fridge | Stock cook and packed-lunch interactions first. Check handle side, height, door clearance and meal pickup on each style. New high or low reach only where the fit calls for it. | Keep the companion's existing hinges. Check that opening starts at hand contact and closes on completion or interruption. |
| Kitchen Range | Stock cook. Fit stirring and serving reach to the hob. Optional pot handle or utensil grip. | Preserve stock stove behavior. Simmer or steam only while cooking. |
| Countertop Cooker | Fit the existing meal detour's stock pose first. New press, open, load and collect motions can share a reach but need different gestures for the microwave hinge, air-fryer basket and toaster-oven door. | Keep the existing heating and moving fronts. Later align front motion to the hand, with a closed and idle recovery pose. |
| Kitchen Instant Coffee, Kitchen Coffee, Kitchen Espresso Machine | Stock coffee routine first. New kettle lift and pour, carafe lift and pour, or espresso cup placement with lever pull or button press, using the relevant style. | Later move the kettle or carafe with the hand and animate the reachable lever or button. Show liquid only during a pour. |
| Kitchen Serving Tray, Kitchen Serving Table | Stock cook placement and meal pickup where available. Optional two-handed carry for a full tray or a short serving reach across the counter. | Static counter. Move the tray or meal only while held. |
| Chrome Dish Rack, Maple Knife Block, Upright Paper Towel Holder | Optional set down a dish, draw a kitchen tool, or pull and tear a towel as part of kitchen work. | Fixed fixtures. The selected dish, tool or towel moves. |
| Kitchen Base Cabinet, Overhead Cabinet | Optional cabinet reach with different hand heights. Use the low and overhead reach poses to check door clearance. | Later hinge only the selected door. Cabinet-run structure stays fixed. |
| Lounge Vending Machine | Stock vending interaction first. New panel press and low pickup if the style needs clearer contact. | Later cue selection and animate the product drop and pickup flap where fitted. |
| Lounge Water Cooler | Stock drink routine first. New cup placement, lever press and cup lift for differing spout or dispenser layouts. | Later animate a lever, a brief stream and the held cup. |
| Floor TV, Tabletop TV, Lounge TV | Stock watching posture where available. Optional seated remote press or standing dial turn on a CRT. | Keep screen playback. Later add a short power-up or channel cue tied to the action. |
| Arcade Cabinet | **New solo activity.** Plant feet at the player marker. Hold the joystick with one hand and alternate button presses with the other. Add a brief release and step back. | Later move joystick and buttons, then drive screen and marquee cues. |
| Pinball Machine | **New solo activity.** Pull the plunger on the appropriate side, settle both hands at the cabinet edges and alternate flipper taps. | Later move plunger, ball and flippers and update the score or playfield lamps. |
| Foosball Table | **New two-player activity.** Fit both long-side stance markers. Alternate grip, short pull and wrist roll on reachable rods. Begin with one player's clip, then pair the second. | Later translate and rotate the eight rods on their authored axes and move the ball. Drive outcomes separately from incidental hand motions. |
| Air Hockey Table | **New two-player activity.** Fit each goal-end stance. Slide the dominant arm with the mallet, keep the opposite hand at the rail, and recover after each stroke. | Later move the mallets, puck and end scores. Keep puck motion inside the rails. |

## Restrooms

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Two-Piece Toilet and tankless and skirted styles | Stock toilet routine. Fit stand and sit alignment and keep use discreet. Optional flush reach at the actual handle or button. | Later move compatible flush controls or seat and lid. Use the stock completion state for any water cue. |
| Toilet Paper Holder | Optional short pull during the toilet routine if the holder is reachable from that seat. | Later rotate the exposed roll or show the moving paper end. |
| Pedestal Sink, including wall basin and vanity styles | Stock handwashing. Fit both hands to the faucet and basin before changing the clip. | Preserve any inherited wash cue. Later turn handles or add a short water stream aligned with wash contact. |
| Countertop Soap Dispenser, Wall Soap Dispenser | Optional press with one hand and catch with the other as part of handwashing. Use the correct dispenser height. | Later depress the pump or cue the sensor. |
| Paper Towel Dispenser, Hand Dryer | Optional reach and pull a towel, or hold and turn hands in the dryer zone. Both need a separate post-wash trigger if implemented. | Later feed a towel or toggle the dryer indicator and airflow cue. |
| Bathroom Mirror, including Small Bathroom Mirror | None required. Optional brief look up at the end of handwashing. | Keep the existing reflection behavior. Fixed frame. |
| Restroom Shower | Stock shower action and privacy first. Fit controls and standing position for the exposed riser and slim panel. | Keep stock water cues. Later turn only a reachable control during start or stop. |
| Open-Top Trash Can, Lidded Trash Can | Stock disposal and janitor service where supported. Optional lid or pedal gesture only on the matching style. | Keep stock fill behavior. Open top stays fixed. Check the existing lid behavior against disposal and service before adding motion. |

## IT, reception and service rooms

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| IT Station, IT Workbench | Stock seated IT work and applicable repair. Optional inspect, probe and set down a part on a bench in a later technician activity. | Keep station displays on their native power state. Workbench stays fixed. |
| IT Straight Bench, IT Corner Bench, IT Drawer End | None for the assembled surfaces. Optional drawer reach on the end if added to the workbench activity. | Static. Later slide an individually modeled drawer only when used. |
| Electronics Repair Mat, Diagnostics Dock, Rolling IT Parts Cart | Optional probe a board, insert a device or reach into the cart. Reserve cart pushing for a real transport task. | Later move the tested device, change a dock light, or roll the cart during transport. |
| Reception Desk, Reception Straight Counter, Reception Corner Counter, Reception End Cabinet | Stock receptionist and visitor poses at their separate points on the desk. New small greeting or handoff can layer over them. Counter extensions carry the poses only through their parent station. | Keep counters fixed. Later move any handed-off badge or paper. |
| Visitor Sign-In Stand, Badge Printer and Tray, Freestanding Reception Brochure Rack | Optional write or tap to sign in, collect a badge, or take a brochure. Put each reach on the accessible side of its prop. | Later move pen, badge or brochure. A badge can feed into the tray. |
| Wall Directory, Coat Rack, Umbrella Stand | Optional glance and point at the directory, or hang and remove a carried coat or umbrella if a visitor activity uses them. | Fixed fixtures. Move only the carried prop. |
| Cleaning Cart, Janitor Shelving | Stock janitor cleaning remains the baseline. Optional take a tool or supply and return it. A push loop needs a linked route. | Static shelving. Cart wheels and tools move only with a matching action. |

## Servers and networking

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Tabletop Servers and Tower Server housings, including Upright Tabletop Server, Drive Tray Server and Louvered Tower Server, plus single-slot styles where registered | Stock repair at the inherited service point. Optional inspect or slide a tray where the equipment exposes one. | Keep stock operation and indicators. Later move a service tray only on a supported style. |
| Server Racks, including Open Frame Server Rack and Dual Bay Server Cabinet | Stock repair first. New rack service reach for low, middle or high bays, with a door grip on the closed cabinet. | Later move one tray or one cabinet door. Keep existing server state and stock hardware indicators. |
| Router, Desktop Modem Bank, Wall-Mounted Patch Panel | None in ordinary use. Optional standing cable plug or seated diagnostics for a future IT task. | Static decorative gear. A later action can move the cable end or show a momentary status light. |
| Rooftop Reception Tower, Weatherproof Junction Box, Low-Profile Receiver Dish, Pad-Mounted Telecom Cabinet | None in ordinary use. Optional ground-level inspection or service-panel reach if there is a real service task. | Static decorative equipment. Later move only a reachable service panel. |

## Security and fire safety

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Security Camera, including Vintage Box Camera, Smoked Dome Camera and Yoke-Mount Camera | Stock repair at the correct mounted height. No routine guard action at the camera. | Keep the recording indicator. Optional slow head turn only on a style with an actual pivot. |
| Security Desk, Checkpoint Straight Counter, Checkpoint Corner Counter, Checkpoint End Pedestal | Stock guard post on the working Security Desk. Optional visitor stop, document check and wave-through. Extensions remain passive. | Static counters. Later transfer only the inspected document or badge. |
| Surveillance Desk, Surveillance Rear Worktop, Surveillance Corner Worktop, Surveillance Rack End | Stock seated surveillance and repair at the working desk. Optional glance across feeds and short control-panel reach. Side and rear modules stay passive. | Keep the live feeds. Later add a brief feed-selection cue. Modules stay fixed. |
| Radio Charging Cradle, CCTV Control Pad, Wall-Mounted Security Key Cabinet | Optional lift and dock a radio, tap a control, or retrieve a key. Add only when the guard has a reason to use the prop. | Later transfer radio or key, show a button cue or hinge the key cabinet door at contact. |
| Ceiling Smoke Alarm, Wall Smoke Alarm | None during an alarm. Use stock height-appropriate service only if the item exposes it. | Keep the existing fire indicator and reset behavior. |

## Outdoor furnishings and site utilities

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Slatted Courtyard Bench, Slatted Courtyard Chair, Rectangular Lunch Table, Folded-Steel Terrace Bench, Perforated Café Chair, Round Bistro Table | Stock sit, eat and stand at the linked seat. Check bench positions individually. | Static frames and tops. |
| Concrete Trough Planter, Square Metal Planter | None. | Static. |
| Enamel Cart BBQ, Stainless Grill Island | Stock cook flow. New standing turn or tong gesture is a later option, with separate high and low surface checks. | Keep stock stove operation. Later add a heat cue or hinged lid only if appropriate for the style. |
| Exterior Service Ladder, Galvanized Ladder Section, Caged Ladder Section, Leaning Ladder | None for current decorative placement. A climb would need a connected route, enter and exit poses, and tested hand and foot contacts before authoring a full loop. | Static, including the stacked sections. |
| Low-Profile Black Solar Array, Weatherproof Battery Cabinet, Helical Wind Turbine | Stock maintenance where exposed. Optional inspect or open a safe, reachable service panel. | Keep existing solar operation, battery state and wind-driven rotor motion. Optional status light or service panel later. |

## Heating, cooling and ventilation

| Furniture | Character animation | Furniture animation |
| --- | --- | --- |
| Reflector Dish Heater, Enamel Radiant Bar, Sectional Gas Boiler, Side-Discharge Heat Pump, Cast-Iron Column Radiator, Low Baseboard Convector, Cast-Iron Bar Register | Stock repair where supported. None during ordinary operation. | Keep warm-up emission and power feedback where present. Fixed grilles and housings. |
| Three-Blade Sweep Fan, Stepped Through-Wall AC, Portable Floor AC, Twin-Fan Roof Unit, Twin-Slot Ceiling Beam, Brushed-Aluminum Slot Register | Stock repair at floor, wall, ceiling or roof height where supported. Optional button press only for the reachable portable unit. | Keep existing blade or fan motion where implemented. Fixed grilles and hose. |
| Hooded Server Exhaust, Round Wall Diffuser | Stock repair where supported. No daily user action. | Preserve exhaust rotor motion. Diffuser stays fixed. |
| Desk Fan, Standing Fan | No routine action for occupancy-switched fans. Optional reach or crouch to tap an accessible switch. | Keep existing visible blade motion and the tower fan's status indicator. |
| Short Air Purifier, Tall Air Purifier, Commercial Air Scrubber | Stock maintenance where supported. Optional low or tabletop filter service if given an actual service task. | Keep power indicators. Later open a service panel only for a matching action. |
| Slatted Felt Tile, Perforated Steel Tile, Seamed Fabric Diamond, Stepped Cork Hex | None. | Static acoustic panels. |
| Interior Duct Straight, Interior Duct Elbow, Interior Duct Tee, Interior Duct End Cap, Interior Duct Grille, Interior Duct Roof Riser | None. | Static decorative duct pieces. |
| Exterior Duct Straight, Exterior Duct Elbow, Exterior Duct Tee, Exterior Duct End Cap, Exterior Duct Grille, Exterior Duct Roof Collar, Exterior Duct Equipment Adapter | None. | Static decorative duct pieces. |
| Wall Thermostat, including Round Dial Thermostat, Slider Thermostat and Digital Thermostat | Optional turn, slide or tap. The current fixture is decorative. | Later move the relevant control or change the display. A functional setpoint would require its own controls. |

## Character animation order

1. **Compact Walk-Up Copier.** Author a standing start-button reach and paper pickup against the fixed model. Set contacts from the actual panel and tray, use one neutral actor and a static paper proxy, and return cleanly to stock idle. The five copiers have front-facing use points but are currently decorative. Start with a manual test trigger before deciding who should use them.
2. **Arcade Cabinet, then Pinball Machine.** Build one self-contained solo play loop and release before trying the second control layout. The lounge games have authored stand positions. They still need activity routing.
3. **Foosball Table, then Air Hockey Table.** Prove the near-side grip or stroke on a static table. Add the second slot, synchronized start and safe release when one participant leaves. Test one- and two-actor cancellation before adding ball, puck or score movement.
4. **Drafting and seated desk accessories.** Reuse the seated baseline for pen strokes, page turns, typing variations and brief taps. Add the music variants after checking the shared seated hand targets.
5. **Kitchen, restroom, and staff refinements.** Check the stock poses against our handles, counters and seats first. Add only the replacements that improve visible contact. Keep the stock role and job logic in control of existing actions.

For the first pass, preview each action against fixed start, contact and release markers. Check the approach, hand contact and return to stock animation on a rotated model and on two different actor builds. Before enabling autonomous use, test an occupied point, cancellation, pause and fast-forward, and saving or loading mid-action. Start the collection checks with MegaMod Data and Core enabled. Keep original activity clips and their routing with **Enterprise Edition Animations - Code Mod**, and ordinary furniture behavior with **Enterprise Edition Furniture - Code Addon**. See [Project Direction](Project%20Direction.md) and the local [animation and interaction map](../../Resources/Research/Maps/Vanilla%20Animation%20and%20Interaction%20Map.md).
