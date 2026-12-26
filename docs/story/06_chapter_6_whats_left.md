# Below Broadway — Script & Mission Design: Chapter 6 (Finale)

**Episode:** Chapter 6 (*What's Left*)
**Setting:** Downtown LA Post-Storm Graveyard Shift (Spring & 3rd -> 4th Street Bridge Abutment, Human POV) -> Arts District / Skid Row Morning Rebuild -> Shuttered Broadway Theater Overhang (Rat POV)
Target Playtime: 35–45 minutes (15–20 min Human POV Inversion + 20–25 min Rat POV Epilogue & Finale)
**Design Pillars:** Playable POV inversion exposing human sensory blindness, quiet non-preachy empathy for the "antagonist," unhurried emotional decompression after five chapters of dread, and a final tactile choice that resolves every persistent decision made across the campaign.

# 1. The POV Inversion Design (Human vs. Rat Perception)

For the first and only time in Below Broadway, the camera rises from four inches to 5 feet 10 inches (first/tight over-the-shoulder third-person human perspective). Rather than feeling powerful, stepping into human shoes feels shockingly numb, heavy, and blind.

## Sensory Comparison

| System | Rat POV (Chapters 1–5 & 6.3–6.4) | Human POV — Hector Morales (Scenes 6.1–6.2) |
|---|---|---|
| **Camera Height & Lens** | 8–10 cm off concrete; macro shallow DOF; boots and tires are towering weather systems. | 175 cm eye level; flat, tired 35mm documentary framing; curbs, drains, and cracks barely register unless crouched. |
| **Scent & Thermal Layers** | Rich amber, violet, rust, and pale blue-gray trails; night heat shimmer mapped in real-time. | Completely disabled. Pressing the Scent Focus button yields only a dull, quiet breath—forcing the player to feel how blind humans are to the world beneath their feet. |
| **Audio & Vibration** | Sharp pavement tremors, individual claws, distant pipes, muffled giant voices, structural sub-bass. | Crisp human-level dialogue, truck cab radio, boots crunching gravel, heavy metallic clink of the brass key ring on Hector's own belt. |
| **Core Interactions** | Gnaw, squeeze, carry-weight jaw burden, shadow-hop, scent-track, whisker proximity detection. | Drive pickup cab, toggle LED flashlight, log work-order clipboard, carry stainless sprayer tank and steel catch-pole. |

# 2. Chapter 6 Beat Sheet

| Beat | POV & Location | Primary Mechanics & Storytelling | Emotional / Narrative Turn |
|---|---|---|---|
| **6.1 Graveyard Overtime** | Hector Morales (Human POV) — White municipal-contract pickup & Spring & 3rd alley (2:15 AM) | Walking backward through the player's own Ch. 2 & 4 locations at human scale; checking sealed vents & wet bait boxes. | Humanizing "The Exterminator" without sentimentality: tired graveyard worker covering rent and dental bills, completely unaware of the tragedies four inches below him. |
| **6.2 The Beam (Mirror Climax)** | Hector Morales (Human POV) — 4th Street Bridge wet gravel embankment (3:30 AM) | Descending with LED flashlight & catch-pole; replaying the exact final shot of Ch. 5 from above; live human choice. | Seeing the tiny, shivering, scarred rat pinned in the concrete pocket—and choosing to click the flashlight off and walk away. |
| **6.3 Washed Clean** | Rat POV — 4th Street Bridge -> Arts District -> Skid Row sunrise (6:00 AM) | Return to four-inch scale; ultra-clear post-storm scent vision; quiet traversal past waking morning commuters. | Decompression after the storm. Passing Mariah (wearing Eli's Saint Jude pendant) seated near Carlos and his dog from Ch. 1—quiet proof that small acts ripple outward unseen. |
| **6.4 The Overhang (Finale)** | Rat POV — Shuttered 1930s Broadway Theater overhang (6:45 AM) | Returning to Prologue Scene 0.2's terrazzo tiles; resolving the Relic & Cinder campaign state. | The final untimed decision: lay down Pops' wedding band on the bare tile and move on unburdened, or clamp down on the red shoelace and carry his memory back into the city. |

# 3. Scene-by-Scene Playable Script

## Scene 6.1 — GRAVEYARD OVERTIME (HUMAN POV)

**INT. WHITE PEST-CONTROL PICKUP -> EXT. SPRING & 3RD ALLEY — 2:15 AM**

The screen fades up from black. There is no violin, no heartbeat thrum, no whisker-level dust shimmer. Only the heavy, mechanical slap-slap of aged windshield wiper rubber across a wet windshield.

The camera sits at shoulder-level inside the cab of a 2008 Ford Ranger. Hector Morales leans back against the cracked vinyl headrest, one hand resting on the steering wheel, staring blankly through the rain-slick glass.

On the dashboard sits a half-empty Styrofoam coffee cup, cold and dark around the rim. Clipped to the sun visor is a pale-yellow dental appointment reminder card with a balance circled in blue ballpoint ink. Beside it, clipped to a scuffed aluminum board, rests the municipal carbon-copy route sheet.

The cab's radio plays AM 980 at low volume:RADIO ANNOUNCER (V.O.)*"...storm cell moving east past San Bernardino, river levels receding rapidly ahead of morning rush. Street Services reports localized ponding along Fourth and Mission, with maintenance crews working priority diversions through six A.M..."*

Prompt appears: **[Take Equipment & Exit Vehicle]**.

Hector reaches across to the passenger seat. The stainless steel pump sprayer clanks heavily against the passenger door jamb as he shifts it. He lifts the heavy aluminum Maglite, turns the rubberized bezel until the harsh, cool beam cuts across the cab, and clicks the door handle open.

The player steps down onto the asphalt.

The perspective is shockingly high—175 centimeters above the road. The cracks and drainage grates that commanded intense navigation throughout the campaign are now mere smudges underfoot. Every step forward produces the exact acoustic profile that meant terror in Chapters 1, 2, and 4: the wet, heavy thud of Vibram-soled work boots on asphalt, accompanied by the distinct, rhythmic clink-clink-clink of a brass key ring clipped to a leather belt.

Hector walks into the service alley behind the gastropub.

At the base of the brick wall sit three black plastic bait stations. Hector crouches down with a grunt. He inserts the two-pronged plastic key, pops the lid, and checks the green paraffin blocks inside. They are swollen with water, untouched. He wipes the moisture with his thumb, latches the box shut, and makes a pencil mark on his clipboard.

He turns the beam toward the annex foundation—the sealed warren from Chapter 4. The galvanized mesh plates are firmly bolted into the concrete mortar.

*Dynamic Branch Check:*

- **If** **ERelicState == LostInSealedWarren:** As Hector sweeps his beam across the bottom edge of the plate, the light catches a dull metallic glint—a worn brass wedding band knotted to a soaked strip of red lace, jammed hopelessly between the wire weave and the masonry. Hector pauses, leans in six inches, squints, mutters *"—huh..."* under his breath, taps the plate once with the flashlight barrel to ensure it is solid, checks the SEALED / INTACT box on the form, and stands back up.

- **If** **ERelicState != LostInSealedWarren:** The concrete is blank, clean, and scarred only by drill anchors. Hector ticks the box without pausing.

Hector walks past the recessed granite doorway near the corner. In Chapter 2, this was Mariah's sheltered alcove. Now it is completely vacant, scrubbed bare by city pressure hoses, glistening under streetlamps.

Hector returns to the Ranger, drops the clipboard onto the passenger seat, pulls the door shut with a heavy metallic latch, and twists the ignition. The engine turns over with a rattling exhaust hum as the truck backs into the street, heading east toward the river bridges.

## Scene 6.2 — THE BEAM (THE MIRROR MOMENT)

**EXT. 4TH STREET BRIDGE CONCRETE ABUTMENT — 3:30 AM**

The pickup sits idling on the wet shoulder of the 4th Street Bridge, hazard lights casting slow, rhythmic pulses of amber against the wet concrete balustrade. Down below in the concrete channel, the LA River roars with receding floodwaters, throwing up plumes of cold gray spray.

Hector steps down onto the gravel maintenance track beside the bridge abutment. He carries the Maglite in his left hand and the long galvanized catch-pole in his right.

His shoulder radio crackles with dispatcher static:DISPATCH (V.O.)"...unit fourteen, city sanitation logged displaced rodent activity near the Fourth Street drainage pockets after the river crest, go ahead and clear the abutment before sunrise..."

Hector presses the push-to-talk button on his shoulder mic, exhaling a pale plume of steam into the night air:HECTOR
"...copy."

He picks his way carefully down the slick mud-and-gravel embankment. The footing is unsteady; his boots slip two inches in the gravel before catching purchase. He approaches the low concrete archway where the bridge structure meets the riverbank bedrock.

Tucked into the corner is a narrow drainage recess—the exact pocket where Chapter 5 ended.

Hector raises the flashlight. The stark white cone of light hits the back wall.

Sitting four inches off the wet gravel, pinned in the dead-end recess, is the scarred brown rat.

From this human height, the animal looks impossibly small. It is soaked to the skin, its flanks heaving in frantic, shallow breaths. Its left ear is jagged and torn; mud cakes its whiskers. It does not bolt. It simply cowers against the wet masonry, blind in the glare, its small black eyes reflecting two cold pinpricks of light.

*Dynamic Branch Detail:*

- **If** **ERelicState == HeldAtBridge:** Clutched tightly against the animal's front paws is the brass wedding band, its frayed red shoelace tucked under its chest. Hector lowers the flashlight beam by two degrees, tilting his head. He stares at the ring—recognizing the familiar shape and metal patina of a human token.

- **If** **bCinderAliveAtBridge == true:** Shivering behind the scarred rat's left hip is Cinder—the juvenile soot-gray rat from Chapter 3. Cinder tries to bury his face under the adult's flank, trembling uncontrollably, while the scarred adult holds its ground, shielding the smaller body from the light.

- **If alone and empty-jawed:** The exhausted rat sits entirely alone on the bare concrete, whiskers quivering, front paws curled up to its bruised chest, staring straight up into the light without flinching.

Hector kneels slowly down onto one knee. The gravel crunches under his weight. He rests the catch-pole horizontally across the mud.

Two interactions present themselves:

- **The Catch-Pole / Wand:** If the player targets the catch-pole and presses the interaction trigger, Hector grips the steel shaft, lifts it three inches off the gravel, hesitates, exhales slowly through his nose, and lays it back down into the dirt. The game does not allow violence here; Hector is not a monster, merely a tired man at the end of an eight-hour shift.

- **The Compassion Interaction:** The player highlights the flashlight toggle button. Hector clicks the switch **OFF**.

Total darkness folds over the drainage pocket, broken only by the ambient amber haze of the streetlamps on the bridge deck above.

Hector reaches into the pocket of his damp canvas jacket. He pulls out a crushed cellophane sleeve containing two saltine crackers, leftover from his dinner break. He quietly pinches the plastic open, breaks the crackers apart without sudden movement, and lays the dry saltines gently onto the flat stone ledge two feet in front of the drainage alcove.

Hector stands up. His knees pop audibly in the quiet mist.

He pulls the carbon-copy clipboard from his jacket, uncaps his ballpoint pen, and checks the box on line seven:

[X] 4TH ST ABUTMENT — INSPECTED / CLEAR — NO INFESTATION FOUND



He turns and walks back up the gravel slope toward his truck. The door opens, shuts, and the Ranger's red taillights sweep across the bridge railing as it drives away.

The screen cuts cleanly to black on the fading sound of the truck's engine.

## Scene 6.3 — WASHED CLEAN (RETURN TO FOUR-INCH POV)

**EXT. 4TH STREET BRIDGE -> ARTS DISTRICT -> 3RD STREET CORRIDOR — 6:00 AM**

The camera fades up instantly at four inches off the ground.

The visual shift is immediate and electric. The world is vast, towering, and filled with micro-detail once more. The pink-gold dawn light breaks across the underside of the 4th Street Bridge, illuminating individual water droplets hanging like suspended lanterns from the concrete reinforcement wire.

The choking chemical smell and violent stormwater rush of Chapter 5 have vanished.

The player presses **Scent Focus**. Instead of the dull breath of the human perspective, the sensory palette returns in crisp, pristine fidelity:

- Wet eucalyptus bark drifting down from the bluff (cool silver).

- Rain-washed granite and limestone mortar (pale blue).

- Fresh warm yeast and baked dough wafting west from Little Tokyo bakeries (pale amber).

- And resting on the stone slab two feet ahead: the brilliant, warm-gold aroma of **dry saltine crackers**.

The player steps forward. The Chapter 5 exhaustion limp is present, but as the rat consumes the crackers, stamina refills completely and the movement rig smooths out to full agility.

*Branch Mechanics:*

- If Cinder survived, the juvenile darts out from the drainage shadow, nudges your shoulder with his nose, and rapidly consumes the second cracker, his ears perking up in the morning air.

- If ERelicState == HeldAtBridge, Pops' brass wedding band lies safely on the dry stone. The prompt **[Pick Up Relic]** appears. Clamping down on the red lace applies the familiar carry weight: sprinting is disabled, camera framing lowers slightly, and the physical bond is re-established.

The player begins the journey west toward Broadway.

The gameplay here is deliberately meditative. There are no enemy patrols, no bait traps, no owls, and no rising water. The player navigates through the waking Arts District:

- Hopping through clean puddles that mirror the pale morning clouds.

- Trotting along the raised yellow sandstone curb edges.

- Darting under the warm, idling chassis of early delivery vans parked along 3rd Street.

- Dodging the brisk, steady footsteps of morning commuters carrying briefcases and umbrellas, who stride past completely oblivious to the small lives moving along the mortar seams.

### The Ripple: 3rd & Los Angeles Street

At the corner of 3rd and Los Angeles, near the courtyard of the neighborhood mission, three figures sit on the dry concrete steps around an early coffee cart.

The camera can pause safely behind the cast-iron base of an electrical utility box.

Seated on the steps is **Mariah**. Her olive utility coat is buttoned up against the morning chill. Resting over the collar of her sweater, catching the low angle of the sunrise, is the tarnished **silver Saint Jude pendant**—left for her in Chapter 3. Resting on her knee is a brand-new, clean spiral notebook and an uncapped pen.

Three feet away on the low curb sits **Carlos**, the man from Chapter 1 whose makeshift shelter under the hatchback tarp was saved from the electrical fire. Beside his worn work boots, curled up on a dry piece of cardboard, is his **small scruffy dog**, breathing slowly and resting its chin on Carlos's boot.

Carlos blows the steam off his paper cup:CARLOS
"...swear to God, thought the damn heater shorted out on its own, scared the hell outta me. Woke up, thing was completely unplugged on the ground. Like somebody yanked it clean out of the socket."

Mariah sips her coffee, smiling faintly into the steam:MARIAH"City's full of strange angels, Carlos."

Carlos laughs—a quiet, gravelly morning laugh—and scratches behind his dog's ear:CARLOS
"Yeah. Small ones, maybe."

Mariah looks down toward the curb line. Her gaze moves across the sidewalk cracks and locks directly onto the small scarred head poking out from the base of the utility box.

She does not flinch or shout. Her fingers come up slowly to touch the Saint Jude medal at her neck. She offers a single, barely perceptible nod toward the curb—a silent acknowledgement across species lines—and then turns back to Carlos.

The player slips past the corner and heads onto the final stretch of Broadway.

## Scene 6.4 — THE OVERHANG (THE FINAL CHOICE & ENDINGS)

**EXT. SHUTTERED 1930S BROADWAY THEATER OVERHANG — 6:45 AM**

The player arrives at the facade of the shuttered 1930s movie palace—the exact location of Prologue Scene 0.2.

The rain has stopped completely. The cracked amber sodium fixture over the entrance is cold and unlit; in its place, the bright, unfiltered 7:00 AM sun cuts diagonally across the sidewalk, warming the wet terrazzo tiles beneath the marquee overhang.

The tiles are bare. The cardboard pallet, the folded wool blanket, and the canvas duffel bag that belonged to Pops are completely gone—cleared by the city sanitation sweep during the storm.

The player pulses **Scent Focus** over the corner where the pallet once lay.

There is no scent. The cedar oil and rolling tobacco have been scrubbed away by forty thousand gallons of stormwater. The physical presence of Pops has been erased from the concrete face of Los Angeles.

The only physical connection to his life that remains exists right here—either clamped between your jaws, or held entirely in your memory.

## Branching Ending Matrix

| Campaign State | Playable Final Beat on the Broadway Terrazzo | Immediate Mechanical Shift | Thematic Resonance |
|---|---|---|---|
| **Ending A1: Lay It Down**HeldAtBridge + Player chooses to Release Jaw | Walk onto the clean sunlit tile where Pops used to tap two fingers. Hold **[Release Jaw]** for 3 full seconds. The rat sets the brass wedding band and red shoelace gently into the dry recessed brass threshold beneath the shuttered theater door. Step back one pace, linger, then turn away. | Carry penalty vanishes forever. Movement becomes light, fast, effortless as you trot down Broadway into the sun (with Cinder beside you if alive). | **Acceptance & Release:** Honoring the dead without letting grief trap the living. |
| **Ending A2: Carry the Weight**HeldAtBridge + Player keeps jaw clamped and walks back into the curb grate | Pause on the empty terrazzo tile holding the ring tight in your teeth. Turn away without dropping it, descending calmly back beneath the rusted iron bars of the Broadway storm grate carrying the brass glint into the shadow. | Full Carry-Weight camera remains tight and heavy all the way down into the grate. Sprint remains permanently disabled. | **Devotion & Witness:** *"You are the last thing that remembers him."* Keeping the burden because no one else will. |
| **Ending B: The Living First**DroppedToSaveCinder in Ch. 5 + bCinderAliveAtBridge == true | Arrive empty-jawed alongside Cinder on the bright terrazzo tile. Sniff the bare stone once; Cinder presses his warm shoulder against your scarred flank and trots playfully toward a sunlit alley steam vent. You follow him into the morning. | Light, swift movement; Cinder mirrors your stride into the rising heat shimmer of Broadway. | **Renewal:** Choosing living connection over holding onto a ghost. |
| **Ending C: What Stays in the Dark**LeftWithEli in Ch. 3 OR LostInSealedWarren in Ch. 4 | Stand alone (or beside Cinder) on the rain-scrubbed tile. Pulsing Scent Focus triggers a single, fleeting two-second memory shimmer of warm cedar-amber over the empty concrete before dissolving in the morning breeze. Slip calmly between the iron curb bars toward the lower streets. | Quiet, unhurried exit; environmental sound rises naturally over the empty tile. | **Quiet Endurance:** The city takes almost everything—yet what you left behind mattered in the dark. |

## The Final Shot

Once the final action is taken—whether stepping past the theater door, trotting into the alley, or slipping beneath the storm grate—the camera smoothly detaches from the player pawn.

The lens fixes itself firmly **four inches off the sunlit Broadway terrazzo**.

In the background, a Metro 720 bus roars past the curb, its air brakes releasing with a sharp pneumatic hiss and sending a wave of warm urban air sweeping across the sidewalk tiles.

Pairs of feet begin to enter and cross the frame:

- Scuffed leather dress shoes hurrying toward the financial district.

- Heavy construction boots stepping off the bus curb.

- Worn canvas sneakers dragging lightly on the concrete.

They cross back and forth in continuous, rhythmic motion. Not a single person looks down at the curb.

There is no dramatic musical swell. The audio landscape settles into the authentic, living drone of Downtown Los Angeles at 7:00 AM: traffic signals chiming, distance sirens, rubber tires on drying asphalt, and the low hum of city life resuming its pace.

The camera holds steady on the morning sunlight glistening on the wet terrazzo.

Fade cleanly to black.

**ROLL CREDITS.**

# 4. Unreal Engine 5.9 Implementation Notes

## Runtime Pawn Possession & Sensory Strip

[ARatPawn] ---> PlayerController->Unpossess() ---> PlayerController->Possess(AHectorHumanPawn)



- **Transition Trigger:** Fired at the transition boundary between Chapter 5.5 (fade to black) and Scene 6.1.

- **Controller Handshake:**

- Deactivate UBiologicalSensoryComponent on the player controller.

- Disable the global PostProcessVolume_ScentVision and set its blend weight to 0.0f.

- Disable the custom ThermalOverlay render pass.

- Clear all active Niagara spline particle instances (NS_ScentRibbon_Amber, NS_ScentRibbon_Violet).

- Swap active camera arm from 10 cm target boom to 175 cm first/third-person rig on AHectorHumanPawn.

- Swap input mapping context from IMC_RatCore to IMC_HumanUtility (remapping gamepad face buttons from gnaw/sniff to flashlight toggle, clipboard interact, and catch-pole carry).

- Load human audio sound bank: dampens high-frequency resonance, raises dialogue clarity, and adds Footstep_Boots_KeyRing notifying cues on movement inputs.

## Ending State Evaluator Subsystem

The campaign resolution is evaluated deterministically via UBelowBroadwayCampaignSubsystem, inherited from UGameInstanceSubsystem:

UENUM(BlueprintType)

enum class ERelicState : uint8

{

HeldAtBridge UMETA(DisplayName = "Held At Bridge"),

DroppedToSaveCinder UMETA(DisplayName = "Dropped In Siphon To Save Cinder"),

LostInSealedWarren UMETA(DisplayName = "Lost In Sealed Warren Ch4"),

LeftWithEli UMETA(DisplayName = "Left With Eli Ch3")

};

UCLASS()

class BELOWBROADWAY_API UBelowBroadwayCampaignSubsystem : public UGameInstanceSubsystem

{

GENERATED_BODY()

public:

UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Campaign State")

ERelicState RelicState = ERelicState::HeldAtBridge;

UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Campaign State")

bool bCinderAlive = true;

UFUNCTION(BlueprintCallable, Category = "Campaign State")

EEndingBranch ResolveFinaleEnding(bool bPlayerReleasedRelicOnTerrazzo)

{

if (RelicState == ERelicState::HeldAtBridge)

{

return bPlayerReleasedRelicOnTerrazzo ? EEndingBranch::EndingA1_LayItDown : EEndingBranch::EndingA2_CarryTheWeight;

}

else if (RelicState == ERelicState::DroppedToSaveCinder && bCinderAlive)

{

return EEndingBranch::EndingB_TheLivingFirst;

}

else

{

return EEndingBranch::EndingC_WhatStaysInTheDark;

}

}

};

## Scene 6.4 Memory Shimmer (Ending C Implementation)

- **Asset Reference:** NS_PopsMemoryShimmer (lightweight GPU sprite ribbon with sub-surface warm-amber scattering).

- **Execution Logic:**

- When RelicState != ERelicState::HeldAtBridge, an invisible target actor BP_PopsDuffelAnchor at Transform(X=1420.0, Y=-840.0, Z=12.0) activates a single-use proximity trigger.

- Upon the first player execution of Input_ScentFocus, spawn NS_PopsMemoryShimmer at the anchor location.

- Expose user parameter DissolveRate set to 0.4f (lifespan precisely 2.5 seconds).

- Play one-shot audio cue SFX_Memory_DistantChime at -18 dB (muffled brass harmonica transient), fading out synchronously with the particle alpha.

- Mark anchor deactivated to prevent re-triggering during the scene.

## Master Production Roadmap (Target: 16 GB VRAM Linux Environment)

- **Milestone 1 (Core Controller & Micro-Scale Feel):**

- Finalize the 1 UU = 1 cm kinematic movement rig for ARatPawn (procedural spine flexion on uneven surfaces, 4-point raycast whisker collision for dynamic camera clearances).

- Tune macro depth-of-field lens curves (dynamic focal plane tracking 15–40 cm ahead of pawn snout; aperture f/1.4 equivalent).

- Construct greybox test alley with variable-gap masonry to balance the State.CarryingRelic jaw PhysicsConstraint (linear and angular limits preventing geometry clipping).

- **Milestone 2 (Zero-HUD Sensory Suite):**

- Author the four Niagara spline-based scent channels (NS_Scent_Amber for human warmth/cedar, NS_Scent_Violet for paraffin rodenticide/chemical hazards, NS_Scent_Rust for dry iron/blood, NS_Scent_PaleBlue for clean water/fresh air).

- Write the Whisker-Contour post-process shader using SceneDepth and WorldNormal edge detection to highlight tight squeeze volumes in complete darkness without artificial point lights.

- Calibrate DualSense / PC haptics: bind low-frequency rumble motor to pavement vibrations (trucks, heavy footsteps) and high-frequency actuators to claw traction on wet metal vs. dry wood.

- **Milestone 3 (Playable Vertical Slice — Prologue + Chapter 1):**

- Complete *01 — The Cage & The Apron* end-to-end (~35–45 minutes runtime).

- Package as a self-contained, high-polish executable targeted for festival juries, grant committees (Epic MegaGrants), and publisher pitching.

- Profile draw calls, Nanite streaming budgets, and Lumen software ray-tracing pools to guarantee locked 60 FPS on mid-tier hardware before greenlighting the remaining chapter pipeline.
