#include "BBRatPawn.h"
#include "BBRatMovementComponent.h"
#include "BBRatCineCameraComponent.h"
#include "CineCameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "BBBiologicalSensoryComponent.h"
#include "BBXboxTactileComponent.h"
#include "BBRelicCarryComponent.h"
#include "BBRelicActor.h"
#include "BBGnawComponent.h"
#include "BBGnawableActor.h"
#include "BBPrologueActors.h"
#include "BBPrologueDirector.h"
#include "BBHUD.h"
#include "BelowBroadway.h"

#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputMappingContext.h"
#include "InputAction.h"
#include "InputModifiers.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/PlayerController.h"
#include "Animation/AnimSequence.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "Sound/SoundBase.h"

ABBRatPawn::ABBRatPawn(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer.SetDefaultSubobjectClass<UBBRatMovementComponent>(ACharacter::CharacterMovementComponentName))
{
	PrimaryActorTick.bCanEverTick = true;

	// 5x stage-scaled Norway rat collision capsule (19.0 UU radius, 31.0 UU half-height)
	GetCapsuleComponent()->InitCapsuleSize(UBBRatMovementComponent::StandingRadius, UBBRatMovementComponent::StandingHalfHeight);

	// Do not rotate capsule directly with camera yaw — rat turns via movement velocity + spine yaw
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	// Mesh sits flush with bottom of capsule facing +X
	if (USkeletalMeshComponent* SkelMesh = GetMesh())
	{
		SkelMesh->SetRelativeLocation(FVector(0.0f, 0.0f, -UBBRatMovementComponent::StandingHalfHeight));
		SkelMesh->SetRelativeRotation(FRotator(0.0f, 0.0f, 0.0f));
		SkelMesh->SetBoundsScale(1.6f);
	}

	MacroCamera = CreateDefaultSubobject<UBBRatCineCameraComponent>(TEXT("MacroCamera"));
	MacroCamera->SetupAttachment(RootComponent);

	SensoryComp = CreateDefaultSubobject<UBBBiologicalSensoryComponent>(TEXT("SensoryComp"));
	TactileComp = CreateDefaultSubobject<UBBXboxTactileComponent>(TEXT("TactileComp"));
	CarryComp = CreateDefaultSubobject<UBBRelicCarryComponent>(TEXT("CarryComp"));
	GnawComp = CreateDefaultSubobject<UBBGnawComponent>(TEXT("GnawComp"));
}

UBBRatMovementComponent* ABBRatPawn::GetRatMovement() const
{
	return Cast<UBBRatMovementComponent>(GetCharacterMovement());
}

void ABBRatPawn::BeginPlay()
{
	Super::BeginPlay();

	LoadProceduralAssets();
	BuildRuntimeInputMapping();

	if (GnawComp)
	{
		GnawComp->OnRatGnawBite.AddDynamic(this, &ABBRatPawn::HandleGnawBite);
	}
	if (CarryComp)
	{
		CarryComp->OnCarryStateChanged.AddDynamic(this, &ABBRatPawn::HandleCarryChanged);
	}

	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (ULocalPlayer* LP = PC->GetLocalPlayer())
		{
			if (UEnhancedInputLocalPlayerSubsystem* Sub = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
			{
				Sub->AddMappingContext(IMC_RatCore, 0);
			}
		}
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->ViewPitchMin = -55.0f;
			PC->PlayerCameraManager->ViewPitchMax = 55.0f;
		}
	}

	PlayClipIfChanged(FName("Idle"), true, 1.0f);
}

