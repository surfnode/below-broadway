# Below Broadway — Visuals, Rendering & MetaSounds Audio Bible

**Document:** 08 — Visual Direction, UE5.9 Rendering & Binaural Audio Specification
**Engine Target:** Unreal Engine 5.9 (Linux Native / Vulkan RHI)
Hardware Target: 16 GB VRAM Consumer GPU (60 FPS @ 1440p TSR/DLSS) + Xbox Wireless Controller (4-Motor Haptics)
Core Philosophy: Photorealism at four inches isn't achieved by brute-force polygon counts—it is achieved through **macro lens physics, wet/dry surface contrast, relentless lighting discipline, and suffocatingly physical binaural audio wired straight into the player's hands.**

# 1. Visual Direction & Macro Cinematography Bible

## The Four-Inch Visual Grammar

At human height, an alley looks dirty. At four inches (8.5–10.5 cm), a cracked piece of asphalt is a mountain range, a cigarette butt is a fallen log, a curb puddle is a black mirror, and a reversing van tire is a roaring monolith. Every lighting, shader, and camera decision must reinforce this scale shift.

## Chapter-by-Chapter Color Script & Lighting Mood

| Chapter | Dominant Palette & Light Sources | Contrast / Atmosphere Rule | Key Macro Visual Signature |
|---|---|---|---|
| **Prologue: The Cage** | Harsh 60Hz sickly fluorescent green-white -> Warm 2200K sodium orange -> Cold 5600K pre-dawn blue + red/blue EMT strobes | Tight claustrophobic framing; warm tungsten glow equals safety (Pops), cold blue equals loss | Scratched translucent plastic walls, glowing dust motes in streetlamp mist, glinting brass wedding band & frayed red shoelace on wet terrazzo. |
| **Ch. 1: The Apron** | Dirty amber freeway sodium lamps, harsh security flood whites, dead matte asphalt shadows, glowing orange heater coils | Extreme pools of blinding light separated by ink-black undercarriage shadows | Dust jumping off concrete during van reversals, specular wet oil slicks, blinding white reverse lights sweeping low beneath bumpers, violent blue electrical arc. |
| **Ch. 2: Spring & 3rd** | Deep brick alley indigo vs. blinding 5000K fluorescent stainless-steel kitchen inferno | Stark visual shock stepping past the blue milk crate from shadowed brick into sterile glare | Glossy amber grease trails coating red quarry tile, billowing dish-pit steam, spinning silver blade reflection inches from lens. |
| **Ch. 3: The Drain** | Locked near-black subterranean charcoal, tiny specular pins on black water, single warm 2700K camping lantern, pale gray dawn shaft in siphon | True darkness (Auto-Exposure locked); visibility earned strictly through Whisker-Contour pulses and wet concrete glints | Floating plastic bottle ripples, pale chalky fur catching dim skylight, clean silver Saint Jude engraving emerging from dark silt. |
| **Ch. 4: The Clearing** | Overexposed, bleached 6500K Los Angeles midday glare, neon-yellow sanitation vests, choking acid-violet pesticide fog, ash-gray blast dust | Zero cozy shadows—sunlight itself feels hostile and blinding | Soapy bleach foam washing a smudged pencil sketch past a hot rubber truck tire, heat-shimmer horizon, towering purple-black Pacific storm wall swallowing noon light. |
| **Ch. 5: The Rain** | Ink-black 4 PM storm sky, cold slate-blue deluge, blinding 0.4s white-blue lightning flashes, illuminated white 6th St. Viaduct arches | Visual chaos—rain beads physically on the camera lens until shaken off | Iridescent wet olive-gold diamond python scales revealed for 0.4 seconds in lightning, churning chocolate-brown debris rafts, water droplets hanging off rebar. |
| **Ch. 6: What's Left** | Cold white LED Maglite beam + muted documentary 35mm LUT (Human POV) -> Pristine, rain-scrubbed pink-and-gold LA sunrise (Rat POV) | Sensory contrast: dull, flat, unremarkable shadows at 5'10" exploding back into razor-sharp luminous micro-detail at four inches | Wet terrazzo gleaming in clean 7 AM sun, commuters' shoes striding blindly across frame as warm morning light warms bare stone. |

## Optical & Camera Realism Settings (UCineCameraComponent)

- **Sensor & Focal Length:** Super 35mm filmback (24.89 x 18.66 mm), 38mm prime baseline (tightens subtly to 45mm when clamping the Relic in jaw to visually sell claustrophobic burden).

