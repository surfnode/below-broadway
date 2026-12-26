# Below Broadway — Visual Direction, Asset Pipeline & MetaSounds Audio Bible

**Document:** 08 — Visual Realism, Asset Production & Procedural Audio Specification
**Engine Target:** Unreal Engine 5.9 (Linux Native / Vulkan RHI — 16 GB VRAM Budget)
Tactile Target: Synchronized visual, binaural audio, and 4-motor Xbox Controller feedback
Aesthetic North Star: Grounded macro photojournalism meets *The Last of Us Part II* — damp concrete, sodium glare, tactile grime, zero cartoon exaggeration, zero HUD clutter.

# 1. Visual Direction & Four-Inch Cinematography Bible

At four inches off the pavement, ordinary Los Angeles geometry transforms into alien architecture. Every camera, lighting, and material decision must reinforce scale, vulnerability, and physical weight.

## Chapter-by-Chapter Lighting & Color Palette Bible

| Chapter | Dominant Light Sources | Color Temperature & Mood | Atmospheric & Lens Treatment |
|---|---|---|---|
| **Prologue: The Cage & Broadway** | Flickering 4500K fluorescent backroom tube -> Warm 2200K cracked sodium streetlamp -> Pre-dawn 7000K blue-gray & red/blue EMT strobes | Claustrophobic green-white -> Safe amber warmth -> Cold clinical grief | Tight macro shallow DOF (f/1.8), harsh plastic specular reflections, wet terrazzo puddle mirror reflections |
| **Ch. 1: The Apron** | Overhead 5000K metal-halide parking floods, sweeping car headlights, warm 1800K glowing orange heater coils, blinding white van reverse beams | Oil-slicked slate, harsh sodium-cyan contrast, suffocating pale blue-gray CO haze | Heavy backlit dust motes under the 101 piers; violent blue-white electrical arc flash at climax |
| **Ch. 2: Spring & 3rd** | Warm amber gastropub transom spill vs. dead shadow brick alley -> Blinding 5600K stainless-steel commercial kitchen fluorescents | Luxury warmth bleeding into oily charcoal; high-contrast hospital-white kitchen overload | Rising kitchen exhaust steam, glossy hot-grease specular puddles, sweeping white LAPD spotlight beam |
| **Ch. 3: The Drain** | Locked true darkness (EV100 = -2.0), single 2400K battery camping lantern (Dante), pale gray dawn shaft through glass-block vault | Pitch charcoal, wet silver water glints, ghostly lilac-silver olfactory trail | Radial 180 cm **Whisker-Contour** dust-edge pulse on LT pull; zero artificial fill lighting |
| **Ch. 4: The Clearing** | Flashing amber sanitation strobes -> Brutal overexposed 5800K Los Angeles noon sunlight -> Rolling purple-black Pacific storm front | Bleached concrete glare, scorching heat-shimmer desaturation, choking acid-violet bleach mist | High-contrast hard shadows (shadow = survival), subtle heat-fatigue vignette, dust/glass scatter post-blast |
| **Ch. 5: The Rain** | Ink-black 4 PM storm blackout, sweeping LAFD chopper searchlight, sudden 0.4s 9000K lightning flashes | Cold slate-blue deluge, churning chocolate-brown river foam, iridescent wet python scales | Dynamic lens rain-droplet refraction shader (cleared on L3 fur shake), total olfactory gray washout |
| **Ch. 6: What's Left** | Flat 35mm documentary night (Hector POV) -> Cold white LED flashlight beam -> Rain-scrubbed 3200K pink-gold Los Angeles dawn | Sterile, muted, blind human tones -> Vivid, crisp, ultra-clean morning clarity | Full post-process & scent strip during Hector POV; luminous morning mist and crisp sidewalk shadows at sunrise |

## UE5.9 Rendering Features for Four-Inch Realism (16 GB VRAM)

- **Order-Independent Transparency (AVBOIT in UE5.9):** Enable UE5.9's Adaptive Visibility Buffer Order-Independent Transparency to eliminate sorting artifacts where overlapping translucent layers collide—specifically rain sheets over wet car glass, layered Niagara scent ribbons, kitchen exhaust steam, and rising mercaptan gas clouds.