void ABBRatPawn::LoadProceduralAssets()
{
	if (USkeletalMesh* RatMesh = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Mesh/RatPlayable/RatPlayable/SkeletalMeshes/RatPlayable.RatPlayable")))
	{
		GetMesh()->SetSkeletalMesh(RatMesh);
	}
	else if (USkeletalMesh* FallbackMesh = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Mesh/RatPlayable/RatPlayable.RatPlayable")))
	{
		GetMesh()->SetSkeletalMesh(FallbackMesh);
	}

	static const TArray<FName> ClipNames = {
		FName("Idle"), FName("Walk"), FName("Trot"), FName("Gallop"), FName("Bound"),
		FName("FlattenIdle"), FName("FlattenCrawl"), FName("Jump"), FName("Gnaw"),
		FName("BoxGuard"), FName("LungeBite"), FName("Drink"), FName("CurlRest"), FName("Sniff"),
		FName("Climb"), FName("ClimbIdle")
	};

	for (const FName& Name : ClipNames)
	{
		const FString PathA = FString::Printf(TEXT("/Game/Mesh/RatPlayable/RatPlayable/SkeletalMeshes/RatPlayable%s.RatPlayable%s"), *Name.ToString(), *Name.ToString());
		const FString PathB = FString::Printf(TEXT("/Game/Mesh/RatPlayable/RatPlayable/SkeletalMeshes/RatPlayable_%s.RatPlayable_%s"), *Name.ToString(), *Name.ToString());
		UAnimSequence* Seq = LoadObject<UAnimSequence>(nullptr, *PathA);
		if (!Seq)
		{
			Seq = LoadObject<UAnimSequence>(nullptr, *PathB);
		}
		if (Seq)
		{
			AnimClips.Add(Name, Seq);
		}
	}

	SfxGnaw = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_GnawPlastic.SFX_GnawPlastic"));
	SfxLatchSnap = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_LatchSnap.SFX_LatchSnap"));
	SfxRingClink = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_RingClink.SFX_RingClink"));
	SfxScurry = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_RatScurry.SFX_RatScurry"));
	SfxShavingsRustle = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_ShavingsRustle.SFX_ShavingsRustle"));
	SfxSniff = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_RatSniff.SFX_RatSniff"));
	SfxRatChirp = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_RatChirp.SFX_RatChirp"));
	SfxWaterLap = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_WaterLap.SFX_WaterLap"));
	SfxEat = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_Eat.SFX_Eat"));
	SfxClaw = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_ClawClimb.SFX_ClawClimb"));

	UE_LOG(LogBelowBroadway, Log, TEXT("Rat loaded %d animation clips."), AnimClips.Num());
}

void ABBRatPawn::BuildRuntimeInputMapping()
{
	if (IMC_RatCore)
	{
		return;
	}

	auto MakeAction = [&](const TCHAR* Name, EInputActionValueType Type) -> UInputAction*
	{
		UInputAction* Act = NewObject<UInputAction>(this, Name);
		Act->ValueType = Type;
		return Act;
	};

	IA_Move = MakeAction(TEXT("IA_Move"), EInputActionValueType::Axis2D);
	IA_Look = MakeAction(TEXT("IA_Look"), EInputActionValueType::Axis2D);
	IA_Zoom = MakeAction(TEXT("IA_Zoom"), EInputActionValueType::Axis1D);
	IA_Jump = MakeAction(TEXT("IA_Jump"), EInputActionValueType::Boolean);
	IA_Flatten = MakeAction(TEXT("IA_Flatten"), EInputActionValueType::Boolean);
	IA_Sprint = MakeAction(TEXT("IA_Sprint"), EInputActionValueType::Boolean);
	IA_ScentFocus = MakeAction(TEXT("IA_ScentFocus"), EInputActionValueType::Axis1D);
	IA_Jaw = MakeAction(TEXT("IA_Jaw"), EInputActionValueType::Boolean);
	IA_Context = MakeAction(TEXT("IA_Context"), EInputActionValueType::Boolean);
	IA_DropRelic = MakeAction(TEXT("IA_DropRelic"), EInputActionValueType::Boolean);
	IA_SwapCarry = MakeAction(TEXT("IA_SwapCarry"), EInputActionValueType::Boolean);
	IA_BoxGuard = MakeAction(TEXT("IA_BoxGuard"), EInputActionValueType::Boolean);
	IA_SidleShove = MakeAction(TEXT("IA_SidleShove"), EInputActionValueType::Boolean);
	IA_Debug1 = MakeAction(TEXT("IA_Debug1"), EInputActionValueType::Boolean);
	IA_Debug2 = MakeAction(TEXT("IA_Debug2"), EInputActionValueType::Boolean);
	IA_Debug3 = MakeAction(TEXT("IA_Debug3"), EInputActionValueType::Boolean);
	IA_ToggleHelp = MakeAction(TEXT("IA_ToggleHelp"), EInputActionValueType::Boolean);

	IMC_RatCore = NewObject<UInputMappingContext>(this, TEXT("IMC_RatCore"));

	auto AddSwizzle = [&](FEnhancedActionKeyMapping& M)
	{
		UInputModifierSwizzleAxis* Sw = NewObject<UInputModifierSwizzleAxis>(IMC_RatCore);
		Sw->Order = EInputAxisSwizzle::YXZ;
		M.Modifiers.Add(Sw);
	};
	auto AddNegate = [&](FEnhancedActionKeyMapping& M, bool bX = true, bool bY = true)
	{
		UInputModifierNegate* Neg = NewObject<UInputModifierNegate>(IMC_RatCore);
		Neg->bX = bX;
		Neg->bY = bY;
		Neg->bZ = false;
		M.Modifiers.Add(Neg);
	};

	// Move: Left Stick + WASD
	{
		FEnhancedActionKeyMapping& Stick = IMC_RatCore->MapKey(IA_Move, EKeys::Gamepad_Left2D);
		UInputModifierDeadZone* DZ = NewObject<UInputModifierDeadZone>(IMC_RatCore);
		DZ->LowerThreshold = 0.08f;
		Stick.Modifiers.Add(DZ);

		FEnhancedActionKeyMapping& W = IMC_RatCore->MapKey(IA_Move, EKeys::W);
		AddSwizzle(W);
		FEnhancedActionKeyMapping& S = IMC_RatCore->MapKey(IA_Move, EKeys::S);
		AddSwizzle(S); AddNegate(S);
		IMC_RatCore->MapKey(IA_Move, EKeys::D);
		FEnhancedActionKeyMapping& A = IMC_RatCore->MapKey(IA_Move, EKeys::A);
		AddNegate(A);
	}

	// Look: Right Stick + Mouse 2D
	{
		FEnhancedActionKeyMapping& RStick = IMC_RatCore->MapKey(IA_Look, EKeys::Gamepad_Right2D);
		UInputModifierDeadZone* DZ = NewObject<UInputModifierDeadZone>(IMC_RatCore);
		DZ->LowerThreshold = 0.10f;
		RStick.Modifiers.Add(DZ);
		UInputModifierScalar* Sc = NewObject<UInputModifierScalar>(IMC_RatCore);
		Sc->Scalar = FVector(2.2f, 1.8f, 1.0f);
		RStick.Modifiers.Add(Sc);

		IMC_RatCore->MapKey(IA_Look, EKeys::Mouse2D);
		IMC_RatCore->MapKey(IA_Zoom, EKeys::MouseWheelAxis);
	}

	// Jump / Leap: A + Space
	IMC_RatCore->MapKey(IA_Jump, EKeys::Gamepad_FaceButton_Bottom);
	IMC_RatCore->MapKey(IA_Jump, EKeys::SpaceBar);

	// Flatten / Squeeze: LB + LeftCtrl + C
	IMC_RatCore->MapKey(IA_Flatten, EKeys::Gamepad_LeftShoulder);
	IMC_RatCore->MapKey(IA_Flatten, EKeys::LeftControl);
	IMC_RatCore->MapKey(IA_Flatten, EKeys::C);

	// Sprint / Bound: RB + LeftShift
	IMC_RatCore->MapKey(IA_Sprint, EKeys::Gamepad_RightShoulder);
	IMC_RatCore->MapKey(IA_Sprint, EKeys::LeftShift);

	// Scent Focus: LT + RightMouseButton + V
	IMC_RatCore->MapKey(IA_ScentFocus, EKeys::Gamepad_LeftTriggerAxis);
	IMC_RatCore->MapKey(IA_ScentFocus, EKeys::RightMouseButton);
	IMC_RatCore->MapKey(IA_ScentFocus, EKeys::V);

	// Jaw Clench / Gnaw / Pick Up / Lunge-Bite: RT + LeftMouseButton + E
	IMC_RatCore->MapKey(IA_Jaw, EKeys::Gamepad_RightTrigger);
	IMC_RatCore->MapKey(IA_Jaw, EKeys::LeftMouseButton);
	IMC_RatCore->MapKey(IA_Jaw, EKeys::E);

	// Context Interact (Drink / Nudge / Curl): X + F
	IMC_RatCore->MapKey(IA_Context, EKeys::Gamepad_FaceButton_Left);
	IMC_RatCore->MapKey(IA_Context, EKeys::F);

	// Drop Relic: B + Q
	IMC_RatCore->MapKey(IA_DropRelic, EKeys::Gamepad_FaceButton_Right);
	IMC_RatCore->MapKey(IA_DropRelic, EKeys::Q);

	// Swap Carry Mode (Mouth <-> Bimanual Paw Hold) / Shake Coat: Y + R
	IMC_RatCore->MapKey(IA_SwapCarry, EKeys::Gamepad_FaceButton_Top);
	IMC_RatCore->MapKey(IA_SwapCarry, EKeys::R);

	// Rat Defense / Combat from Mechanics PDF: Upright Boxing Guard (G / DPad Down), Sidle Shove (T / DPad Right)
	IMC_RatCore->MapKey(IA_BoxGuard, EKeys::Gamepad_DPad_Down);
	IMC_RatCore->MapKey(IA_BoxGuard, EKeys::G);
	IMC_RatCore->MapKey(IA_SidleShove, EKeys::Gamepad_DPad_Right);
	IMC_RatCore->MapKey(IA_SidleShove, EKeys::T);

	// Scene Jump & Help Overlay
	IMC_RatCore->MapKey(IA_Debug1, EKeys::One);
	IMC_RatCore->MapKey(IA_Debug2, EKeys::Two);
	IMC_RatCore->MapKey(IA_Debug3, EKeys::Three);
	IMC_RatCore->MapKey(IA_ToggleHelp, EKeys::H);
	IMC_RatCore->MapKey(IA_ToggleHelp, EKeys::Tab);
	IMC_RatCore->MapKey(IA_ToggleHelp, EKeys::Gamepad_Special_Left);
}

void ABBRatPawn::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	BuildRuntimeInputMapping();

	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		EIC->BindAction(IA_Move, ETriggerEvent::Triggered, this, &ABBRatPawn::OnMove);
		EIC->BindAction(IA_Move, ETriggerEvent::Completed, this, &ABBRatPawn::OnMoveCompleted);
		EIC->BindAction(IA_Look, ETriggerEvent::Triggered, this, &ABBRatPawn::OnLook);
		EIC->BindAction(IA_Zoom, ETriggerEvent::Triggered, this, &ABBRatPawn::OnZoom);
		EIC->BindAction(IA_Jump, ETriggerEvent::Started, this, &ABBRatPawn::OnJumpStarted);
		EIC->BindAction(IA_Jump, ETriggerEvent::Completed, this, &ABBRatPawn::OnJumpCompleted);
		EIC->BindAction(IA_Flatten, ETriggerEvent::Started, this, &ABBRatPawn::OnFlattenStarted);
		EIC->BindAction(IA_Flatten, ETriggerEvent::Completed, this, &ABBRatPawn::OnFlattenCompleted);
		EIC->BindAction(IA_Sprint, ETriggerEvent::Started, this, &ABBRatPawn::OnSprintStarted);
		EIC->BindAction(IA_Sprint, ETriggerEvent::Completed, this, &ABBRatPawn::OnSprintCompleted);
		EIC->BindAction(IA_ScentFocus, ETriggerEvent::Triggered, this, &ABBRatPawn::OnScentFocusTriggered);
		EIC->BindAction(IA_ScentFocus, ETriggerEvent::Completed, this, &ABBRatPawn::OnScentFocusCompleted);
		EIC->BindAction(IA_Jaw, ETriggerEvent::Started, this, &ABBRatPawn::OnJawStarted);
		EIC->BindAction(IA_Jaw, ETriggerEvent::Completed, this, &ABBRatPawn::OnJawCompleted);
		EIC->BindAction(IA_Context, ETriggerEvent::Started, this, &ABBRatPawn::OnContextStarted);
		EIC->BindAction(IA_DropRelic, ETriggerEvent::Started, this, &ABBRatPawn::OnDropRelicStarted);
		EIC->BindAction(IA_SwapCarry, ETriggerEvent::Started, this, &ABBRatPawn::OnSwapCarryOrShakeStarted);
		EIC->BindAction(IA_BoxGuard, ETriggerEvent::Started, this, &ABBRatPawn::OnBoxGuardStarted);
		EIC->BindAction(IA_BoxGuard, ETriggerEvent::Completed, this, &ABBRatPawn::OnBoxGuardCompleted);
		EIC->BindAction(IA_SidleShove, ETriggerEvent::Started, this, &ABBRatPawn::OnSidleShoveStarted);
		EIC->BindAction(IA_Debug1, ETriggerEvent::Started, this, &ABBRatPawn::OnDebugScene1);
		EIC->BindAction(IA_Debug2, ETriggerEvent::Started, this, &ABBRatPawn::OnDebugScene2);
		EIC->BindAction(IA_Debug3, ETriggerEvent::Started, this, &ABBRatPawn::OnDebugScene3);
		EIC->BindAction(IA_ToggleHelp, ETriggerEvent::Started, this, &ABBRatPawn::OnToggleControlsHint);
	}
}