- **Aperture & Macro Depth of Field:** Baseline f/1.8 keeping the rat's ears, whiskers, and immediate 15–120 cm path razor sharp while towering humans above waist height soften into looming, threatening bokeh silhouettes. Under high PanicLevel, aperture opens briefly to f/1.4 with controlled Perlin focus-hunting (0.2–0.3s rack jitter) when sudden threats slam down.

- **Strict Film Discipline:** Disable heavy chromatic aberration, cartoonish lens flares, and vaseline bloom. Use subtle, physically accurate anamorphic/wet-surface micro-glints on standing water, brass metal, and wet eyes, plus fine 0.08 film grain in dark alleys to prevent 8-bit banding.

# 2. Unreal Engine 5.9 Rendering Pipeline (16 GB VRAM Linux Target)

Leverage the latest Unreal Engine 5.8/5.9 rendering stack (see Unreal Engine 5.9 Preview and Unreal Engine 5.8 Release Notes) while enforcing tight GPU frame-time guardrails on Linux Vulkan:

| UE5.9 Feature | How Below Broadway Uses It | 16 GB VRAM Guardrail |
|---|---|---|
| **Lumen World Cache (UE5.9)** | Replaces manual Mesh Card prep with a live runtime lighting cache—delivering far richer indirect bounce, cleaner puddle reflections, and faster lighting adaptation when squeezing abruptly from dark undercarriages into bright alley light. | Keep Software Ray Tracing active (Hardware RT optional toggle); cap r.Lumen.Reflections.DownsampleFactor 2. |
| **MegaLights (UE5.8+)** | Powers dense Downtown LA lighting simultaneously—flickering neon signs, sodium streetlights, sweeping LAPD cruiser strobes, kitchen rect-lights, and car headlights cutting through alley steam and volumetric fog. | Enable MegaLights selectively on exterior street/kitchen blocks; keep shadow-casting radius tight on distant background streetlights. |
| **AVBOIT Transparency (UE5.9)** | Adaptive Voxel-Based Order Independent Transparency eliminates ugly sorting pops when overlapping Niagara scent ribbons, bleach spray clouds, natural gas ground plumes, wet tarps, and heavy rain sheets intersect in front of the macro lens. | Limit max voxel layer depth to 4–6 layers in performance profile; disable on distant non-hero smoke. |
| **Substrate Material Framework** | Physically stacks layered coatings: glossy hot fryer grease pooled over porous red quarry tile, wet rainwater film darkening cracked concrete, damp mud clumping over dry rat fur, and oil rainbows floating on parking apron puddles. | Author one shared M_Substrate_UrbanWetMaster parent material with static switch parameters to keep shader permutations lean. |
| **Ambient Lighting Volumes (UE5.9)** | Locally sculpts realistic darkness beneath parked sedans, inside mattress box-springs, and inside Ch. 3's storm culverts without breaking exterior skylight bounce or washing out silhouettes. | Lock Auto Exposure (Min EV100 = Max EV100 = -2.0) inside Ch. 3 subterranean volumes for true pitch-black realism. |
| **Nanite + Virtual Texturing (RVT)** | Allows ultra-dense close-up concrete cracks, pebbles, moss, and brick mortar to hold up at 4 cm camera distance without flat normal-map seams. | Cap texture streaming pool (r.Streaming.PoolSize 6144), enforce 20.48 px/cm texel density strictly on floor/curb surfaces within 0–60 cm height (5.12 px/cm above human knee height where the camera rarely looks closely). |

# 3. Hero Character, Fur/Groom & Fab Environment Asset Pipeline

## Hero Rat Visual Realism (Zero "Cartoon Cute")

A real Downtown LA brown Norway rat (*Rattus norvegicus*) is gritty, wiry, damp-bellied, and built for survival—never glossy CGI Pixar fur:

- **Groom Hair Architecture:**

- **LOD0 (< 120 cm):** True Groom Hair Strands (~35,000–45,000 strands budgeted cleanly under 1.8 ms/frame on 16 GB VRAM) with dual-lobe specular scatter, subtle oiliness along the spine, coarse guard hairs, and prominent translucent vibrissae (whiskers) that catch streetlights at macro angles.

- **LOD1 (> 120 cm):** Seamlessly swaps to baked multi-layer alpha fur cards so Colony rats, Notch-Ear, and Cinder cost minimal GPU time.

