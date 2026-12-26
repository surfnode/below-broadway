# Below Broadway — UE5.9 Technical Architecture & Xbox Controller Spec

**Document:** 07 — Technical Architecture & Tactile Input Specification
**Engine Target:** Unreal Engine 5.9 (Linux Native / Vulkan RHI)
**Primary Input Device:** Xbox Wireless Controller (Series X|S / Xbox One — Asymmetric Sticks, Analog Triggers, 4-Motor Force Feedback)
**Performance Target:** Locked 60 FPS @ 1440p (TSR / DLSS) within a 16 GB VRAM budget
Core Engineering Goal: Make four-inch scale, weight, vulnerability, and non-human perception feel physically unmistakable in the player's hands—zero arcade floatiness, zero HUD clutter.

# 1. World Scale & Physical Realism Rules (1 UU = 1 cm)

Never scale the city up to fake rat size—build Los Angeles at true 1:1 human scale (1 Unreal Unit = 1 cm) so Lumen Global Illumination, Chaos Physics, audio attenuation, and shadows behave with photographic accuracy.

| Parameter | True-Scale Value | Realism & Feel Impact |
|---|---|---|
| **Protagonist Capsule (ARatPawn)** | Half-Height: 6.5 cm, Radius: 4.5 cm, Body Length: 22 cm (+ 18 cm tail) | Allows real sub-gap squeezing beneath 10 cm door weather-stripping, car wheel wells, and mattress box-spring coils. |
| **Camera Mount (Four-Inch Discipline)** | SpringArm socket Z = 8.5–10.5 cm above floor | A human boot (32 cm tall) looms like a three-story wall; a curb step (15 cm) reads as a physical ledge requiring a real hop. |
| **Cine-Camera Lens Profile** | 38mm prime baseline, f/1.8 aperture (drops to f/1.4 under panic) | Authentic macro photography look; shallow depth of field keeps background humans ominous, towering, and slightly soft-focused unless looking straight up. |
| **Ground Movement Speeds** | Stalk/Creep: 45 cm/s, Trot: 135 cm/s, Panic Sprint: 265 cm/s (198 cm/s carrying Relic) | Feels fast and grounded relative to sidewalk cracks without ever feeling "cartoonish" across a 40-foot parking apron. |
| **Collision & NavMesh Agent** | Custom NavAgentRadius = 5 cm, NavAgentHeight = 12 cm, CellSize = 4 cm (local tile nav volumes) | Enables Colony rats, Pale Pack hunters, and Cinder to route cleanly through broken bricks, behind appliances, and along mortar seams. |

## Procedural Micro-Physicality (Making Weight Tangible)

- **No Instant Pivots (Biological Inertia):** Use custom curve-driven acceleration (MaxAcceleration = 680 cm/s^2) and surface-dependent braking friction so sharp turns on wet quarry tile or hot fryer grease visibly slide the rat's hindquarters out before claws regain bite.

- **4-Point Spine & Ground Conform IK:** Fire four downward micro-traces (front shoulders, mid-spine, pelvis, tail root) every tick to conform the skeletal mesh seamlessly over corrugated pipes, curved tires, and cracked asphalt.

- **4-Ray Whisker Feelers:** Cast short (12 cm) forward-left, forward-right, and upper-brow line traces to trigger subtle procedural ear-pinning, micro camera ducking inside tight gaps, and physical squeeze-resistance feedback before the capsule blocks movement.

- **Physical Material Surface Matrix:** Query UPhysicalMaterial under front paws continuously to drive audio, traction, dust particles, and right-motor controller micro-rumble:

- PM_DryConcrete — crisp claw clicks, 1.0x traction, 0.4x acoustic radius.

- PM_WetAsphalt — damp patter, 0.88x traction, subtle splash droplets.

- PM_HotGrease — applies 6-second State.GreasedPaws tag, 0.35x braking friction, glossy paw decals, thermal hiss + sharp micro-rumble sting.

- PM_ShallowWater — 3.0x acoustic noise multiplier (alerts Pale Pack in Ch. 3), drag resistance, wet-coat roughness blend.

- PM_BoxSpringCoil — metallic twang audio, spring-flex impulse, narrow balance correction.

# 2. Xbox Controller Architecture & 4-Motor Tactile Feedback