void ABBRatPawn::OnMove(const FInputActionValue& Value)
{
	UBBRatMovementComponent* Move = GetRatMovement();
	if (!Move || StunTimer > 0.0f)
	{
		return;
	}
	if (bIsCurledResting)
	{
		bIsCurledResting = false;
	}

	const FVector2D Vec = Value.Get<FVector2D>();
	const float Mag = FMath::Clamp(Vec.Size(), 0.0f, 1.0f);
	Move->SetAnalogInputMagnitude(Mag);

	if (Controller)
	{
		if (UBBRatMovementComponent* ClimbMove = GetRatMovement())
		{
			if (ClimbMove->bIsMantling) { return; }
			if (ClimbMove->bIsClimbing)
			{
				AddMovementInput(ClimbMove->GetClimbUp(), Vec.Y);
				AddMovementInput(ClimbMove->GetClimbRight(), Vec.X);
				return;
			}
		}
		const FRotator YawRot(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
		const FVector Fwd = FRotationMatrix(YawRot).GetUnitAxis(EAxis::X);
		const FVector Right = FRotationMatrix(YawRot).GetUnitAxis(EAxis::Y);
		AddMovementInput(Fwd, Vec.Y);
		AddMovementInput(Right, Vec.X);
	}
}

void ABBRatPawn::OnMoveCompleted(const FInputActionValue& Value)
{
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->SetAnalogInputMagnitude(0.0f);
	}
}

