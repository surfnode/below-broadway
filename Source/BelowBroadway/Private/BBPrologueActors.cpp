#include "BBPrologueActors.h"
#include "BBRatPawn.h"
#include "BBTypes.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SphereComponent.h"
#include "Components/BoxComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "Animation/AnimSequence.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

namespace
{
	constexpr float S = BBTags::StageScale;
}

ABBInteractableActor::ABBInteractableActor()
{
	PrimaryActorTick.bCanEverTick = true;

	VisualMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("VisualMesh"));
	VisualMesh->SetMobility(EComponentMobility::Movable);
	RootComponent = VisualMesh;

	TriggerSphere = CreateDefaultSubobject<USphereComponent>(TEXT("TriggerSphere"));
	TriggerSphere->SetupAttachment(VisualMesh);
	TriggerSphere->InitSphereRadius(24.0f * S);
	TriggerSphere->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	TriggerSphere->SetCollisionResponseToAllChannels(ECR_Ignore);
	TriggerSphere->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);

	Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));
	Glow->SetupAttachment(VisualMesh);
	Glow->SetRelativeLocation(FVector(0.0f, 0.0f, 5.0f * S));
	Glow->SetIntensityUnits(ELightUnits::Candelas);
	Glow->SetIntensity(0.0f);
	Glow->SetLightColor(FLinearColor(1.0f, 0.70f, 0.30f));
	Glow->SetAttenuationRadius(34.0f * S);
	Glow->SetCastShadows(false);
	Glow->SetVolumetricScatteringIntensity(0.0f);
}

void ABBInteractableActor::BeginPlay()
{
	Super::BeginPlay();
	VisualMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (bSnapToSurface)
	{
		FHitResult Hit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(CrumbSnap), false, this);
		const FVector L = GetActorLocation();
		if (GetWorld()->LineTraceSingleByChannel(Hit, L, L - FVector(0.0f, 0.0f, 160.0f * S), ECC_WorldStatic, Params))
		{
			SetActorLocation(Hit.ImpactPoint + FVector(0.0f, 0.0f, 0.25f * S));
		}
	}
}

void ABBInteractableActor::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const float T = GetWorld()->GetTimeSeconds();
	const float Pulse = 0.5f + 0.5f * FMath::Sin(T * 3.0f);
	Glow->SetIntensity(bEnabled && !IsHidden() ? (IsCrumb() ? 1.2f : 2.4f) * (0.45f + 0.55f * Pulse) : 0.0f);
}

void ABBInteractableActor::SetAvailable(bool bAvailable)
{
	bEnabled = bAvailable;
	bUsed = false;
	SetActorHiddenInGame(false);
}

void ABBInteractableActor::TriggerInteract(ABBRatPawn* Rat)
{
	if (!bEnabled || !Rat) { return; }
	bUsed = true;
	if (bSingleUse) { bEnabled = false; }
	OnInteractTriggered.Broadcast(this, Rat);
}

ABBZoneTriggerActor::ABBZoneTriggerActor()
{
	PrimaryActorTick.bCanEverTick = false;

	TriggerBox = CreateDefaultSubobject<UBoxComponent>(TEXT("TriggerBox"));
	RootComponent = TriggerBox;
	TriggerBox->InitBoxExtent(FVector(20.0f * S, 20.0f * S, 15.0f * S));
	TriggerBox->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	TriggerBox->SetCollisionResponseToAllChannels(ECR_Ignore);
	TriggerBox->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
}

void ABBZoneTriggerActor::BeginPlay()
{
	Super::BeginPlay();
	if (TriggerBox)
	{
		TriggerBox->OnComponentBeginOverlap.AddDynamic(this, &ABBZoneTriggerActor::HandleOverlap);
	}
}

void ABBZoneTriggerActor::HandleOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (bTriggerOnce && bTriggered) { return; }
	if (ABBRatPawn* Rat = Cast<ABBRatPawn>(OtherActor))
	{
		bTriggered = true;
		OnZoneEntered.Broadcast(ZoneId, Rat);
	}
}

ABBCagedRatActor::ABBCagedRatActor()
{
	PrimaryActorTick.bCanEverTick = false;

	RatMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("RatMesh"));
	RootComponent = RatMesh;
	RatMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	RatMesh->SetBoundsScale(1.4f);
	RatMesh->SetCastShadow(false);

	// Keeps the player's spring-arm camera from ending up inside a sleeping sibling
	USphereComponent* CameraBlocker = CreateDefaultSubobject<USphereComponent>(TEXT("CameraBlocker"));
	CameraBlocker->SetupAttachment(RatMesh);
	CameraBlocker->InitSphereRadius(7.0f * S);
	CameraBlocker->SetRelativeLocation(FVector(0.0f, 0.0f, 3.0f * S));
	CameraBlocker->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	CameraBlocker->SetCollisionResponseToAllChannels(ECR_Ignore);
	CameraBlocker->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
}