- **MegaLights + Lumen Software Ray Tracing:** Leverage UE5.9's improved **MegaLights** for dense multi-source urban blocks (sodium streetlamps, storefront neon, sweeping headlights, red/blue EMT strobes, kitchen rect-lights) paired with Lumen Software RT (r.Lumen.Reflections.DownsampleFactor 2) to hold locked 60 FPS on 16 GB VRAM without noisy light culling.

- **Macro Lens Imperfection Pass:** Author a subtle, non-gimmicky cine-camera post-process stack:

- 38mm baseline focal length, f/1.8 aperture dropping dynamically to f/1.4 with focal-distance Perlin jitter during panic (PanicLevel > 0.5).

- Micro chromatic aberration strictly at outer 15% frame corners (Intensity = 0.15), subtle filmic grain (0.08 in deep shadows to mirror gritty night photography), and dynamic LensWetness refraction drops in rain/bleach zones.

- **Virtual Texturing & Micro-Detail Normals:** At 8.5 cm camera height, standard 2K floor textures blur into mud. Use Runtime Virtual Texturing (RVT) paired with high-frequency **Detail Normal Maps** (tiled at 20–30 cm scale) on asphalt aggregate, chipped terrazzo brass seams, damp corrugated cardboard flutes, oxidized motor-oil rainbows, and wet lime-mortar efflorescence.

# 2. Hero Rat Groom, Animation & Creature Fidelity

If the rat looks like a stiff toy or a cartoon mascot, the entire illusion collapses. The protagonist must look oily, agile, vulnerable, and undeniably biological at close macro range.

## Hero Rat Visual & Groom Spec

- **Quad-Preserved Mesh Import (UE5.9** **Retain Polygons):** Import the hero Norway rat skeletal mesh with UE5.9's **Retain Polygons** enabled so quad topology stays intact across the spine, haunches, and jaw for clean skin deformation without pinching during tight 10 cm squeezes.

- **Tiered Fur Grooming Budget (< 1.8 ms/frame):**

- **LOD0 (0–120 cm** **from camera):** UE5 Groom Hair Strands driven by layered coarse guard hairs (dark grizzled brown-gray, faint pale flank patch, notched left ear) over dense undercoat. Drive two live material parameters on the Groom shader:

- WetnessClump (0.0 -> 1.0): Darkens albedo, drops roughness to 0.18, and clumps strand groups dynamically in rain/culvert water.

- GreaseSheen (0.0 -> 1.0): Adds slick, oily anisotropic highlight after stepping through Spring Street fryer runoff.

- **LOD1 (> 120 cm** **& Colony NPCs):** Swap seamlessly to baked anisotropic alpha fur cards so Colony gatherings (10–12 rats) and Pale Pack swarms stay lightweight on VRAM.

- **Tactile Anatomical Details:**

- **Translucent Backlit Ears:** Thin subsurface scattering (SubsurfaceProfile_RatEar) so sodium streetlights and Hector's LED flashlight glow faintly crimson through the thin notched ear cartilage.

- **Active Vibrissae (Whiskers):** Rigged to the 4-ray proximity feelers—whiskers visibly sweep forward when holding **LT (Scent Focus)** and flatten backward against the cheeks when squeezing under doors or confronting Notch-Ear.

- **Scabby/Ringed Tail Physics:** 12-bone dynamic AnimDynamics / Control Rig chain that counter-balances sharp turns, drags lightly on dry concrete (subtle audio rasp), and coils defensively when cornered.

## Essential Animation & Procedural Rig Matrix (Vertical Slice)

| Animation Layer | Key States & Transitions | Procedural / Tactile Integration |
|---|---|---|
| **Locomotion Blendspaces** | Slow paw-by-paw stalk (0–45 cm/s), natural bounding trot (45–135 cm/s), low desperate panic sprint (135–265 cm/s), exhausted limp (post-bleach/Ch. 5) | Dual blendspaces: **Free-Jaw** vs. **Relic-Loaded** (head held slightly higher and stiffer, shorter stride, heavier front-paw landings) |
| **Spine & Surface IK** | 4-point downward trace (shoulders, mid-back, pelvis, tail root) | Conforms smoothly over mattress coils, curved rubber tires, brick ledges, and copper kitchen gas pipes |
| **Jaw & Gnaw Suite** | Pick up Relic (Jaw_Socket PhysicsConstraint), gentle release (1s/3s hold), rhythmic chew cycles (plastic, rubber cord, nylon twine), jaw-clench recoil on live spark | Directly synchronized frame-by-frame to Xbox **RT** analog squeeze depth and high-frequency trigger rumble |
| **Sensory & Posture** | Rear-up sniff (**R3**), submissive head-drop crouch (**LB** for White-Muzzle diplomacy), wet fur shake (**L3**), violent startle flinch (knife drop / boot stomp) | Whisker twitch speed scales dynamically with **LT** Scent Focus depth and local PanicLevel |
| **Human "Giants" (Knee-Down Fidelity)** | Heavy boot stride, reversing van wheel/chassis rig, Exterminator crouch + spray-wand sweep, Pops' weathered hand/two-finger cardboard tap | Invest high-res scans and cloth physics strictly below 100 cm height (boots, trouser cuffs, laces, hands, duffel canvas) to maximize visual quality per polygon |