void ABBRatPawn::OnLook(const FInputActionValue& Value)
{
	const FVector2D Vec = Value.Get<FVector2D>();
	AddControllerYawInput(Vec.X * 0.85f);
	AddControllerPitchInput(-Vec.Y * 0.70f);
}

void ABBRatPawn::OnZoom(const FInputActionValue& Value)
{
	if (MacroCamera) { MacroCamera->AddZoomSteps(Value.Get<float>()); }
}

void ABBRatPawn::OnJumpStarted(const FInputActionValue& Value)
{
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		bIsCurledResting = false;
		Move->BeginJumpCharge();
	}
}

void ABBRatPawn::OnJumpCompleted(const FInputActionValue& Value)
{
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->ReleaseJumpCharge();
	}
}

void ABBRatPawn::OnFlattenStarted(const FInputActionValue& Value)
{
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bWantsFlatten = true;
	}
}

void ABBRatPawn::OnFlattenCompleted(const FInputActionValue& Value)
{
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bWantsFlatten = false;
	}
}

void ABBRatPawn::OnSprintStarted(const FInputActionValue& Value)
{
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bWantsSprint = true;
	}
}

void ABBRatPawn::OnSprintCompleted(const FInputActionValue& Value)
{
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bWantsSprint = false;
	}
}

void ABBRatPawn::OnScentFocusTriggered(const FInputActionValue& Value)
{
	const float Pull = FMath::Clamp(Value.Get<float>(), 0.0f, 1.0f);
	if (SensoryComp)
	{
		SensoryComp->SetScentFocusInput(Pull > 0.05f ? Pull : 1.0f);
	}
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bIsInScentFocus = true;
	}
}

void ABBRatPawn::OnScentFocusCompleted(const FInputActionValue& Value)
{
	if (SensoryComp)
	{
		SensoryComp->SetScentFocusInput(0.0f);
	}
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bIsInScentFocus = false;
	}
}

void ABBRatPawn::OnJawStarted(const FInputActionValue& Value)
{
	if (StunTimer > 0.0f)
	{
		return;
	}
	bIsCurledResting = false;

	// Priority 1: Pick up Pops' Relic or food scrap if nearby and jaws are empty
	if (CarryComp && !CarryComp->IsCarryingAnyItem() && CarryComp->TryPickUpNearest(GetMesh()))
	{
		return;
	}

	// Priority 2: Gnaw nearby chewable object (disabled while carrying Relic!)
	const bool bCanGnaw = !(CarryComp && CarryComp->IsCarryingAnyItem());
	if (GnawComp && bCanGnaw && GnawComp->FindNearestGnawable())
	{
		GnawComp->SetGnawHeld(true, true);
		return;
	}

	// Priority 3: Fast coiled lunge-and-bite snap (from rat mechanics PDF!)
	if (bCanGnaw && !bIsLungeBiting)
	{
		bIsLungeBiting = true;
		ActionAnimTimer = 0.38f;
		LaunchCharacter(GetActorForwardVector() * (82.0f * BBTags::StageScale) + FVector(0.0f, 0.0f, 45.0f * BBTags::StageScale), false, false);
		if (TactileComp)
		{
			TactileComp->PulseVibrationImpact(0.18f, 0.42f, 0.12f);
		}
	}
}

void ABBRatPawn::OnJawCompleted(const FInputActionValue& Value)
{
	if (GnawComp)
	{
		GnawComp->SetGnawHeld(false, true);
	}
}

void ABBRatPawn::OnContextStarted(const FInputActionValue& Value)
{
	if (StunTimer > 0.0f)
	{
		return;
	}
	if (ABBInteractableActor* Target = FindNearestInteractable())
	{
		Target->TriggerInteract(this);
		OnContextInteract.Broadcast(Target);
	}
}

void ABBRatPawn::OnDropRelicStarted(const FInputActionValue& Value)
{
	if (CarryComp && CarryComp->DropHeldItem())
	{
	}
}

