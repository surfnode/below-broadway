# Below Broadway — UE5.9 Technical Architecture & Xbox Tactile Spec

**Target Engine:** Unreal Engine 5.9 (Native Linux Vulkan / Windows DX12 parity)
**Target Hardware Baseline:** Consumer 16 GB VRAM GPU (16 GB VRAM) — Locked 60 FPS @ 1440p (TSR / DLSS Quality)
**Primary Input Device:** Xbox Wireless Controller / Xbox Series X|S Controller (Enhanced Input + 4-Channel Force Feedback with automatic Linux 2-motor fallback)
Realism Mandate: Zero arcade polish, zero floating capsules, zero neon "detective vision." Every inch of concrete, every paw step, every bite on a wire, and every vibration through the controller must feel heavy, physical, and real.

# 1. Micro-Scale Engineering & True-World Physics (1 UU = 1 cm)

The fastest way an animal game feels fake is scaling the world up 10x or leaving Unreal's default human movement parameters intact. Below Broadway builds Los Angeles at exact 1:1 real-world human scale (1 Unreal Unit = 1 cm) and engineers the rat pawn cleanly inside real physical tolerances.

## Exact World-to-Pawn Scale Table

| Real-World Element | Exact UE5 Dimension (cm) | Gameplay & Collision Rule |
|---|---|---|
| **Adult Norway Rat (Protagonist)** | Body length 22 cm (+18 cm tail), standing shoulder height 7.5 cm, flattened crawl height 4.2 cm | Dynamic dual-capsule / sphere-sweep root (Radius = 4.0 cm, HalfHeight = 6.5 cm standing -> 3.2 cm flattened). |
| **Four-Inch Camera Rig** | Eye/Lens height 8.5–10.0 cm (standing), 5.0 cm (flattened squeeze) | Never clips walls; dynamically pulls inward along 6 radial whisker raycasts. |
| **Alley Steel Door Gap** | 2.8–4.5 cm clearance beneath weather-stripping | Traversable only while holding Flatten/Squeeze (LB) with empty jaws (!State.CarryingRelic). |
| **Sidewalk Curb Lip** | 15.0 cm vertical drop/rise | Requires deliberate Mantle/Climb (A) — UE5 default MaxStepHeight capped strictly at 2.2 cm so curbs feel like real concrete ledges. |
| **Human Work Boot (The Exterminator)** | Sole length 31.0 cm, step height 18–25 cm | Casts full dynamic contact shadows and fires localized floor-vibration impulses within a 450 cm radius. |
| **Pops' Brass Wedding Band + Red Shoelace** | Ring diameter 2.1 cm, frayed shoelace 5.5 cm | Attached via damped UPhysicsConstraintComponent to Jaw_Socket so the red lace sways physically with inertia and wind. |

## Fixing Unreal's Small-Scale Physics Traps