# 3. Modernized UE5.9 Asset Pipeline (Fab-First, Linux Native)

Build *Below Broadway*'s asset pipeline natively on **Fab** (via the Epic Games Launcher / Fab plugin) alongside UE5.9's Unreal MCP FabToolset and expanded Python Editor APIs to automate LOD generation, Virtual Texture flags, and Physical Material tagging directly inside the Linux editor.

## Vertical Slice Asset Production Manifest (Prologue + Chapter 1)

| Category | Specific Vertical Slice Assets | Sourcing / Authoring Method | Performance & Realism Note |
|---|---|---|---|
| **Hero Characters & Creatures** | Hero Norway Rat (scarred ear), Notch-Ear (larger Colony scout), Feral Matte-Black Alley Cat, Red-Tailed Hawk (distant silhouette/shadow caster) | Custom sculpted + rigged in Blender (quad FBX with UE5.9 Retain Polygons) + Groom export | Hero rat gets LOD0 Groom strands; Cat/Notch-Ear use crisp anisotropic fur cards |
| **Human Fragments** | Pops (forearm, wool cuff, scarred knuckles, canvas duffel), EMTs (black tactical boots, navy trouser cuffs, gloved hands), The Exterminator (Dickies cuffs, chemical-stained work boots, brass key ring, steel sprayer tank), Carlos & small sleeping dog (inside misty hatchback glass) | Fab / MetaHuman limbs & realistic footwear scans + custom cloth cuffs | Keep full upper-body meshes low-LOD/culled where unseen; allocate 4K Virtual Textures to footwear & hands |
| **Hero Narrative Props** | **Pops' Brass Wedding Band + Frayed Red Shoelace**, Scratched Polycarbonate Breeder Bin + Rusted Wire Lid, Black Plastic Rodent Bait Domes, **Frayed Bright-Orange Extension Cord** (3 chew damage states: Taped -> Stripped -> Severed/Arcing), Jerry-Rigged Glowing Space Heater, Cardboard Mat & Bottle Cap | Custom hero Blender assets with multi-stage mesh/material swaps | Relic uses PhysicsConstraint on red lace so it swings realistically from Jaw_Socket during sprints |
| **Environment Modular Kits** | Santee Alley Stockroom Kit (linoleum, steel cart, rusted door weather-strip), 1930s Broadway Terrazzo Overhang + Iron Curb Grate, 101 Freeway Concrete Piers & Sloped Culvert, Torn Mattress/Box-Spring Labyrinth Modules, Beat-Up Silver Hatchback + Blue Tarp, White Delivery Box Van (working reverse lights & rotating dual rear tires) | **Fab** Megascans urban concrete/asphalt/trash kits + custom cut-out hollow mattress interiors | Active Chaos Cloth **only** on Carlos' hatchback blue tarp; WPO vertex wind shader on all background tarps |
| **Niagara VFX Suite** | NS_ScentRibbon_Master (Amber, Violet, Rust, PaleBlue), NS_ConcreteDust_Vibration, NS_PesticideSpray_Mist, NS_ElectricalArc_BlueSpark, NS_COFume_LowDrift, NS_ACUnit_WaterDrip | Native UE5.9 GPU Niagara emitters with AVBOIT translucency | Spline-driven ribbons cap particle count tightly (< 1500 active sprites per zone) for locked 60 FPS |

# 4. MetaSounds Audio Bible & Four-Inch Soundscape