void ABBRatPawn::OnSwapCarryOrShakeStarted(const FInputActionValue& Value)
{
	if (CarryComp && CarryComp->IsCarryingAnyItem())
	{
		CarryComp->ToggleCarryMode(GetMesh());
		if (TactileComp)
		{
			TactileComp->PulseVibrationImpact(0.10f, 0.22f, 0.10f);
		}
	}
	else if (SensoryComp)
	{
		// Shake coat / calm rapid breathing
		SensoryComp->AddPanicImpulse(-0.18f);
		if (TactileComp)
		{
			TactileComp->PulseVibrationImpact(0.12f, 0.35f, 0.18f);
		}
	}
}

void ABBRatPawn::OnBoxGuardStarted(const FInputActionValue& Value)
{
	bIsUprightBoxing = true;
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bIsUprightGuard = true;
	}
}

void ABBRatPawn::OnBoxGuardCompleted(const FInputActionValue& Value)
{
	bIsUprightBoxing = false;
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->bIsUprightGuard = false;
	}
}

void ABBRatPawn::OnSidleShoveStarted(const FInputActionValue& Value)
{
	if (StunTimer > 0.0f || bIsSidleShoving)
	{
		return;
	}
	// Broadside lateral hip-check ("sidle" from rat mechanics PDF)
	bIsSidleShoving = true;
	ActionAnimTimer = 0.34f;
	LaunchCharacter(GetActorRightVector() * (95.0f * BBTags::StageScale) + FVector(0.0f, 0.0f, 35.0f * BBTags::StageScale), false, false);
	if (TactileComp)
	{
		TactileComp->PulseVibrationImpact(0.32f, 0.25f, 0.14f);
	}
}

void ABBRatPawn::OnDebugScene1(const FInputActionValue& Value)
{
	TActorIterator<ABBPrologueDirector> It(GetWorld());
	if (It) { It->StartScene(EPrologueScene::Scene01_FluorescentWire); }
}
void ABBRatPawn::OnDebugScene2(const FInputActionValue& Value)
{
	TActorIterator<ABBPrologueDirector> It(GetWorld());
	if (It) { It->StartScene(EPrologueScene::Scene02_FourInchesTile); }
}
void ABBRatPawn::OnDebugScene3(const FInputActionValue& Value)
{
	TActorIterator<ABBPrologueDirector> It(GetWorld());
	if (It) { It->StartScene(EPrologueScene::Scene03_ColdHands); }
}
void ABBRatPawn::OnToggleControlsHint(const FInputActionValue& Value)
{
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (ABBHUD* HUD = Cast<ABBHUD>(PC->GetHUD()))
		{
			HUD->ToggleControlsOverlay();
		}
	}
}

void ABBRatPawn::HandleGnawBite(ABBGnawableActor* Target, bool bBroke)
{
	if (TactileComp)
	{
		TactileComp->PulseGnawBite(bBroke);
	}
	if (bBroke)
	{
		if (SfxLatchSnap)
		{
			UGameplayStatics::PlaySoundAtLocation(this, SfxLatchSnap, GetActorLocation(), 0.95f);
		}
		if (MacroCamera)
		{
			MacroCamera->AddVibrationShake(0.35f, 0.25f);
		}
	}
	else if (SfxGnaw)
	{
		UGameplayStatics::PlaySoundAtLocation(this, SfxGnaw, GetActorLocation(), 0.72f, FMath::FRandRange(0.92f, 1.08f));
	}
	OnNoiseEmitted.Broadcast(bBroke ? 240.0f : 140.0f);
}

void ABBRatPawn::HandleCarryChanged(ABBRelicActor* Item, bool bPickedUp)
{
	if (SfxRingClink && Item && Item->bIsPopsRelic)
	{
		UGameplayStatics::PlaySoundAtLocation(this, SfxRingClink, GetActorLocation(), bPickedUp ? 0.85f : 0.65f);
	}
	if (TactileComp && bPickedUp)
	{
		TactileComp->PulseVibrationImpact(0.22f, 0.30f, 0.16f);
	}
}

void ABBRatPawn::ApplyStun(float Duration)
{
	StunTimer = FMath::Max(StunTimer, Duration);
	if (GnawComp)
	{
		GnawComp->SetGnawHeld(false, false);
	}
	if (SensoryComp)
	{
		SensoryComp->AddPanicImpulse(0.55f);
	}
	if (MacroCamera)
	{
		MacroCamera->AddVibrationShake(0.85f, Duration * 0.6f);
	}
	if (TactileComp)
	{
		TactileComp->PulseVibrationImpact(0.85f, 0.55f, 0.35f);
	}
}

void ABBRatPawn::TriggerDrinkAction(float Duration)
{
	bIsDrinking = true;
	DrinkTimer = Duration;
	if (UBBRatMovementComponent* Move = GetRatMovement())
	{
		Move->Hydration = 1.0f;
		Move->Stamina = 1.0f;
	}
	if (SfxWaterLap)
	{
		UGameplayStatics::PlaySoundAtLocation(this, SfxWaterLap, GetActorLocation(), 0.85f);
	}
}

void ABBRatPawn::TriggerEatAction(float Duration)
{
	bIsDrinking = true;	// same head-down pose
	DrinkTimer = Duration;
	if (UBBRatMovementComponent* Move = GetRatMovement()) { Move->Stamina = 1.0f; }
	if (SfxEat) { UGameplayStatics::PlaySoundAtLocation(this, SfxEat, GetActorLocation(), 0.9f, FMath::FRandRange(0.95f, 1.12f)); }
}

void ABBRatPawn::TriggerCurlRest(bool bEnable)
{
	bIsCurledResting = bEnable;
	if (SensoryComp)
	{
		SensoryComp->SetThermalComfortTarget(bEnable ? 1.0f : 0.0f);
	}
}