- **Dynamic Coat State Shader (FurWetness** **/** **FurGrease** **/** **FurDust):** Drive three real-time scalar parameters on the hero rat material:

- FurWetness (0->1): Clumps groom guides tighter, darkens base albedo by 40%, lowers roughness to 0.18 (soaked rain look in Ch. 5).

- FurGrease (0->1): Adds matted, slick dark streaks along lower paws and belly after Ch. 2 fryer runoff.

- FurDust (0->1): Coats whiskers and shoulders in pale plaster dust during Ch. 3 Metro tremors and Ch. 4 warren collapse.

- Clicking L3 (Fur Shake) fires a burst of Niagara micro-droplets/dust particles and smoothly resets wet/dust scalars.

- **Tactile Anatomy Details:** Faint translucent pink-gray subsurface scattering (SSS) inside the ears (highlighting the scarred left ear notch when backlit by sodium lamps), scaly segmented tail with subtle dirt grime in the rings, and sharp pale-orange incisors clearly visible during macro gnaw animations.

## The Relic & Props (Macro Focal Points)

- **Pops' Wedding Band & Red Shoelace:** High-poly Nanite hero prop with micro-scratched brushed brass Substrate shader (Roughness = 0.28–0.45) and fuzzy alpha-strand woven red cotton fibers that visibly darken when wet and sway dynamically via a PhysicsConstraint attached to Jaw_Socket.

- **Fab / Quixel Megascans Linux Workflow:** Pull base Downtown LA architectural materials (cracked asphalt, weathered 1930s red brick, oil-stained concrete curbs, rusted corrugated metal, storm-drain grates, cardboard boxes, tarps) via the official Linux Fab/Bridge plugin (Unreal Engine Linux Downloads) or directly inside Unreal Engine 5.9's Unreal MCP Fab toolset to automate library browsing and project import, then dress every ground-level 0–40 cm seam with bespoke macro debris (bottle caps, gum spots, gravel grit, rusted nails, weed tufts, soggy paper scraps).

# 4. Zero-HUD Sensory Visual Recipes (Biological, Not Sci-Fi)

Scent Vision, Thermal Vision, and Whisker-Contour must NEVER look like glowing neon video-game "Detective Vision." They must look like organic perceptual shifts—air currents, refraction, dust, and muted color memory.