In *Below Broadway*, **audio is half the screen**. Because there is no minimap, no vision cone UI, and no health bar, the player survives by listening to Los Angeles at four inches off the concrete—and feeling sub-bass threats travel through their palms on the Xbox controller.

## Core Audio Architecture (UE5.9 Native MetaSounds)

- **Zero External Middleware Overhead:** Build 100% natively in **Unreal Engine 5.9 MetaSounds** (free, zero licensing fees, zero Linux plugin friction, and newly scriptable via UE5.9's expanded Audio/MetaSounds Python APIs).

- **Binaural Spatialization & Real Occlusion:** Route all world-space mono sound sources through binaural HRTF spatialization (headphone-ready 3D height and azimuth cues) with geometry-driven **Occlusion & Early Reflections** so a cat churring behind a dumpster or boots rounding a brick corner sound physically blocked until line-of-sight breaks.

- **The Height Filter Rule (Rat POV vs. Hector POV):**

- Every human voice (OverheardDialogue submix) passes through a dynamic **Low-Pass Filter (Cutoff = 1150–1550 Hz)**, slight chest-resonance boost (140 Hz, +3 dB), and wet concrete slap-back delay during Rat POV—making humans sound massive, muffled, and distant overhead.

- The exact millisecond AHectorHumanPawn is possessed in **Chapter 6 Scene 6.1**, bypass the Height Filter submix completely. Suddenly human voices, radio static, and Hector's own footsteps sound razor-clear, dry, and brutally ordinary.

## The Six Master MetaSound Graphs (Production Specs)

| MetaSound Asset | Inputs / Modulators | Signal & DSP Architecture | Xbox Haptic Sync |
|---|---|---|---|
| MS_LA_4AM_AmbienceBed | IndoorOcclusion (0–1), AlleyWidth, StormIntensity, TimeOfDay | 4-stem procedural mixer: (1) 101 freeway distant broadband bed, (2) 3D-panning LAPD helicopter rotor chop, (3) 60Hz neon/fluorescent electrical hum + random ballast flickers, (4) street pipe thermal clicks & wind drafts | Subtle 0.05 low-freq rumble strictly when helicopter passes directly overhead |
| MS_Rat_Footsteps_SurfaceMatrix | SurfaceEnum (PM_DryConcrete, PM_HotGrease, PM_ShallowWater, PM_BoxSpringCoil), GaitSpeed, bIsWet | Dual-layer micro-foley: soft fleshy pad tap + velocity-scaled sharp claw click; crossfades into sizzling grease hiss (PM_HotGrease), loud echoing droplet splashes (PM_ShallowWater), or metallic spring twangs (PM_BoxSpringCoil) | Crisp micro-pulses (0.08–0.18) on Xbox Right Small Grip motor synced to claw impact; stings (0.60) on hot grease scald |
| MS_Gnaw_DynamicMaterial | MaterialType (Plastic, RubberCord, Wood, NylonTwine, MetalZipTie), RT_AnalogDepth, bSparkSurgeActive | Triggered per rhythmic jaw bite: layered dry tooth-scrape transient + pitch-randomized tearing crackle; overlays crackling 60Hz high-voltage arc hiss (4–8 kHz band-pass) during Ch. 1's live wire surges | Synchronized sharp **RT Impulse Trigger** bite pulse (0.55–0.80) per chew; violent 1.00 full-motor shock burst if bitten mid-spark |
| MS_Vibration_SubBassBridge | DistanceCm, EmitterMassTag (Boot, VanTire, MetroTrain, Thunder), SurfaceConductivity | Inverse-square distance envelope driving a resonant sub-bass thump (32–78 Hz) + high-passed concrete grit scatter (2.5–6 kHz) + subtle storm-drain iron grate rattle | Directly fires UVibrationEmitterComponent -> Xbox Left Large Grip (0.35–1.00) + Right Grip grit scatter + camera micro-shake |
| MS_HeartRate_PanicEngine | PanicLevel (0–1), StaminaRatio, HypothermiaLevel | Procedural biological rhythm: double-beat *lub-dub* low-pass pulse (55 -> 195 BPM) + delicate rapid nasal whisker-breath layer; ducks non-essential ambient stems by -4 dB at peak terror so only the threat and your pulse remain | Drives rhythmic **Left Large Grip** *lub-dub* heartbeat (0.20 -> 0.50), replacing stealth HUD meters completely |
| MS_Scent_InhalePulse | LT_AnalogDepth (0–1), DominantScentChannel, bIsHumanPOV, RainWashout | Soft organic nasal air-draw + subtle harmonic texture uniquely tinted per scent (warm woody hum for Amber, sour dissonant metallic shimmer for Violet poison, taut low air-pressure buzz for Pale Blue gas). Collapses to a flat dry human sigh when bIsHumanPOV == true | Gentle **LT Impulse Trigger** breath flutter (0.10–0.22) proportional to analog trigger pull |

## Restraint-First Music & Silence Philosophy

- **No Traditional Action Score:** Never play orchestral chase music when a van reverses or a cat stalks you. Pure concrete acoustics, reversing beepers, diesel sub-bass, and your hammering heartbeat create ten times more dread than violins.

- **Minimal Acoustic Punctuation (TLOU2 Restraint):** Reserve music strictly for five quiet transitional breaths across the entire game (e.g., curling against Pops' warm wool sleeve in Scene 0.2, sitting beside Eli's backpack in Scene 3.4, dawn breaking over the 4th Street Bridge in Scene 6.3)—using sparse, dry, close-mic'd acoustic resonance (a single muted detuned nylon string, distant bowed iron resonance, or warm analog tape hum) that dissolves seamlessly back into the city bed within 15 seconds.

# 5. Vertical Slice Audio & Dialogue Production Checklist (Prologue + Chapter 1)

Record or source clean mono 48 kHz / 24-bit WAV assets for all 3D emitters (stereo strictly for non-directional ambient beds):

| Category | Specific Asset Stems Needed | Recording / Sourcing Approach | Gameplay Hook |
|---|---|---|---|
| **Protagonist Micro-Foley** | Paw taps (concrete, tile, wet asphalt, cardboard, metal cart), claw scrapes, subtle sniffing inhales (x8 variations), quiet distress chirps (x5), water lapping, wet fur shake | Close-mic DIY foley (dry leather fingertips on sandpaper/slate, toothpick snaps, fine brush bristles) or clean small-animal library | Directly replaces UI feedback for stamina, hydration, traction, and panic |
| **Gnaw & Mechanical Foley** | Polycarbonate plastic chew/snap, electrical tape peel, thick rubber cord bite, live 120V spark crackle + short-circuit *POP!*, brass ring *clink* on terrazzo/concrete | Close-mic real household foley (chewing/snapping zip-ties & plastic pens with pliers, dropping a brass ring onto ceramic tile) | Grounds the Relic and live-wire climax in unmistakable tactile reality |
| **Human "Weather" Stems** | Heavy EMT boots on tile, Exterminator boots on gravel + rhythmic **brass key ring clink**, pressurized stainless sprayer *hiss*, van diesel ignition + hydraulic air-brake + reversing beeper, Carlos kicking an aluminum can | Field-recorded or high-resolution urban SFX stems processed through MS_Vibration_SubBassBridge | Teaches players to identify every human threat purely by sound and Xbox rumble before seeing them |
| **Overheard Voice Lines (Height-Filtered)** | Stockroom worker (2 short mumbled phone lines), EMTs at Broadway overhang (3 brief clinical lines), Exterminator walkie-talkie crackle (2 clipped radio reports), Carlos coughing & cursing the dead space heater (2 breathless lines) | Naturalistic, un-theatrical vocal reads recorded off-axis and routed through the Rat POV Low-Pass Height Filter | Keeps human story fragments authentic, raw, and overheard rather than expository |

# 6. Next Concrete Step for UE5.9 Implementation

With all design scripts (01–06), technical architecture (07), and visual/audio bibles (08) in place, the next step is to open Unreal Engine 5.9 and build **Milestone 1 (The Four-Inch Greybox Gym)**:

- Initialize the BelowBroadway C++ UE5.9 project with BelowBroadwayTypes.h, ARatPawn, URatMovementComponent, and UVibrationEmitterComponent.

- Bind your Xbox controller via IMC_RatCore and verify all 4 motors (Left Grip, Right Grip, LT, RT) fire inside the Linux editor.

- Build MS_Rat_Footsteps_SurfaceMatrix and MS_Vibration_SubBassBridge first—so the very first greybox block you walk across already feels four inches tall in your eyes, ears, and hands.