void ABBRatPawn::ApplyVibrationImpulse(float LowFreq, float HighFreq, float CamShake, float PanicBoost)
{
	if (TactileComp)
	{
		TactileComp->PulseVibrationImpact(LowFreq, HighFreq, 0.32f);
	}
	if (MacroCamera)
	{
		MacroCamera->AddVibrationShake(CamShake, 0.34f);
	}
	if (SensoryComp && PanicBoost > 0.0f)
	{
		SensoryComp->AddPanicImpulse(PanicBoost);
	}
}

ABBInteractableActor* ABBRatPawn::FindNearestInteractable() const
{
	if (!GetWorld())
	{
		return nullptr;
	}
	const FVector Loc = GetActorLocation();
	ABBInteractableActor* Best = nullptr;
	float BestDistSq = FLT_MAX;

	for (TActorIterator<ABBInteractableActor> It(GetWorld()); It; ++It)
	{
		ABBInteractableActor* Candidate = *It;
		if (!Candidate || !Candidate->bEnabled || Candidate->IsCrumb())
		{
			continue;
		}
		const float DistSq = FVector::DistSquared(Loc, Candidate->GetActorLocation());
		if (DistSq <= FMath::Square(Candidate->InteractRadius) && DistSq < BestDistSq)
		{
			BestDistSq = DistSq;
			Best = Candidate;
		}
	}
	return Best;
}

void ABBRatPawn::SyncGameplayTags()
{
	ActiveTags.Reset();
	const UBBRatMovementComponent* Move = GetRatMovement();
	const bool bHasRelic = CarryComp && CarryComp->IsCarryingPopsRelic();
	const bool bHasAny = CarryComp && CarryComp->IsCarryingAnyItem();

	if (bHasRelic) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.CarryingRelic"))); }
	if (bHasAny && !bHasRelic) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.CarryingFood"))); }
	if (CarryComp && CarryComp->CarryMode == ERatCarryMode::BimanualPawHold) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.BimanualHold"))); }
	if (Move && Move->bIsFlattened) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.Flattened"))); }
	if (SensoryComp && SensoryComp->bWantsScentFocus) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.InScentFocus"))); }
	if (bIsUprightBoxing) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.UprightGuard"))); }
	if (StunTimer > 0.0f) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.Stunned"))); }
	if (Move && Move->Hydration < 0.35f) { ActiveTags.AddTag(BBTags::SafeTag(TEXT("State.ExhaustedLimp"))); }

	if (!bHasAny)
	{
		ActiveTags.AddTag(BBTags::SafeTag(TEXT("Ability.Gnaw")));
		ActiveTags.AddTag(BBTags::SafeTag(TEXT("Ability.ClimbVertical")));
	}
	ActiveTags.AddTag(BBTags::SafeTag(TEXT("Ability.Sprint")));
}

void ABBRatPawn::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (StunTimer > 0.0f)
	{
		StunTimer = FMath::Max(0.0f, StunTimer - DeltaTime);
	}
	if (DrinkTimer > 0.0f)
	{
		DrinkTimer = FMath::Max(0.0f, DrinkTimer - DeltaTime);
		if (DrinkTimer <= 0.0f) { bIsDrinking = false; }
	}
	if (ActionAnimTimer > 0.0f)
	{
		ActionAnimTimer = FMath::Max(0.0f, ActionAnimTimer - DeltaTime);
		if (ActionAnimTimer <= 0.0f)
		{
			bIsLungeBiting = false;
			bIsSidleShoving = false;
		}
	}

	UBBRatMovementComponent* Move = GetRatMovement();
	if (Move)
	{
		Move->bIsCarryingRelic = CarryComp && CarryComp->IsCarryingPopsRelic();
		Move->bIsBimanualHold = CarryComp && CarryComp->CarryMode == ERatCarryMode::BimanualPawHold;
		Move->bIsStunned = StunTimer > 0.0f;
	}

	SyncGameplayTags();

	const float SpeedCm = GetVelocity().Size2D() / BBTags::StageScale;
	const float SpeedAlpha = FMath::Clamp(SpeedCm / 130.0f, 0.0f, 1.0f);
	const bool bFlat = Move ? Move->bIsFlattened : false;
	const bool bRelic = Move ? Move->bIsCarryingRelic : false;
	const float ScentAlpha = SensoryComp ? SensoryComp->ScentFocusAlpha : 0.0f;
	const float Panic = SensoryComp ? SensoryComp->PanicLevel : 0.0f;
	const float Hyd = Move ? Move->Hydration : 1.0f;
	const float Therm = SensoryComp ? SensoryComp->ThermalComfortAlpha : 0.0f;

	if (MacroCamera)
	{
		MacroCamera->UpdateCameraState(bFlat, bRelic, ScentAlpha, Panic, Hyd, Therm);
	}
	if (TactileComp)
	{
		const float Squeeze = MacroCamera ? MacroCamera->Whiskers.SqueezePressure : 0.0f;
		TactileComp->SetContinuousState(bRelic, Squeeze, SpeedAlpha, Panic);
	}

	UpdateAnimationDriver(DeltaTime);
	UpdateDiegeticHint();

	// Surface-aware micro-foley: wood shavings inside breeder bin vs wet concrete/pavement outside!
	const FVector Loc = GetActorLocation();
	const bool bInsideBreederBin = (Loc.X > -220.0f && Loc.X < 220.0f && Loc.Y > -160.0f && Loc.Y < 160.0f && Loc.Z > 400.0f);
	if (Move && Move->IsMovingOnGround() && SpeedCm > 3.0f)
	{
		FootstepSoundTimer -= DeltaTime;
		if (FootstepSoundTimer <= 0.0f)
		{
			FootstepSoundTimer = FMath::Lerp(0.32f, 0.11f, SpeedAlpha);
			USoundBase* StepSnd = (bInsideBreederBin && SfxShavingsRustle) ? SfxShavingsRustle.Get() : SfxScurry.Get();
			if (StepSnd)
			{
				UGameplayStatics::PlaySoundAtLocation(this, StepSnd, Loc, FMath::Lerp(0.35f, 0.72f, SpeedAlpha), FMath::FRandRange(0.88f, 1.16f));
			}
		}
	}

	if (Move && Move->bIsClimbing && GetVelocity().Size() / BBTags::StageScale > 4.0f)
	{
		FootstepSoundTimer -= DeltaTime;
		if (FootstepSoundTimer <= 0.0f)
		{
			FootstepSoundTimer = 0.19f;
			if (SfxClaw) { UGameplayStatics::PlaySoundAtLocation(this, SfxClaw, Loc, 0.5f, FMath::FRandRange(0.85f, 1.2f)); }
		}
	}

	// Organic ambient rat life: soft whisker sniffs and occasional quiet sibling chirps
	IdleLifeTimer -= DeltaTime;
	if (IdleLifeTimer <= 0.0f)
	{
		IdleLifeTimer = FMath::FRandRange(3.6f, 6.8f);
		if (bInsideBreederBin && SfxRatChirp && FMath::FRand() < 0.55f)
		{
			UGameplayStatics::PlaySoundAtLocation(this, SfxRatChirp, Loc + FVector(-40.0f, -30.0f, 0.0f), 0.38f, FMath::FRandRange(0.92f, 1.12f));
		}
		else if (SfxSniff && SpeedCm < 12.0f)
		{
			UGameplayStatics::PlaySoundAtLocation(this, SfxSniff, Loc, 0.34f, FMath::FRandRange(0.95f, 1.10f));
		}
	}

	// Active rhythmic sniffing while Scent Focus is held
	if (SensoryComp && SensoryComp->bWantsScentFocus)
	{
		SniffSoundTimer -= DeltaTime;
		if (SniffSoundTimer <= 0.0f)
		{
			SniffSoundTimer = 0.78f;
			if (SfxSniff)
			{
				UGameplayStatics::PlaySoundAtLocation(this, SfxSniff, Loc, 0.62f, FMath::FRandRange(0.94f, 1.08f));
			}
		}
	}
}

