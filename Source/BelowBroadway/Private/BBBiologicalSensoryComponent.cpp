#include "BBBiologicalSensoryComponent.h"
#include "BBScentRibbonActor.h"
#include "EngineUtils.h"
#include "Engine/World.h"

UBBBiologicalSensoryComponent::UBBBiologicalSensoryComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBBBiologicalSensoryComponent::SetScentFocusInput(float AnalogPull)
{
	TargetScentInput = FMath::Clamp(AnalogPull, 0.0f, 1.0f);
	bWantsScentFocus = TargetScentInput > 0.15f;
}

void UBBBiologicalSensoryComponent::AddPanicImpulse(float Amount)
{
	PanicLevel = FMath::Clamp(PanicLevel + Amount, 0.0f, 1.0f);
}

void UBBBiologicalSensoryComponent::SetAmbientThreatPanicFloor(float MinPanic)
{
	AmbientPanicFloor = FMath::Clamp(MinPanic, 0.0f, 1.0f);
}

void UBBBiologicalSensoryComponent::SetThermalComfortTarget(float TargetWarmth)
{
	TargetThermal = FMath::Clamp(TargetWarmth, 0.0f, 1.0f);
}

void UBBBiologicalSensoryComponent::RefreshScentCache()
{
	CachedRibbons.Reset();
	if (!GetWorld())
	{
		return;
	}
	for (TActorIterator<ABBScentRibbonActor> It(GetWorld()); It; ++It)
	{
		CachedRibbons.Add(*It);
	}
}

void UBBBiologicalSensoryComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	ScentFocusAlpha = FMath::FInterpTo(ScentFocusAlpha, TargetScentInput, DeltaTime, 6.5f);
	ThermalComfortAlpha = FMath::FInterpTo(ThermalComfortAlpha, TargetThermal, DeltaTime, 2.5f);

	// Panic decays naturally back toward ambient floor (faster when thermally comforted)
	const float DecayRate = FMath::Lerp(0.18f, 0.45f, ThermalComfortAlpha);
	if (PanicLevel > AmbientPanicFloor)
	{
		PanicLevel = FMath::Max(AmbientPanicFloor, PanicLevel - DecayRate * DeltaTime);
	}
	else
	{
		PanicLevel = FMath::FInterpTo(PanicLevel, AmbientPanicFloor, DeltaTime, 2.5f);
	}

	CacheRefreshTimer -= DeltaTime;
	if (CacheRefreshTimer <= 0.0f)
	{
		RefreshScentCache();
		CacheRefreshTimer = 2.0f;
	}

	AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}
	const FVector OwnerLoc = Owner->GetActorLocation();

	for (const TWeakObjectPtr<ABBScentRibbonActor>& WeakRibbon : CachedRibbons)
	{
		if (ABBScentRibbonActor* Ribbon = WeakRibbon.Get())
		{
			const float Dist = FVector::Dist(OwnerLoc, Ribbon->GetActorLocation());
			const float Prox = 1.0f - FMath::Clamp(Dist / FMath::Max(10.0f, Ribbon->MaxDetectDistance), 0.0f, 1.0f);
			Ribbon->SetScentFocusVisibility(ScentFocusAlpha, Prox);
		}
	}
}