void ABBCagedRatActor::BeginPlay()
{
	Super::BeginPlay();
	// Dedicated lightweight huddled sleeping sibling rat mesh + tucked sleep breathing loop!
	if (USkeletalMesh* Mesh = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Mesh/RatSibling/RatSibling/SkeletalMeshes/RatSibling.RatSibling")))
	{
		RatMesh->SetSkeletalMesh(Mesh);
	}
	if (UAnimSequence* SleepSeq = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/Mesh/RatSibling/RatSibling/SkeletalMeshes/RatSibling_Anim.RatSibling_Anim")))
	{
		RatMesh->PlayAnimation(SleepSeq, true);
		RatMesh->SetPosition(FMath::Fmod(PhaseOffset, 2.4f));
		RatMesh->SetPlayRate(FMath::FRandRange(0.84f, 1.14f));
	}
}

ABBHumanBootActor::ABBHumanBootActor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;	// read the feet and hand after the pose is final

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;

	Body = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(Root);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	Body->SetBoundsScale(2.0f);

	for (int32 i = 0; i < 2; ++i)
	{
		FootBlocker[i] = CreateDefaultSubobject<USphereComponent>(i == 0 ? TEXT("FootBlockerL") : TEXT("FootBlockerR"));
		FootBlocker[i]->SetupAttachment(Root);
		FootBlocker[i]->InitSphereRadius(7.0f * S);
		FootBlocker[i]->SetCollisionObjectType(ECC_WorldDynamic);
		FootBlocker[i]->SetCollisionResponseToAllChannels(ECR_Ignore);
		FootBlocker[i]->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
		FootBlocker[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}

	FlashlightCone = CreateDefaultSubobject<USpotLightComponent>(TEXT("FlashlightCone"));
	FlashlightCone->SetupAttachment(Root);
	FlashlightCone->SetRelativeLocation(FVector(18.0f * S, 14.0f * S, 98.0f * S));
	FlashlightCone->SetRelativeRotation(FRotator(-28.0f, 0.0f, 0.0f));
	FlashlightCone->SetIntensityUnits(ELightUnits::Candelas);
	FlashlightCone->SetIntensity(680.0f);
	FlashlightCone->SetLightColor(FLinearColor(0.88f, 0.94f, 1.0f));
	FlashlightCone->SetOuterConeAngle(16.0f);
	FlashlightCone->SetInnerConeAngle(6.0f);
	FlashlightCone->SetAttenuationRadius(900.0f * S);
	FlashlightCone->SetVolumetricScatteringIntensity(8.5f);
	FlashlightCone->SetVisibility(false);
}

void ABBHumanBootActor::BeginPlay()
{
	Super::BeginPlay();

	const FString Dir = FString::Printf(TEXT("/Game/Mesh/%s/%s/SkeletalMeshes/%s"), *HumanName, *HumanName, *HumanName);
	auto LoadAnim = [&](const TCHAR* Clip) -> UAnimSequence*
	{
		for (const TCHAR* Sep : { TEXT(""), TEXT("_") })
		{
			const FString Path = FString::Printf(TEXT("%s%s%s.%s%s%s"), *Dir, Sep, Clip, *HumanName, Sep, Clip);
			if (UAnimSequence* Seq = LoadObject<UAnimSequence>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { return Seq; }
		}
		UE_LOG(LogTemp, Error, TEXT("Missing human animation %s %s"), *HumanName, Clip);
		return nullptr;
	};
	if (USkeletalMesh* Mesh = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("%s.%s"), *Dir, *HumanName))) { Body->SetSkeletalMesh(Mesh); }
	PerformAnim = LoadAnim(TEXT("Perform"));
	IdleAnim = LoadAnim(TEXT("Idle"));
	ResetPerformance();
}

void ABBHumanBootActor::StartPerformance()
{
	if (!PerformAnim) { return; }
	bIsPerforming = true;
	Elapsed = 0.0f;
	SetActorHiddenInGame(false);
	Body->PlayAnimation(PerformAnim, false);
	FlashlightCone->SetVisibility(bEnableFlashlight);
	for (int32 i = 0; i < 2; ++i) { LastFoot[i] = FVector::ZeroVector; bFootMoving[i] = false; }
}

void ABBHumanBootActor::ResetPerformance()
{
	bIsPerforming = false;
	SetActorHiddenInGame(!bIdleBeforePerformance);
	FlashlightCone->SetVisibility(false);
	for (USphereComponent* Block : FootBlocker) { if (Block) { Block->SetCollisionEnabled(ECollisionEnabled::NoCollision); } }
	if (bIdleBeforePerformance && IdleAnim) { Body->PlayAnimation(IdleAnim, true); }
	else { Body->Stop(); }
}

void ABBHumanBootActor::UpdateFoot(int32 Index, float DeltaTime)
{
	const FVector Foot = Body->GetSocketLocation(Index == 0 ? FName("toeL") : FName("toeR"));
	const float Speed = LastFoot[Index].IsZero() ? 0.0f : FVector::Dist2D(Foot, LastFoot[Index]) / FMath::Max(DeltaTime, 0.001f) / S;	// cm/s
	LastFoot[Index] = Foot;

	ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	const float Dist = Rat ? FVector::Dist(Foot, Rat->GetActorLocation()) : MAX_flt;

	// A planted boot is solid. Never switch it on around the rat: it would be shoved through the floor.
	USphereComponent* Block = FootBlocker[Index];
	Block->SetWorldLocation(Foot + FVector(0.0f, 0.0f, 3.0f * S));
	const bool bPlanted = Speed < 14.0f;
	if (!bPlanted) { Block->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
	else if (Dist > 16.0f * S) { Block->SetCollisionEnabled(ECollisionEnabled::QueryOnly); }

	if (Speed > 70.0f) { bFootMoving[Index] = true; }
	else if (bFootMoving[Index] && Speed < 25.0f)
	{
		bFootMoving[Index] = false;
		const float MaxDist = 550.0f * S;
		if (Rat && Dist < MaxDist)
		{
			const float Atten = FMath::Clamp(1.0f - (Dist / MaxDist), 0.1f, 1.0f);
			Rat->ApplyVibrationImpulse(Atten * 0.75f, Atten * 0.25f, Atten * 0.50f, Atten * 0.14f);
			if (USoundBase* StepSfx = LoadObject<USoundBase>(nullptr, *StepSoundPath))
			{
				UGameplayStatics::PlaySoundAtLocation(this, StepSfx, Foot, Atten * 0.95f);
			}
		}
	}
}

void ABBHumanBootActor::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (IsHidden() || !Body->GetSkeletalMeshAsset()) { return; }

	UpdateFoot(0, DeltaTime);
	UpdateFoot(1, DeltaTime);
	Elapsed += DeltaTime;

	if (bEnableFlashlight && FlashlightCone->IsVisible())
	{
		// The torch is gripped in the right fist. The pool of light searches the ground: a steady figure the player can learn. Every 7 s it starts at his toes, runs out to one side and back, then the other side
		const FVector Fwd = GetActorForwardVector().RotateAngleAxis(180.0f, FVector::UpVector);
		const FVector Hand = Body->GetSocketLocation(FName("handR"));
		const float Reach = (110.0f - 70.0f * FMath::Cos(Elapsed * 0.9f)) * S;
		const float Yaw = FMath::DegreesToRadians(30.0f * FMath::Sin(Elapsed * 0.45f) - 7.0f);
		const FVector Side = FVector::CrossProduct(FVector::UpVector, Fwd);
		FVector Spot = Body->GetSocketLocation(FName("pelvis")) + (Fwd * FMath::Cos(Yaw) + Side * FMath::Sin(Yaw)) * Reach;
		Spot.Z = GetActorLocation().Z;
		const FRotator Aim = (Spot - Hand).Rotation();
		FlashlightCone->SetWorldLocationAndRotation(Hand + Aim.Vector() * (17.0f * S), Aim);
	}

	if (bIsPerforming && PerformAnim && Elapsed >= PerformAnim->GetPlayLength())
	{
		bIsPerforming = false;
		if (IdleAnim) { Body->PlayAnimation(IdleAnim, true); }
	}
}

float ABBHumanBootActor::GetBeamExposure(const ABBRatPawn* Rat) const
{
	if (!Rat || IsHidden() || !bEnableFlashlight || !FlashlightCone->IsVisible()) { return 0.0f; }
	const FVector From = FlashlightCone->GetComponentLocation();
	const FVector To = Rat->GetActorLocation() - From;
	if (To.Size() > 420.0f * S) { return 0.0f; }
	const float Off = FMath::RadiansToDegrees(FMath::Acos(FVector::DotProduct(To.GetSafeNormal(), FlashlightCone->GetForwardVector())));
	const float Lit = 1.0f - FMath::SmoothStep(FlashlightCone->InnerConeAngle, FlashlightCone->OuterConeAngle, Off);
	if (Lit <= 0.0f) { return 0.0f; }
	FCollisionQueryParams Params(SCENE_QUERY_STAT(TorchSight), false, this);
	Params.AddIgnoredActor(Rat);
	FHitResult Hit;
	return GetWorld()->LineTraceSingleByChannel(Hit, From, Rat->GetActorLocation(), ECC_WorldStatic, Params) ? 0.0f : Lit;
}