void ABBRatPawn::UpdateAnimationDriver(float DeltaTime)
{
	USkeletalMeshComponent* Skel = GetMesh();
	UBBRatMovementComponent* Move = GetRatMovement();
	if (!Skel || !Move)
	{
		return;
	}

	constexpr float RS = BBTags::StageScale;
	const float CapHalfH = GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight();

	// Tight gaps: the belly-crawl pose does the work. Any remainder is mostly hidden by letting the belly sink into the
	// floor contact, so the head and back keep their real shape. 5.6 cm = back height of the Flatten clips.
	float Excess = 0.0f;
	if (Move->bIsFlattened) { Excess = FMath::Clamp(5.6f - (Move->FlattenCeiling / RS - 0.3f), 0.0f, 2.2f); }
	SqueezeExcess = FMath::FInterpTo(SqueezeExcess, Excess, DeltaTime, Excess > SqueezeExcess ? 16.0f : 6.0f);
	const float NewZ = 1.0f - 0.16f * FMath::Clamp(SqueezeExcess / 1.6f, 0.0f, 1.0f);
	const float Sink = FMath::Max(0.0f, SqueezeExcess - 5.6f * (1.0f - NewZ));
	Skel->SetRelativeScale3D(FVector(1.0f + (1.0f - NewZ) * 0.4f, 1.0f + (1.0f - NewZ) * 0.5f, NewZ));

	const bool bOnWall = Move->bIsClimbing && !Move->bIsMantling;
	FQuat TargetRel;
	FVector TargetLoc(0.0f, 0.0f, -CapHalfH - Sink * RS);
	if (bOnWall)
	{
		// Belly to the wall, nose pointing where we climb (up when still)
		const FVector N = Move->GetClimbNormal();
		const FVector V = GetVelocity();
		if (V.Size() > 4.0f * RS) { ClimbHeading = FMath::VInterpTo(ClimbHeading, V.GetSafeNormal(), DeltaTime, 7.0f); }
		const FVector H = FVector::VectorPlaneProject(ClimbHeading, N).GetSafeNormal(0.01f, Move->GetClimbUp());
		const FQuat World = FRotationMatrix::MakeFromXZ(H, N).ToQuat();
		TargetRel = GetActorQuat().Inverse() * World;
		TargetLoc = GetActorQuat().UnrotateVector(-N * (Move->ClimbWallDistance - 0.2f * RS));
	}
	else
	{
		ClimbHeading = FVector::UpVector;
		TargetRel = FRotator(FMath::Clamp(Move->GroundSlopePitchDeg, -30.0f, 30.0f), 0.0f, bIsSidleShoving ? 22.0f : 0.0f).Quaternion();
	}
	WallBlend = FMath::FInterpTo(WallBlend, bOnWall ? 1.0f : 0.0f, DeltaTime, 9.0f);
	const bool bBlending = WallBlend > 0.02f;
	Skel->SetRelativeRotation(FQuat::Slerp(Skel->GetRelativeRotation().Quaternion(), TargetRel, FMath::Clamp(DeltaTime * 12.0f, 0.0f, 1.0f)));
	Skel->SetRelativeLocation(bBlending ? FMath::VInterpTo(Skel->GetRelativeLocation(), TargetLoc, DeltaTime, 14.0f) : TargetLoc);

	// When a wall pushes the camera into the body mid-squeeze, drop to a brief snout view instead of showing fur interior
	if (MacroCamera && MacroCamera->CineCamera && MacroCamera->SpringArm)
	{
		const float CamDist = FVector::Dist(MacroCamera->CineCamera->GetComponentLocation(), GetActorLocation());
		Skel->SetOwnerNoSee(CamDist < 11.0f * BBTags::StageScale);
	}

	// Choose biomechanical animation clip
	FName Desired = FName("Idle");
	float Rate = 1.0f;

	if (bIsCurledResting)
	{
		Desired = FName("CurlRest");
	}
	else if (bIsDrinking)
	{
		Desired = FName("Drink");
	}
	else if (bIsLungeBiting)
	{
		Desired = FName("LungeBite");
	}
	else if (GnawComp && GnawComp->bIsGnawing)
	{
		Desired = FName("Gnaw");
		Rate = 1.15f;
	}
	else if (bIsUprightBoxing || (CarryComp && CarryComp->CarryMode == ERatCarryMode::BimanualPawHold))
	{
		Desired = FName("BoxGuard");
	}
	else if (Move->bIsClimbing || Move->bIsMantling)
	{
		const float ClimbCm = GetVelocity().Size() / BBTags::StageScale;
		const bool bMovingOnWall = Move->bIsMantling || ClimbCm > 3.0f;
		Desired = bMovingOnWall ? FName("Climb") : FName("ClimbIdle");
		Rate = bMovingOnWall ? (Move->bIsMantling ? 1.7f : FMath::Clamp(ClimbCm / 22.0f, 0.6f, 1.9f)) : 1.0f;
	}
	else if (Move->IsFalling())
	{
		Desired = FName("Jump");
	}
	else if (Move->bIsFlattened)
	{
		Desired = (Move->CurrentGait == ERatGaitTier::Idle) ? FName("FlattenIdle") : FName("FlattenCrawl");
		Rate = FMath::Clamp((GetVelocity().Size2D() / BBTags::StageScale) / 22.0f, 0.7f, 1.5f);
	}
	else if (SensoryComp && SensoryComp->bWantsScentFocus && Move->CurrentGait == ERatGaitTier::Idle)
	{
		Desired = FName("Sniff");
	}
	else
	{
		switch (Move->CurrentGait)
		{
		case ERatGaitTier::Idle:
			Desired = FName("Idle");
			break;
		case ERatGaitTier::Creep:
		case ERatGaitTier::Walk:
			Desired = FName("Walk");
			Rate = FMath::Clamp((GetVelocity().Size2D() / BBTags::StageScale) / 30.0f, 0.55f, 1.45f);
			break;
		case ERatGaitTier::Trot:
			Desired = FName("Trot");
			Rate = FMath::Clamp((GetVelocity().Size2D() / BBTags::StageScale) / 68.0f, 0.75f, 1.4f);
			break;
		case ERatGaitTier::Gallop:
			Desired = FName("Gallop");
			Rate = FMath::Clamp((GetVelocity().Size2D() / BBTags::StageScale) / 110.0f, 0.85f, 1.35f);
			break;
		case ERatGaitTier::FullBound:
			Desired = FName("Bound");
			Rate = FMath::Clamp((GetVelocity().Size2D() / BBTags::StageScale) / 150.0f, 0.9f, 1.3f);
			break;
		}
	}

	PlayClipIfChanged(Desired, true, Rate);
	Skel->SetPlayRate(Rate);
}