*Below Broadway* uses UE5 **Enhanced Input** with two mutually exclusive UInputMappingContext assets (IMC_RatCore and IMC_HumanUtility for Chapter 6's POV inversion). Every major physical act—clamping down on Pops' brass ring, gnawing a live wire between sparks, inhaling a scent trail—maps directly to analog trigger depth and multi-motor force feedback so the player feels exhaustion and dread directly in their fingers.

## Complete Xbox Controller Map (IMC_RatCore vs. IMC_HumanUtility)

| Xbox Control | Rat POV (IMC_RatCore) | Tactile / Analog Behavior | Human POV (IMC_HumanUtility — Ch. 6) |
|---|---|---|---|
| **Left Stick (LS)** | Move / Stalk / Swim (analog gait) | 0–35% tilt = silent paw-by-paw stalk; 36–100% = full trot. Clicking **LS (L3)** = Shake off water/grease (clears wet lens). | Walk / Slow heavy stride (175 cm height) |
| **Right Stick (RS)** | Macro Camera Look + Whisker Peek | Clicking **RS (R3)** = Subtle vertical rear-up / sniff over curb lips (disabled when carrying Relic). | Look / Aim LED flashlight cone |
| **Left Trigger (LT — Analog)** | **Hold: Scent Focus & Whisker-Contour** | Analog depth scales olfactory zoom & breath-inhale intensity; deep pull triggers Whisker-Contour sonar pulse in darkness. | Raise / steady clipboard or catch-pole (Scent disabled — dead breath only) |
| **Right Trigger (RT — Analog)** | **Hold/Squeeze: Jaw Action (Clamp / Gnaw / Bite)** | **Core Tactile Mechanic:** Half-pull = delicate grip/test; rhythmic full-pull = **Gnaw** (plastic, twine, zip-tie, live orange cord). Holding **RT** (or toggle-assist option) keeps jaws clamped tight on the Relic. | Toggle LED Flashlight / Inspect Bait Station |
| **Left Bumper (LB)** | **Crouch / Flatten / Squeeze** | Lowers posture to 4 cm height for de-escalation (White-Muzzle), under-door squeezing, and hiding beneath tires/crates. | Crouch slowly onto one knee |
| **Right Bumper (RB)** | **Hold: Sprint / Panic Dash** | Drains stamina + raises heartbeat audio/camera focus-hunting; 0.75x speed cap while State.CarryingRelic is active. | Fast walk (heavy boot thud + louder brass key clink) |
| **A Button** | **Hop / Vault / Ledge Mantle** | Context-sensitive vertical hop onto curbs, pallets, floating debris, or ladder rungs (reduced arc while carrying Relic). | Interact / Open Truck Door / Lay Saltines |
| **B Button** | **Drop / Stash Relic (or Quick Evade Roll)** | Tap during movement = sharp directional dodge (falling knife / broom swing). **Hold 1.0s (3.0s in Ch. 6 Finale)** = Gently set down Relic cleanly on concrete. | Cancel / Step Back |
| **X Button** | **Contextual Interact / Drink / Nudge** | Lap AC drip / bottle-cap water, nudge plastic ramekin into snap traps, trigger Ch. 4 courtyard "nuisance" actions (bite cuff, knock can). | Check Bait Box / Mark Clipboard Entry |
| **Y Button** | **Distress Squeak / Colony Call** | Quiet soft chirp near Cinder/Colony (calls Cinder to heel); loud frantic daylight distress screech in Ch. 4 courtyard (attracts angry human stomps). | Click Shoulder Radio Mic ("...copy.") |
| **D-Pad** | **Thermal Shift (Up) / Accessibility Quick-Toggle (Down)** | Up gently biases night thermal shimmer; Down toggles Hold-vs-Toggle Jaw Carry for hand comfort during long carries. | Unused (reinforces human sensory minimalism) |

## 4-Motor Xbox Force Feedback Matrix (UForceFeedbackEffect)

Xbox Series X|S / Xbox One controllers contain **four distinct motors**: Left Large Grip (low-frequency heavy bass), Right Small Grip (high-frequency crisp texture), plus Left and Right **Impulse Triggers**. On Linux, pair wired USB or Bluetooth via xpadneo + UE5 SDL3 input backend so all four channels fire cleanly, with automatic downmix fallback to dual grip motors if a standard gamepad is connected.

| Gameplay Event | Left Large Motor (Low-Freq) | Right Small Motor (High-Freq) | LT / RT Impulse Triggers | Sensory Purpose |
|---|---|---|---|---|
| **Heavy Boots / EMT / Exterminator** | Rhythmic pulsing thud (0.35–0.85 scaled by distance inverse-square) | Brief grit crunch spike (0.15) on heel strike | None | Feel approaching giant footsteps through concrete *before* seeing them. |
| **Reversing Van / Metro B/D Line Tremor** | Sustained deep rumble (0.60–1.00) rising over 6 seconds | High-frequency concrete dust scatter (0.25–0.45) | Subtle LT flutter (0.15) | Sells massive mechanical weight; tells player the exact 12-second acoustic blind window in Ch. 3 by feel. |
| **Holding Pops' Relic (State.CarryingRelic)** | Subtle heavy drag pulse (0.08) during sprint | None | Gentle steady RT jaw-tension throb (0.18, climbs to 0.35 when exhausted) | Makes emotional burden physically felt in the player's trigger finger. |
| **Gnawing (Plastic / Zip-Tie / Live Orange Cord)** | Soft dull jaw-snap thud (0.12) per bite | Crisp tearing/splinter vibration (0.40–0.65) synced to audio | Sharp RT bite resistance pulse (0.55–0.80) on each chew; sudden violent electric buzz (1.00) if bitten during spark surge | Makes gnawing through Carlos' live heater cord genuinely nerve-wracking. |
| **Panic / Predator Proximity (Cat / Hawk / Python)** | Soft double-beat *lub-dub* (0.20 -> 0.50 rising with panic float) | Rapid shallow breathing micro-tremor (0.10) | None | Replaces a stealth detection meter; you literally feel your rat's heart hammering. |
| **Grease Scald / Bleach Spray / Glass Cut** | Sharp knockback kick (0.75) | Prolonged stinging high-frequency buzz (0.60 tapering over 3s) | Brief LT sensory-blind spasm (0.40) | Makes environmental hazards painful and memorable without floating health bars. |
| **Hypothermia / Shivering (Ch. 5 Rain)** | None | Intermittent rapid chattering bursts (0.15–0.28) every 2.5s | Soft LT/RT cold tremor (0.12) | Forces players to seek dry piers and warmth instinctively. |

# 3. Zero-HUD Sensory & Cinematography Pipeline

## Dynamic Panic Cinematography (URatCameraComponent)

- **Macro Focus-Hunting:** Link UCineCameraComponent::CurrentFocalDistance to a smoothed forward sphere-trace (15–120 cm), then inject a Perlin-noise focal jitter proportional to PanicLevel (0.0 -> 1.0). When a boot slams nearby or a knife hits the kitchen tile, the lens momentarily hunts out of focus for 0.25s before snapping sharp—mirroring documentary terror.

- **Handheld Micro-Breathing:** Apply subtle UMatineeCameraShake / UCameraShakeBase curves driven by current gait, stamina exhaustion, and cold shivering—never disorienting motion blur, strictly grounded physical lens weight.

- **Wet Lens Droplet Pass:** In Chapter 5 rain or Chapter 4 bleach washdown, blend a lightweight screen-space refraction normal map onto the post-process chain (LensWetness = 0.0 -> 1.0). Clicking **L3 (Fur Shake)** triggers an immediate clearing sweep across the lens.

## Multi-Layer Olfactory & Whisker-Contour Architecture

- **Scent Emitters (UScentSplineComponent):** Level designers author world-space splines tagged with EScentChannel (Amber_FoodRelic, Violet_PoisonBleach, Rust_PredatorColony, PaleBlue_GasSmoke, Lilac_MemoryClue).

- **Diegetic Rendering (Zero UI Arrows):** Holding **LT** smoothly blends a PostProcessVolume_Scent weight (0.0 -> 0.85):

- Desaturates distant scene color by 45% beyond 250 cm.

- Elevates opacity and ribbon curl speed on Niagara GPU spline emitters (NS_ScentRibbon_Master) modulated by local wind vectors and RainWashoutFactor (drives opacity to 0.0 during Chapter 5's flash flood).

- **Whisker-Contour Shader (Chapter 3 Pitch Darkness):** Inside locked-exposure dark culverts (Min EV100 = Max EV100 = -2.0), deep-pulling **LT** triggers a radial expanding spherical wave (Radius = 0 -> 180 cm over 1.2s) inside a custom Post-Process Material sampling SceneDepth and WorldNormal Sobel edges—briefly tracing nearby concrete curbs, rebar, and floating bottles in faint tactile silver dust without ever faking artificial lighting.

# 4. Core C++ Class & Subsystem Architecture (UE5.9)

Designed with clean modular boundaries so Prologue + Chapter 1 can be built immediately and scaled across Chapters 2–6 without refactoring.

## Core Gameplay Classes & Components

| Class / Component | Base Class | Primary Responsibilities |
|---|---|---|
| ARatPawn | ACharacter | Owns skeletal mesh, 4-point spine IK, whisker trace feelers, URatMovementComponent, URelicCarryComponent, UGnawInteractionComponent, URatCameraComponent, and UBiologicalSensoryComponent. |
| URatMovementComponent | UCharacterMovementComponent | Custom movement modes (MOVE_Squeeze, MOVE_PipeClimb, MOVE_ShallowWade, MOVE_SwimCurrent), physical material friction overrides (PM_HotGrease), carry-weight speed/jump clamps, and bIsInDirectSunlight heat fatigue. |
| URelicCarryComponent | UActorComponent | Manages Jaw_Socket PhysicsConstraint attachment for Pops' brass ring, Eli's Saint Jude pendant, or kitchen meat strip. Applies/removes State.CarryingRelic GameplayTag, spawns/tracks dropped Amber beacon, and feeds continuous RT trigger tension rumble. |
| UGnawInteractionComponent | UActorComponent | Staged chew state machine (Tape -> Insulation -> CoreWire or Twine -> Meat). Evaluates timed surge windows (Ch. 1 live orange cord), emits acoustic noise events (masked by Ch. 3 Metro tremors), and fires synchronized RT bite force feedback. |
| UBiologicalSensoryComponent | UActorComponent | Drives Scent Focus blend, Thermal overlay, Whisker-Contour sonar pulse, State.ColdMasked (Ch. 5 Python stealth), State.BlindedScent (Ch. 4 bleach), and routes nearby UVibrationEmitterComponent impulses straight into Xbox 4-motor Force Feedback. |
| UVibrationEmitterComponent | USceneComponent | Attached to boots, vehicle tires, kitchen clogs, Metro retaining walls, and thunder actors. Emits inverse-square distance impulses that simultaneously drive controller rumble, camera micro-shake, and localized concrete-dust Niagara bursts. |
| AHectorHumanPawn | ACharacter | Chapter 6 human POV pawn (175 cm camera, flashlight beam, clipboard/catch-pole state, boots + brass-key audio emitter). Strips all UBiologicalSensoryComponent layers cleanly on Possess(). |
| UBelowBroadwayCampaignSubsystem | UGameInstanceSubsystem | Single source of truth for campaign continuity across all six chapters (ERelicState, ColonyTrustLevel, bCinderSurvivedSweep, bCinderAliveAtBridge, and Chapter 6 ending evaluator). |

## Production-Ready C++ Core Types (BelowBroadwayTypes.h)

#pragma once

#include "CoreMinimal.h"

#include "GameplayTagContainer.h"

#include "BelowBroadwayTypes.generated.h"

UENUM(BlueprintType)

enum class EScentChannel : uint8

{

Amber_FoodAndRelic   UMETA(DisplayName = "Amber (Food / Pops / Relic)"),

Violet_ChemicalTrap  UMETA(DisplayName = "Violet (Poison / Bleach)"),

Rust_PredatorColony  UMETA(DisplayName = "Rust (Predator / Territory)"),

PaleBlue_GasFumes    UMETA(DisplayName = "Pale Blue (CO / Natural Gas)"),

Lilac_ClueTrail      UMETA(DisplayName = "Lilac (Missing Person Trail)")

};

UENUM(BlueprintType)

enum class ERelicState : uint8

{

InJaw                UMETA(DisplayName = "Carried in Jaw"),

DroppedInWorld       UMETA(DisplayName = "Dropped Temporarily"),

StashedInNest        UMETA(DisplayName = "Stashed in Brick Warren"),

LeftWithEli          UMETA(DisplayName = "Left with Eli (Ch. 3)"),

LostInSealedWarren   UMETA(DisplayName = "Sealed Behind Mesh (Ch. 4)"),

DroppedToSaveCinder  UMETA(DisplayName = "Dropped in Flood for Cinder (Ch. 5)"),

HeldAtBridge         UMETA(DisplayName = "Held at 4th St. Bridge (Ch. 6)")

};

USTRUCT(BlueprintType)

struct FBelowBroadwayCampaignData

{

GENERATED_BODY()

UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")

ERelicState RelicState = ERelicState::InJaw;

UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")

int32 ColonyTrustLevel = 0;

UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")

bool bCarlosSavedInCh1 = true;

UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")

bool bCinderSurvivedSweep = true;

UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")

bool bCinderAliveAtBridge = true;

UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")

FTransform SavedNestRelicTransform = FTransform::Identity;

};

USTRUCT(BlueprintType)

struct FVibrationImpulseData

{

GENERATED_BODY()

UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Vibration")

float PeakIntensity = 0.75f;

UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Vibration")

float AttenuationRadiusCm = 1200.0f;

UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Vibration")

float LowFreqWeight = 0.85f;

UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Vibration")

float HighFreqWeight = 0.25f;

UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Vibration")

bool bSpawnConcreteDust = true;

};

# 5. Audio Realism & Linux 16 GB VRAM Optimization Budget

## Binaural Four-Inch Soundscape (MetaSounds)

- **Height-Filtered Human Voices:** Apply a real-time low-pass filter (Cutoff = 1100–1600 Hz) + subtle concrete reflection reverb to all overheard human dialogue during Rat POV so voices always sound massive, distant, and towering above you—then strip the filter instantly during Hector's Chapter 6 POV so human voices suddenly sound razor-clear and mundane.

- **Distance-Layered LA 4 AM Bed:** Keep four looping MetaSound stems constantly mixed by occlusion traces: (1) distant 101 freeway roar, (2) overhead LAPD helicopter sweep panning in 3D space, (3) 60Hz fluorescent/neon transformer buzz, and (4) street-level water pipe clicks & wind gusts.

## 16 GB VRAM Linux Workstation Budget (UE5.9 Vulkan)

| Subsystem | Budget & Settings | Optimization Rule |
|---|---|---|
| **Global Illumination & Reflections** | Lumen Software Ray Tracing (Hardware RT off by default), r.Lumen.Reflections.DownsampleFactor 2 | Keeps crisp sodium streetlamp bounce & wet puddle reflections at 60 FPS without exceeding 16 GB VRAM. |
| **Hero Rat Groom (Fur Realism)** | Groom Hair Strands only at LOD0 (< 120 cm from camera); baked alpha fur cards at LOD1 (> 120 cm) | Eliminates close-up macro fur shimmering while keeping GPU hair-rasterization under 1.8 ms/frame. |
| **Background Colony & Swarms** | Lightweight Skeletal Mesh + AnimBudgetAllocator / Vertex-Animated static meshes beyond 600 cm | Avoids running full physics/IK rigs on non-hero rats. |
| **Chaos Cloth & Debris** | Active Chaos Cloth strictly on hero narrative tarps (Carlos' Ch. 1 hatchback lean-to); World Position Offset vertex wind shaders on all background encampment tarps | Cuts CPU physics frame time cleanly on multi-core Linux builds. |
| **Texture Streaming Pool** | r.Streaming.PoolSize 6144 (6 GB cap), Virtual Texturing enabled for high-res 4-inch close-up asphalt, brick, and terrazzo decals | Prevents VRAM spillover during rapid sprint transitions while keeping four-inch concrete textures razor sharp. |
| **Xbox Controller on Linux** | Wire via USB-C or pair over Bluetooth with xpadneo kernel driver; enable UE5 RawInput / SDL3 Gamepad backend | Guarantees accurate analog LT/RT trigger curves and clean 4-motor Force Feedback testing straight inside the UE5.9 Linux Editor. |

# 6. Immediate Build Order (Vertical Slice Sprint 1)

- **Project Bootstrap (BelowBroadway** **C++ UE5.9 Project):** Create ARatPawn, URatMovementComponent, BelowBroadwayTypes.h, and bind IMC_RatCore to your Xbox controller.

- **The Four-Inch Greybox Gym:** Build one 15-meter greybox test alley containing a 10 cm door gap, a 15 cm curb, a wet grease patch, a live test wire, a moving boot/tire collider with UVibrationEmitterComponent, and a physics-constrained Relic ring.

- **Tune Until It Feels Real:** Do not import final art until moving over concrete, holding the Relic on RT, feeling a passing tire vibrate your palms, and gnawing a wire feel undeniably heavy and tense in your hands on the Xbox controller.