- **Near-Clip Plane Override:** Set GNearClipPlane = 1.5f (down from Unreal's default 10 cm) in DefaultEngine.ini ([/Script/Engine.Engine] NearClipPlane=1.5). Without this, wire mesh, puddles, floorboards, and whiskers slice cleanly out of view at macro distances.

- **Custom Sub-Stepping & Sweep Tolerances:** Enable Physics Sub-Stepping (MaxSubstepDeltaTime = 0.008333, MaxSubsteps = 4) so fast-moving objects (falling chef's knife in Ch. 2, closing steel door, reversing van tires, flood debris) never tunnel through a 4 cm collision capsule.

- **No Auto-Step Cheese:** Drop MaxStepHeight to 2.2 cm and WalkableFloorAngle to 42 degrees. Anything taller than a pencil or broken brick lip requires physical paw-IK climbing or a timed leap—making small-scale navigation genuinely tactile.

# 2. Xbox Controller Layout & Four-Motor Tactile Feel

Everything in *Below Broadway* is tuned first and foremost for the **Xbox Wireless Controller** (Enhanced Input System). There is no HUD clutter—your hands feel the weight in your mouth, the grain of concrete, the pulse of approaching tires, and the crackle of live copper wires.

## Complete Xbox Controller Input Mapping

| Xbox Input | Rat POV (IMC_RatCore) | Tactile / Analog Behavior | Human POV (IMC_HumanUtility, Ch. 6) |
|---|---|---|---|
| **Left Stick (LS)** | Locomotion & Micro-Gait | Continuous 3-tier analog curve: 0.05–0.30 silent stalk/sniff, 0.30–0.78 cautious trot, 0.78–1.0 hurried scamper. | Heavy, grounded human walk (no sprint). |
| **Right Stick (RS)** | Macro Camera Look | Weighted inertia curve + subtle auto-leveling along tight pipes; slight focus-breathing lag on rapid whips. | Flat 175 cm documentary camera look. |
| **Left Trigger (LT — Analog)** | Scent Focus & Whisker-Contour Inhale | Half-pull = quiet sniff preview (local ribbons); Full-pull = deep inhale slowing gait by 35% to pull long-range scent trails and dark-tunnel Whisker-Contour edges. | Disabled (yields only a dull human exhale—highlighting sensory blindness). |
| **Right Trigger (RT — Analog)** | Jaw Control: Clench / Gnaw / Carry | Tap near Relic/Food to clamp firmly; Hold against chewable object (plastic latch, butcher twine, zip-tie, live wire) for rhythmic jaw bites matching trigger pressure. | Toggle LED Flashlight ON / OFF (crisp mechanical click). |
| **Left Bumper (LB — Hold)** | Flatten Spine / Squeeze / Submissive Posture | Drops body height from 7.5 cm to 4.2 cm to slide under doors, tires, and box springs; flattens ears to de-escalate Colony standoffs. | Crouch / Kneel (inspect bait boxes, kneel at Ch. 6 bridge pocket). |
| **Right Bumper (RB — Hold)** | Sprint / Panic Dash | Fast burst movement draining stamina rapidly; capped at 0.75x while carrying Relic; creates loud water ripples in Ch. 3. | Unused (no urgency in graveyard shift). |
| **A Button** | Leap / Mantle / Climb | Physical spring leap and vertical wire/brick/pipe grab (vertical climbing disabled when carrying Relic). | Climb curb / Step over debris. |
| **B Button** | Quick-Drop Relic / Lay Down | Tap to drop Relic immediately in an emergency; Hold 3.0s on Broadway terrazzo in Ch. 6 Finale to lay Pops' ring down permanently. | Lower / Stow Catch-Pole. |
| **X Button** | Context Action (Drink / Nudge / Warn) | Lap water from puddles & AC drips; nudge plastic ramekin into snap trap; Ch. 4 courtyard warning actions (nip cuff, knock can, daylight screech). | Inspect Bait Station / Log Clipboard / Lay Saltine Crackers. |
| **Y Button** | Shake Coat / Wipe Paws | Clears rainwater droplets off macro lens & restores warmth briefly (Ch. 5); wipes hot fryer grease traction penalty (Ch. 2); calms rapid breathing. | Check Radio / Wipe Lens. |
| **View / Menu** | Minimal Pause & Accessibility | Zero-HUD pause menu; optional subtle audio-cue captioning & rumble intensity scaling. | Same. |

## Xbox 4-Motor Tactile Rumble Matrix

Xbox controllers feature **Left Large Grip Motor** (deep low-frequency bass), **Right Small Grip Motor** (sharp high-frequency texture), plus Left & Right Impulse Triggers (supported natively on Windows via Windows.Gaming.Input and on Linux via xpadneo / SDL HID, with an automatic graceful fallback blending trigger channels at 40% into the Right Small Grip Motor when running standard Linux kernel xpad).

| In-World Event | Left Grip (Low-Freq Bass) | Right Grip (High-Freq Detail) | Impulse Triggers (LT / RT) | Physical Feeling Delivered |
|---|---|---|---|---|
| **Heavy Boots / Reversing Tires / Metro Train** | 0.25 -> 0.95 distance-attenuated sub-bass thrum | 0.10 concrete grit rattle | None | You feel pavement shaking before you see tires or boots enter frame. |
| **Gnawing (Plastic, Twine, Zip-Tie, Live Wire)** | 0.15 brief jaw-impact thud per bite | 0.45 sharp crisp tooth-scrape pulses | **RT:** 0.55 rhythmic bite resistance; spikes sharply during live-wire spark surges | Every bite feels physical—you feel plastic snap or copper crackle in your trigger finger. |
| **Carrying Pops' Brass Ring (State.CarryingRelic)** | 0.08 subtle heavy sway when turning hard | 0.05 faint metallic clink when ring taps tile | **RT:** 0.12 quiet, constant jaw-tension hum while moving | Constant physical reminder of emotional and mechanical burden in your mouth. |
| **Squeezing Tight Gaps (Doors, Mattresses, Pipes)** | 0.20 steady chest compression pulse | 0.30 fabric/metal scrape friction proportional to velocity | **LT + RT:** 0.25 lateral pressure rumble | Genuine claustrophobia—you feel box-spring coils and rusted tin brushing your ribs. |
| **Predator Heartbeat (Cat, Hawk, Exterminator, Python)** | Double-beat lub-dub (0.20–0.65) scaling from 70 to 180 BPM | Subtle quiver at peak panic | **LT:** 0.18 pulse synced with inhale | Rising dread without any red screen-border arcade warning. |
| **Hot Fryer Grease / Bleach Spray Burn** | 0.35 sharp jolt | 0.85 stinging high-frequency crackle fading over 4s | **RT:** 0.40 shock burst | Immediate physical sting when stepping on hot oil or chemical mist. |
| **Rain / Hypothermia Shiver (Ch. 5)** | 0.05 irregular cold shudder | 0.22 fine rapid tooth-chatter bursts until sheltered | **LT + RT:** 0.15 uneven chill ticks | Cold exhaustion that visibly eases the second you reach dry stone. |
| **Chapter 6 Human POV (Hector Morales)** | Blunt 0.18 heavy boot thuds only | Crisp 0.30 flashlight click / brass key clink only | **Completely silent** | Instant sensory numbness—you physically feel how disconnected humans are from the ground. |

# 3. Realistic Camera, Optics & Procedural Rat Animation

## Four-Inch Macro Cinematography (URatCineCameraComponent)

- **Lens & Focus Hunting:** Default 38mm focal length, aperture f/2.0 (deepening naturally to f/4.5 outdoors in Chapter 4 noon sunlight). Drive FocusSettings.ManualFocusDistance continuously via a damped spring trace straight ahead of the rat's snout, injecting tiny realistic **focus-hunting micro-oscillations** whenever PanicLevel > 0.6 (like a real camera operator struggling to pull focus on a panicked animal).

- **Zero Static Cutscenes:** Every camera angle—including the Prologue's curb-drain title card, Chapter 4's 90-second truck-tire sweep, and Chapter 6's Broadway final shot—runs live on the in-engine UCineCameraComponent with handheld micro-noise (PerlinNoise amplitude 0.15 cm resting -> 0.8 cm panicked).

- **6-Ray Whisker Clearance System:** Fire 6 short radial traces (12 cm length) left, right, up, and forward-diagonal from the snout socket every tick. These traces simultaneously:

- Smoothly nudge the camera boom inward inside crawlspaces without sudden spring-arm pops.

- Drive subtle ear-pinning and head-ducking BlendSpaces when brushing tight geometry.

- Feed lateral pressure intensity straight into the Xbox squeeze rumble curve.

## Realistic Grounded Rat Movement & Control Rig (No Floating Capsule)

A realistic Norway rat does not glide smoothly like a human FPS character—it moves in **micro-bursts**, flexing its spine, pivoting through its hips, and counterbalancing with a heavy hairless tail.

- **8-Joint Procedural Spine & 4-Paw Ground IK:** Build the hero rat Control Rig with full-body ground alignment (FBIK / ControlRig), pitching the spine dynamically over uneven concrete seams, curbs, and rusted corrugated pipes so all four paws plant accurately on sloped geometry.

- **Tail Counterbalance Physics:** Drive the 12-bone tail chain via UE5 AnimDynamics / RBAN (Rigid Body Anim Node) with tuned damping so it trails cleanly through puddles, whips up defensively during Colony standoffs, and curls tightly around the body when resting inside Pops' duffel or the 4th Street Bridge pocket.

- **Material-Driven Locomotion Response:** Query Physical Materials (PM_DryConcrete, PM_WetAsphalt, PM_HotGrease, PM_ShallowWater, PM_SoftMattress, PM_MetalPipe) every footstep to modulate GroundFriction, paw-print decals, acoustic noise multipliers (crucial for Chapter 3's Pale Pack), and Xbox grip micro-vibration.

# 4. Zero-HUD Realistic Sensory & Audio Pipeline

## Photographic Scent Visualization (Avoiding "Arcade Neon")

If scent trails look like glowing cyberpunk laser beams, realism dies instantly. Keep olfactory visuals grounded in atmospheric optics:

- **Desaturation & Focus Pull:** Holding LT subtly pulls color saturation down by 25% past 150 cm and gently vignettes peripheral vision, simulating sensory narrowing rather than toggling a sci-fi filter.

- **Volumetric Smoke-Wisp Ribbons (Niagara):** Author scent emitters as ultra-soft, wind-perturbed wisps hugging floor air currents (1–25 cm off the ground) with low opacity (0.18–0.35) and restrained natural hues:

- **Amber / Warm Gold:** Food, Pops' cedar scent, Relic beacon; mimics warm dust motes catching streetlights.

- **Sickly Violet-Gray:** Rodenticide, bleach; heavy, clinging chemical mist hugging the concrete seam.

- **Rust / Sharp Ash:** Predator musk, Colony territorial borders; jagged, agitated air distortion.

- **Pale Blue-Gray / Faint Yellow-Green Core:** CO fumes, natural gas; dense, suffocating low-lying vapor.

- **Whisker-Contour Dark Shader (Ch. 3):** Inside pitch-black storm drains (locked manual exposure EV100 = -2.0), holding LT sends a quiet radial inhale pulse (Radius = 180 cm) using a custom Post-Process Material sampling SceneDepth and WorldNormal edge silhouettes in faint damp-silver—just enough to read brick edges, debris islands, and pipes without breaking true darkness.

## Spatial Audio & Four-Inch Acoustic Perspective (MetaSounds)

Audio carries 50% of the realism. Use UE5 **MetaSounds** paired with native binaural HRTF spatialization:

- **Height-Based Human Low-Pass Filter:** Any human dialogue or radio source positioned > 100 cm above the rat pawn automatically passes through a subtle 1.8 kHz low-pass filter plus urban concrete early reflections—making standing humans sound massive, distant, and cavernous until they kneel down (Mariah at her stoop, Hector in Scene 6.2).

- **Dedicated Sub-Bass Vibration Bus:** Route heavy boots, diesel engines, Metro B/D Line trains, thunder, and closing steel doors to a parallel **Sub-Bass Tactile Bus** (25–80 Hz) that simultaneously drives audio punch, subtle camera impulse shakes, Niagara dust-jump bursts on concrete, and the Xbox Left Grip Motor.

- **Dynamic Breathing & Heartbeat MetaSound:** Procedural continuous breath layer responding to stamina, dehydration, hypothermia, gas density (coughing), and jaw state (carrying the Relic shifts breathing into muted nasal breaths—an astonishingly effective realism detail).

# 5. C++ / Blueprint Architecture & Data Structures (UE 5.9)

Keep C++ for core tick-sensitive systems (movement, whisker traces, sensory queries, rumble modulation, save-state subsystem) and Blueprints for level scripting, Niagara binding, and scene choreography.

## Core Module & Class Hierarchy

| Class / Component | Layer | Core Responsibility |
|---|---|---|
| **ARatPawn** **(ACharacter** **subclass)** | C++ Core | Micro-scale collision switching (standing vs. flattened), 6-ray whisker solver, Control Rig spine/IK interface, wet/greased coat material parameters. |
| **AHectorHumanPawn** **(ACharacter** **subclass)** | C++ Core | Chapter 6 human POV controller (175 cm camera, flashlight toggle, clipboard inspect, catch-pole interact, zero biological sensory components). |
| **URatMovementComponent** | C++ Core | 3-tier Xbox analog gait curve, physical-material friction overrides (PM_HotGrease), carry-weight speed/climb gating, steep-bank flood sliding. |
| **URelicCarryComponent** | C++ Core | Manages Jaw_Socket physics attachment, State.CarryingRelic tag toggling, quick-drop / 3-second finale lay-down, dropped Amber beacon spawning. |
| **UGnawInteractionComponent** | C++ Core | Analog RT chew cadence, material durability tracking, audio noise emission (for Pale Pack & worker alerts), live-wire spark timing minigame (Ch. 1). |
| **UBiologicalSensoryComponent** | C++ Core | Drives LT Scent Focus interpolation, Whisker-Contour shader radius, thermal overlay blending, and Chapter 5 Rain Scent-Washout suppression. |
| **UXboxTactileFeedbackComponent** | C++ Core | Unified 4-channel force-feedback mixer (Left Grip, Right Grip, LT/RT Impulse Triggers with Linux xpad fallback) subscribed to vibration, heartbeat, gnaw, and squeeze events. |
| **UBelowBroadwayCampaignSubsystem** | C++ UGameInstanceSubsystem | Persistent save-state manager tracking ERelicState, ColonyTrustLevel, bCinderSurvivedSweep, bCinderAliveAtBridge, and deterministic Ch. 6 ending evaluation. |

## GameplayTag Taxonomy (Config/DefaultGameplayTags.ini)

i
+GameplayTagList=(Tag="State.CarryingRelic")
+GameplayTagList=(Tag="State.CarryingFood")
+GameplayTagList=(Tag="State.Flattened")
+GameplayTagList=(Tag="State.GreasedPaws")
+GameplayTagList=(Tag="State.WetFur")
+GameplayTagList=(Tag="State.ColdMasked")
+GameplayTagList=(Tag="State.BlindedScent")
+GameplayTagList=(Tag="State.ExhaustedLimp")
+GameplayTagList=(Tag="Ability.Gnaw")
+GameplayTagList=(Tag="Ability.ClimbVertical")
+GameplayTagList=(Tag="Ability.Sprint")
+GameplayTagList=(Tag="Scent.Amber")
+GameplayTagList=(Tag="Scent.Violet")
+GameplayTagList=(Tag="Scent.Rust")
+GameplayTagList=(Tag="Scent.PaleBlue")



### Persistent Campaign Save Struct (`BelowBroadwaySaveGame.h`)

```cpp

UENUM(BlueprintType)

enum class ERelicState : uint8

{

InJaw               UMETA(DisplayName = "Carried in Jaw"),

StashedInNest       UMETA(DisplayName = "Stashed in Brick Warren Nest"),

LeftWithEli         UMETA(DisplayName = "Left Beside Eli in Drain"),

LostInSealedWarren  UMETA(DisplayName = "Sealed Behind Exterminator Plate"),

DroppedToSaveCinder UMETA(DisplayName = "Dropped in LA River Flood"),

HeldAtBridge        UMETA(DisplayName = "Present at 4th St Bridge"),

LaidOnBroadway      UMETA(DisplayName = "Laid Down on Broadway Terrazzo")

};

USTRUCT(BlueprintType)

struct FBelowBroadwayCampaignState

{

GENERATED_BODY()

UPROPERTY(SaveGame, BlueprintReadWrite)

ERelicState RelicState = ERelicState::InJaw;

UPROPERTY(SaveGame, BlueprintReadWrite)

int32 ColonyTrustLevel = 0;

UPROPERTY(SaveGame, BlueprintReadWrite)

bool bCarlosSavedCh1 = false;

UPROPERTY(SaveGame, BlueprintReadWrite)

bool bSaintJudeDeliveredCh3 = false;

UPROPERTY(SaveGame, BlueprintReadWrite)

bool bCinderSurvivedSweepCh4 = false;

UPROPERTY(SaveGame, BlueprintReadWrite)

bool bCinderAliveAtBridgeCh5 = false;

UPROPERTY(SaveGame, BlueprintReadWrite)

FTransform PopsDuffelAnchorTransform;

};

# 6. 16 GB VRAM Linux / UE5.9 Realism & Performance Budget

Built specifically so a mid-range desktop (16 GB VRAM GPU) can author, playtest, and profile photorealistic micro-scale Downtown LA at a locked 60 FPS without VRAM thrashing.

## Rendering & Memory Budget Table

| Subsystem | Photorealistic Setting (UE 5.9) | 16 GB VRAM Guardrail |
|---|---|---|
| **Geometry & Micro-Detail (Nanite)** | Enable Nanite on all macro concrete curbs, broken brick, asphalt cracks, trash piles, pallets, and storm-drain walls (Quixel/Fab Megascans). | Strict 1–2m texture streaming priority bias around rat snout; cap r.Streaming.PoolSize = 5500 MB so macro foreground stays razor-sharp while distant LA skyline stays lightweight. |
| **Global Illumination (Lumen)** | Hardware Ray Tracing (where supported under Vulkan) or Detail-Traced Software Lumen with crisp surface cache. | Disable expensive multi-bounce reflections on minor alley clutter; lock manual exposure (EV100) inside dark storm drains. |
| **Shadows (Virtual Shadow Maps)** | VSM enabled for razor-sharp contact shadows beneath boots, truck tires, chain-link fences, and the falling kitchen knife. | Cap dynamic shadow-casting lights per alley zone to 2–3 hero lights (streetlamp, headlight cone, Dante's lantern); bake static distant skyline bounce. |
| **Hero Rat Fur Groom** | Strand-based Groom Asset (HairStrands) for protagonist rat so rain, oil, and backlit whiskers look genuinely filmic at 10 cm. | Hard budget: < 60,000 hero strands at LOD0 (< 80 cm), transitioning cleanly to hair cards at LOD1 (> 150 cm). Colony/Pale Pack rats use optimized dual-layer hair cards exclusively. |
| **Cloth & Destruction (Chaos)** | Chaos Cloth on hero tarps (Carlos' Ch. 1 hatchback lean-to, Ch. 4 sweep tarps) and fractured cardboard/glass debris. | Use GPU vertex-animated wind shaders on all distant background tarps and trash bags. |
| **Linux / Vulkan & Xbox Controller Setup** | Run Editor & Packaged builds natively with -vulkan; pre-compile PSO shader caches (-LogPSO) before playtests. | Install/verify xpadneo (Bluetooth) or USB HID SDL gamepad mapping on Linux so UE5's EnhancedInput and 4-channel rumble effects respond cleanly with zero deadzone drift. |

# 7. Immediate Pre-Production Next Step (Vertical Slice Kickoff)

Do not build all six chapters at once. Execute **Prologue + Chapter 1 (*01 — The Cage & The Apron*)** as a self-contained, ultra-realistic 35-minute playable Vertical Slice:

- **Week 1–2 (Greybox & Controller Feel):** Create the UE 5.9 C++ project (BelowBroadway), configure NearClipPlane=1.5, build ARatPawn + URatMovementComponent, bind the full Xbox IMC_RatCore mapping, and tune the 4-motor rumble feel inside a simple greybox alley until moving, flattening, gnawing, and carrying a dummy ring *feels unforgettable* before touching art.

- **Week 3–4 (Sensory Suite & Hero Rat):** Integrate the hero rat skeletal mesh/Control Rig (4-paw IK + 8-joint spine + tail physics), Niagara scent wisps, sub-bass vibration bus, and the dynamic macro DOF CineCamera.

- **Week 5–8 (Vertical Slice World & Set Pieces):** Block out and dress the Wholesale Backroom (0.1), Broadway Overhang (0.2–0.3), 101 Mattress Encampment (1.1), Parking Apron & Exterminator Patrol (1.2), and Carlos' Hatchback / Orange Cord Climax (1.3) using Fab/Quixel Megascans + MetaSounds.