void ABBRatPawn::PlayClipIfChanged(FName ClipKey, bool bLooping, float PlayRate)
{
	if (ActiveClipKey == ClipKey)
	{
		return;
	}
	if (TObjectPtr<UAnimSequence>* Found = AnimClips.Find(ClipKey))
	{
		if (UAnimSequence* Seq = Found->Get())
		{
			GetMesh()->PlayAnimation(Seq, bLooping);
			GetMesh()->SetPlayRate(PlayRate);
			ActiveClipKey = ClipKey;
		}
	}
}

void ABBRatPawn::UpdateDiegeticHint()
{
	CurrentDiegeticHint.Reset();
	PromptActor = nullptr;
	PromptProgress = -1.0f;
	auto Prompt = [this](AActor* A, const TCHAR* Key, const TCHAR* Pad, const FString& Text) { PromptActor = A; PromptKeyboard = Key; PromptPad = Pad; PromptText = Text; };

	if (const UBBRatMovementComponent* ClimbMove = GetRatMovement())
	{
		FHitResult Wall;
		if (ClimbMove->bIsClimbing) { CurrentDiegeticHint = TEXT("W A S D  Climb        SPACE  Leap off        C  Let go"); return; }
		if (ClimbMove->IsMovingOnGround() && ClimbMove->FindClimbSurface(Wall)) { CurrentDiegeticHint = TEXT("SPACE  Climb"); }
	}
	if (StunTimer > 0.0f) { return; }

	const bool bHolding = CarryComp && CarryComp->IsCarryingAnyItem();
	if (bHolding && CurrentDiegeticHint.IsEmpty()) { CurrentDiegeticHint = TEXT("Q  Drop"); }
	if (CarryComp && !bHolding)
	{
		if (ABBRelicActor* Relic = CarryComp->FindNearestCarryable()) { Prompt(Relic, TEXT("E"), TEXT("RT"), FString::Printf(TEXT("Grab %s"), *Relic->ItemDisplayName)); return; }
	}
	if (GnawComp && !bHolding)
	{
		if (ABBGnawableActor* Gnaw = GnawComp->FindNearestGnawable())
		{
			Prompt(Gnaw, TEXT("E"), TEXT("RT"), TEXT("Hold to gnaw"));
			PromptProgress = Gnaw->GetProgressAlpha();
			return;
		}
	}
	if (ABBInteractableActor* Inter = FindNearestInteractable()) { Prompt(Inter, TEXT("F"), TEXT("X"), Inter->ActionLabel); }
}