| Sensory Visual | Palette & Emissive Spec | Niagara / Shader Behavior | Biological Restraint Rule |
|---|---|---|---|
| **Amber (Food / Pops / Relic)** | Desaturated warm ochre-gold (#D99B43), soft emissive 1.2–1.8 | Thin, curling smoke-like GPU ribbons drifting slowly upward from ground level along UScentSplineComponent paths; subtle warm bloom on dropped Relic beacon | Never draw solid arrows or UI icons—force the player to read curl direction and ribbon density to tell if a scent is fresh or fading. |
| **Violet (Poison / Bleach / Pesticide)** | Sickly chemical plum-violet (#7A3B8C) edged in bruised olive-gray | Heavy, low-clinging ground mist hugging concrete within 0–15 cm height; slow turbulent boil around black plastic bait domes | Looks subtly oily and suffocating; stepping inside adds momentary peripheral vignette haze. |
| **Rust (Predator / Colony Line)** | Sharp dried-iron crimson (#A63A2B) with thin crisp white static wisps | Jagged, erratic fast-moving filaments pulsing near cat perches, hawk ledges, or Notch-Ear's mattress boundary | Fades completely once you earn White-Muzzle's Colony scent in Ch. 2. |
| **Pale Blue-Gray (CO / Natural Gas)** | Cold asphyxiating slate-blue (#7D96A8) with faint mercaptan yellow-green core in Ch. 4 | Dense, pooling translucent blanket creeping low along pavement and pouring into cellar vents; subtly refracts background geometry | Visually thickens in real time during Ch. 1's tarp climax and Ch. 4's courtyard countdown. |
| **Whisker-Contour Sonar (Ch. 3 Dark)** | Cool tactile chalk-silver (#B8C2CC) edge trace | Deep LT pull fires a 180 cm radial SceneDepth + WorldNormal Sobel wave over 1.2s, briefly tracing nearby curbs, cans, and rebar before fading back to pitch black | Never lights distant rooms; strictly reveals touch-range geometry like whiskers feeling air currents. |
| **Night Thermal Shimmer** | Subtle heat-haze distortion + muted dull ember glow (#C95D2E) | Highlights idling car engines, warm Metro steam pipes, south-facing sun-baked concrete, and living sleepers—while leaving Ch. 5's cold-blooded Python terrifyingly blank | Blends gently into shadows rather than turning the screen into a military FLIR camera. |

# 5. Four-Inch Binaural Audio & MetaSounds Architecture

In a non-verbal, zero-HUD game, audio is the primary storytelling, stealth, and survival engine. Built natively in Unreal Engine 5.9 MetaSounds, Audio Modulation, and Binaural HRTF Spatialization (Linux-native compatible, zero proprietary Windows-only middleware lock-in).

## Spatialization & Acoustic Realism Pipeline

- **Binaural HRTF (Headphone-First Mix + Speaker Fold-Down):** Render all mono gameplay emitters (predator claws, dripping AC pipes, Python belly-scales, distant footsteps) through full 3D HRTF binaural spatialization so players wearing headphones can pinpoint an alley cat above them on a shopping cart or the Python gliding across the left culvert wall purely by ear.

- **Acoustic Ray-Traced Occlusion & Early Reflections:** Enable per-source occlusion traces paired with convolution reverb zones matching LA's concrete acoustics:

- *Under-Car / Mattress Pocket:* Tight, dry, muffled low-mid chamber (RT60 = 0.18s), amplifying your own breathing and paw scrapes.

- *Downtown Brick Alley:* Crisp slapback concrete flutter (RT60 = 0.85s) carrying distant sirens and kitchen fans.

- *Storm Drain Culvert (Ch. 3):* Wet, hollow cylindrical pipe resonance (RT60 = 1.9s) where a single water splash rings terrifyingly loud.

- *Commercial Kitchen (Ch. 2):* Hard tile & stainless-steel chaotic reflections (RT60 = 0.65s) saturating 2–6 kHz hiss and clatter.

- **Height-Filtered Human Voices (The Signature Acoustic Trick):**

- During all Rat POV gameplay, route every human dialogue stem through a dedicated Submix_HumanGiants: real-time Low-Pass Filter (1250 Hz cutoff), gentle +3.5 dB chest-resonance boost at 110 Hz, and distance-weighted concrete slapback. Humans sound massive, muffled, slightly alien, and towering overhead.

- The instant PlayerController->Possess(AHectorHumanPawn) fires in Chapter 6 Scene 6.1, bypass Submix_HumanGiants completely. Suddenly the truck radio, dispatch voice, and Hector's own breath snap into stark, dry, razor-clear human fidelity—making the POV shift hit viscerally in the first second.

## Dynamic Audio Mix States (Audio Modulation Submixes)

| Mix State | Trigger Condition | Frequency & Ducking Behavior | Emotional Purpose |
|---|---|---|---|
| **State_QuietStalk** | Default stealth / slow LS tilt | Boosts micro-foley (+4 dB on paws, whiskers, drips, distant 101 bed); ultra-wide dynamic range | Pulls the player deep into four-inch hyper-awareness. |
| **State_ScentFocus** | Holding Xbox LT | Soft rhythmic rat sniff/inhale loop; smoothly ducks exterior traffic by -6 dB while elevating diegetic scent-hum textures (subtle warm air chime for Amber, faint chemical buzz for Violet, low hiss for Gas) | Makes smelling feel hypnotic and concentrated—while leaving you slightly vulnerable if you linger too long. |
| **State_PanicHunt** | Predator proximity / reversing tires / falling knife | Injects biological sub-bass double-beat heartbeat (65 -> 165 BPM), tightens high-shelf clarity, slightly narrows stereo field around the threat | Replaces a visual alert bar with genuine adrenaline. |
| **State_TinnitusBlast** | Ch. 4 SRO gas ignition blast | Instant -24 dB duck on all world stems for 3 seconds, replaced by a piercing 4.8 kHz ringing sine + muffled sub-bass throb gradually restoring over 10 seconds | Sells four-inch shock trauma without melodramatic music. |
| **State_StormWashout** | Ch. 5 LA River downpour | Dense multi-band rain sheet fills 1–8 kHz, masking small footsteps while forcing players to listen underneath the roar for low-end thunder, debris crunches, and water-surface splashes | Mirrors Scent Washout acoustically so every sense is under siege. |

# 6. Procedural MetaSounds & Foley Design (Synced to Xbox 4-Motor Haptics)

Rather than repetitive static .wav loops, build procedural MetaSound Sources driven directly by pawn physics parameters—and tap each MetaSound's real-time Envelope Follower straight into Unreal's Xbox Force Feedback channels so sound and touch are locked to the exact same millisecond.

## Key Procedural MetaSound Systems

- **MS_RatPawFoley (Surface-Reactive Micro-Steps):**

- *Inputs:* SurfaceType (from UPhysicalMaterial), SpeedCmPerSec, WetnessFloat, bCarryingRelic.

- *Design:* Blends three micro-layers per paw plant: (a) tiny dry keratin claw tick (3–7 kHz, randomized pitch +/- 12%), (b) soft fleshy pad weight thud (180–400 Hz, boosted +2.5 dB when carrying Relic), and (c) surface layer (wet splash transient on PM_ShallowWater, sticky slick squeak on PM_HotGrease, tiny metallic coil *ping* on PM_BoxSpringCoil).

- *Xbox Sync:* Subtle 0.04–0.12 crisp Right Small Motor tick on metal/gravel sprints; zero muddiness on quiet concrete.

- **MS_JawGnawEngine (Tactile Chewing Synthesis):**

- *Inputs:* MaterialStage (PlasticBin, ElectricalTape, RubberCord, NylonZipTie, ButcherTwine), RT_TriggerDepth (0->1), bSparkSurgeActive.

- *Design:* Triggers rhythmic incisor-scrape + tear transients synced to each full RT squeeze. On Ch. 1's orange extension cord, adds a menacing 60Hz + 180Hz overloaded electrical hum that ramps sharply into crackling high-voltage arcs right before lethal surge windows—culminating in a massive low-end short-circuit *SNAP-BOOM* when severed.

- *Xbox Sync:* Envelope follower drives crisp RT Impulse Trigger kick (0.55–0.80) on every bite + 1.00 violent dual-motor shock jolt if bitten during a spark surge.

- **MS_LA_4AM_WorldBed (4-Stem Occluded Cityscape):**

- Four continuous stems mixed dynamically by upward sky-visibility raycasts and tunnel depth:

- *Stem 1 (101/5 Freeway):* Continuous filtered pink-noise traffic river (80–450 Hz) that swells gently when exiting tunnels.

- *Stem 2 (LAPD Helicopter):* Slow 3D orbital spline emitter panning overhead every 3–5 minutes—rotors chopping faintly off brick alleys.

- *Stem 3 (Urban Electricity):* Localized 60Hz sodium lamp hums, buzzing neon transformers, and intermittent AC compressor kicks.

- *Stem 4 (Micro-Street Life):* Distant barking dogs, muffled car bass fading two blocks away, clicking hot-water pipes, dry palm fronds scraping in Santa Ana breezes.

- **MS_ThreatSignatures (Unmistakable Enemy Acoustics):**

- **The Exterminator (Hector):** Three-layer synced footstep MetaSound—heavy rubber boot heel impact (60–110 Hz, drives Xbox Left Large Motor) + wet grit crunch (2–5 kHz, drives Right Small Motor) + signature brass key ring metallic *clink-clink-clink* (4–9 kHz spatialized above head). Players recognize him through solid brick before ever seeing his silhouette.

- **The 14-Foot Python (Ch. 5):** Zero vocal hisses (cliché). Pure biological dread: continuous granular dry-wet scale friction (*shhhhh-rasp* mapped to spline velocity), heavy soft muscular *slump* when dropping off a pipe, and subtle oily water displacement ripples.

- **Metro B/D Line Tremor (Ch. 3):** 90-second procedural loop building from 28 Hz sub-bass floor hum -> rattling ceiling grit -> full 40–250 Hz tunnel roar masking Pale Pack hearing for 12 seconds -> slow decay. Drives rising Left Large Motor (0.20 -> 1.00) + Right Small Motor dust patter (0.35) so the player feels the stealth window open in their palms.

- **Minimalist Score Philosophy (No Melodrama):**

- 90% of the game has zero music—allowing LA's 4 AM soundscape, breath, rain, and concrete acoustics to carry total dramatic weight (inspired by *The Last of Us Part II*'s starkest stealth stretches).

- Reserve ultra-sparse, organic solo acoustic instrumentation (a single bowed cello harmonic, muted nylon-string guitar pluck, or low warm tape drone) strictly for 4–5 earned emotional anchors across the entire campaign: Pops' death (Prologue), finding Eli's Saint Jude pendant (Ch. 3), losing the Brick Warren (Ch. 4), and stepping onto the rain-scrubbed Broadway terrazzo (Ch. 6).

# 7. Vertical Slice (Prologue + Ch. 1) Visual & Audio Production Checklist

Everything needed to assemble a finished, festival/grant-grade Prologue + Chapter 1 (*The Cage & The Apron*) vertical slice in Unreal Engine 5.9:

## Priority Visual & Animation Assets

| Category | Specific Vertical-Slice Assets | Source / Pipeline | Priority |
|---|---|---|---|
| **Hero Rat & Rig** | Adult Norway rat mesh, LOD0 Groom fur + LOD1 fur cards, Control Rig w/ 4-point spine IK & jaw socket | Custom sculpt/groom (Blender -> UE5.9 Alembic Groom) | **P0 (Sprint 1)** |
| **Core Rat Animations** | Stalk, trot, panic sprint, Relic-carry blendspace, crouch/squeeze, hop/mantle, gnaw cycle, drink lap, L3 wet-shake, rear-up sniff | Keyframed + procedural IK additive layers | **P0 (Sprint 1)** |
| **Hero Props** | Pops' brass ring w/ red shoelace, feeder bin + wire lid, cracked bottle cap, black bait dome, jerry-rigged orange heater + frayed orange cord | Custom low/mid-poly + Substrate materials | **P0 (Sprint 1)** |
| **Human & Predator Cast (Knee-Down)** | Pops (forearm/duffel), EMT boots, Exterminator (Dickies cuffs, boots, brass keys, spray wand), Carlos & dog (silhouette inside car), Notch-Ear (variant rat), feral alley cat | Fab/MetaHuman body kitbash (strictly lower-body detail needed) + cat skeletal asset | **P1 (Sprint 2)** |
| **LA Environment Kits** | Broadway 1930s terrazzo overhang, Santee Alley backroom tiles, 101 freeway concrete piers, torn mattresses/box springs, parked sedans/reversing box van, blue Chaos Cloth tarp | Fab / Quixel Megascans (UE5.9 Fab MCP / Linux plugin) + custom macro decals | **P1 (Sprint 2)** |
| **Sensory VFX (Niagara)** | 4-channel Scent Spline ribbons, concrete vibration dust bursts, violet pesticide spray cone, blue live-wire electrical arc, pale-blue CO fume drift | Custom UE5.9 Niagara GPU emitters + AVBOIT materials | **P1 (Sprint 2)** |

## Priority Audio & MetaSound Assets

| Audio System | Core Deliverables for Prologue & Ch. 1 | Haptic Sync Target |
|---|---|---|
| **Protagonist Foley** | MS_RatPawFoley (concrete, linoleum, asphalt, cardboard, coil springs), MS_JawGnawEngine (plastic, electrical tape, rubber cord, live spark), breathing/sniffing/heartbeat stems | Right Small Motor + RT Impulse Trigger |
| **World & Threats** | MS_LA_4AM_WorldBed (101 freeway, helicopter, 60Hz fluorescent/neon, pipe drips), Metro bus pass-by + wind blast, reversing diesel van + backup beeper, Exterminator boots + keys + sprayer hiss, alley cat growl/paws | Left Large Motor + LT/RT subtle micro-pulses |
| **Height-Filtered Voices** | 4 short, naturalistic overheard vocal recordings (Backroom stock worker, EMT crew, Exterminator walkie-talkie, Carlos coughing at the hatchback) routed through Submix_HumanGiants | Subtle sub-bass floor presence only |
| **Emotional Punctuation** | One 45-second sparse solo cello/tape motif for Scene 0.3 (*Cold Hands*) title reveal; zero music during active gameplay | None (pure quiet stillness) |

# 8. Immediate Next Step (Into Unreal Engine 5.9)

With the full 6-chapter script, UE5.9/Xbox controller technical spec, and Visuals/Audio Bible in place, the entire design foundation for *Below Broadway* is production-ready. Next logical step: **bootstrap the UE5.9 C++ project (BelowBroadway) on Linux**, verify Xbox 4-motor Force Feedback via xpadneo + SDL3, and build the 15-meter Four-Inch Greybox Gym running ARatPawn, URatMovementComponent, MS_RatPawFoley, and UVibrationEmitterComponent.
