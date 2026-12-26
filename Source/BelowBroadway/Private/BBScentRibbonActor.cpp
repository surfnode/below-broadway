#include "BBScentRibbonActor.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

ABBScentRibbonActor::ABBScentRibbonActor()
{
	PrimaryActorTick.bCanEverTick = true;

	RibbonMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RibbonMesh"));
	RootComponent = RibbonMesh;
	RibbonMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	RibbonMesh->SetCastShadow(false);
}

void ABBScentRibbonActor::BeginPlay()
{
	Super::BeginPlay();
	InitialLocation = GetActorLocation();
	if (RibbonMesh && RibbonMesh->GetMaterial(0))
	{
		DynamicMat = RibbonMesh->CreateAndSetMaterialInstanceDynamic(0);
		ApplyScentColor();
	}
	SetScentActive(bActive);
}

void ABBScentRibbonActor::ApplyScentColor()
{
	if (!DynamicMat)
	{
		return;
	}
	FLinearColor Col(1.0f, 0.42f, 0.07f, 1.0f); // Amber
	switch (ScentType)
	{
	case EScentType::CoolAir:
		Col = FLinearColor(0.86f, 0.90f, 0.78f, 1.0f); // Crisp white-gold night air
		break;
	case EScentType::Violet:
		Col = FLinearColor(0.55f, 0.14f, 0.62f, 1.0f); // Poison / bleach
		break;
	case EScentType::Rust:
		Col = FLinearColor(0.85f, 0.16f, 0.08f, 1.0f); // Predator / Colony warning
		break;
	case EScentType::PaleBlue:
		Col = FLinearColor(0.55f, 0.68f, 0.78f, 1.0f); // CO / gas
		break;
	default:
		break;
	}
	DynamicMat->SetVectorParameterValue(FName("ScentColor"), Col);
	DynamicMat->SetScalarParameterValue(FName("Intensity"), BaseOpacity);
}

void ABBScentRibbonActor::SetScentActive(bool bNewActive)
{
	bActive = bNewActive;
	if (RibbonMesh)
	{
		RibbonMesh->SetVisibility(bActive);
	}
}

void ABBScentRibbonActor::SetScentFocusVisibility(float FocusAlpha, float ProximityAlpha)
{
	if (!bActive)
	{
		return;
	}
	const float Target = FMath::Lerp(BaseOpacity * ProximityAlpha, FocusOpacity * FMath::Max(0.25f, ProximityAlpha), FocusAlpha);
	CurrentIntensity = FMath::Clamp(Target, 0.0f, 1.2f);
	if (DynamicMat)
	{
		DynamicMat->SetScalarParameterValue(FName("Intensity"), CurrentIntensity);
	}
	if (RibbonMesh)
	{
		RibbonMesh->SetVisibility(CurrentIntensity > 0.02f);
	}
}

void ABBScentRibbonActor::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (!bActive)
	{
		return;
	}
	DriftTime += DeltaTime;
	// Subtle low air-current drift hugging floor level
	const FVector Drift(0.0f, FMath::Sin(DriftTime * 1.3f) * 0.45f, FMath::Sin(DriftTime * 0.9f) * 0.35f);
	SetActorLocation(InitialLocation + Drift);
}
