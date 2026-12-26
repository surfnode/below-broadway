#include "BBRelicActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SphereComponent.h"

ABBRelicActor::ABBRelicActor()
{
	PrimaryActorTick.bCanEverTick = true;

	RelicMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RelicMesh"));
	RootComponent = RelicMesh;
	RelicMesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	RelicMesh->SetCollisionResponseToAllChannels(ECR_Ignore);
	RelicMesh->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);

	PickupSphere = CreateDefaultSubobject<USphereComponent>(TEXT("PickupSphere"));
	PickupSphere->SetupAttachment(RelicMesh);
	PickupSphere->InitSphereRadius(70.0f);
	PickupSphere->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	PickupSphere->SetCollisionResponseToAllChannels(ECR_Ignore);
	PickupSphere->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);

	// Subtle warm golden-amber scent/glint beacon when resting on the ground
	AmberBeaconLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("AmberBeaconLight"));
	AmberBeaconLight->SetupAttachment(RelicMesh);
	AmberBeaconLight->SetRelativeLocation(FVector(0.0f, 0.0f, 10.0f));
	AmberBeaconLight->SetLightColor(FLinearColor(1.0f, 0.62f, 0.16f));
	AmberBeaconLight->SetIntensityUnits(ELightUnits::Candelas);
	AmberBeaconLight->SetIntensity(4.5f);
	AmberBeaconLight->SetAttenuationRadius(180.0f);
	AmberBeaconLight->SetCastShadows(false);
}

void ABBRelicActor::BeginPlay()
{
	Super::BeginPlay();
	if (AmberBeaconLight)
	{
		AmberBeaconLight->SetVisibility(!bIsHeld);
	}
}

void ABBRelicActor::SetHeldState(bool bNewHeld)
{
	bIsHeld = bNewHeld;
	bSkittering = false;
	if (RelicMesh)
	{
		RelicMesh->SetSimulatePhysics(false);
		RelicMesh->SetCollisionEnabled(bIsHeld ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryOnly);
	}
	if (AmberBeaconLight)
	{
		AmberBeaconLight->SetVisibility(!bIsHeld);
	}
}

void ABBRelicActor::TriggerSkitterAcrossFloor(const FVector& StartLoc, const FVector& EndLoc, float Duration)
{
	SetHeldState(false);
	SetActorHiddenInGame(false);
	SetActorLocation(StartLoc);
	SkitterStart = StartLoc;
	SkitterEnd = EndLoc;
	SkitterDuration = FMath::Max(0.2f, Duration);
	SkitterElapsed = 0.0f;
	bSkittering = true;
}

void ABBRelicActor::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (bSkittering)
	{
		SkitterElapsed += DeltaTime;
		const float Alpha = FMath::Clamp(SkitterElapsed / SkitterDuration, 0.0f, 1.0f);
		// Ease-out deceleration slide with tiny metallic bounces on terrazzo
		const float Eased = 1.0f - FMath::Pow(1.0f - Alpha, 2.4f);
		FVector Pos = FMath::Lerp(SkitterStart, SkitterEnd, Eased);
		const float Bounce = FMath::Abs(FMath::Sin(Alpha * PI * 4.0f)) * (1.0f - Alpha) * 7.0f;
		Pos.Z += Bounce;
		SetActorLocation(Pos);
		AddActorLocalRotation(FRotator(0.0f, 420.0f * (1.0f - Alpha) * DeltaTime, 0.0f));
		if (Alpha >= 1.0f)
		{
			bSkittering = false;
			SetActorLocation(SkitterEnd);
		}
	}

	if (!bIsHeld && AmberBeaconLight && !IsHidden())
	{
		BeaconPulseTime += DeltaTime;
		const float Pulse = 3.5f + 2.2f * (0.5f + 0.5f * FMath::Sin(BeaconPulseTime * 2.4f));
		AmberBeaconLight->SetIntensity(bIsPopsRelic ? Pulse : Pulse * 0.55f);
	}
}
