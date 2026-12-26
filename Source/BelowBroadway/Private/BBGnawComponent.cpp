#include "BBGnawComponent.h"
#include "BBGnawableActor.h"
#include "EngineUtils.h"
#include "Engine/World.h"

UBBGnawComponent::UBBGnawComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBBGnawComponent::SetGnawHeld(bool bHeld, bool bCanGnaw)
{
	bWantsGnaw = bHeld;
	bAllowedToGnaw = bCanGnaw;
	if (!bWantsGnaw || !bAllowedToGnaw)
	{
		bIsGnawing = false;
		ActiveTarget = nullptr;
	}
}

ABBGnawableActor* UBBGnawComponent::FindNearestGnawable() const
{
	AActor* Owner = GetOwner();
	if (!Owner || !GetWorld())
	{
		return nullptr;
	}
	const FVector Loc = Owner->GetActorLocation();
	ABBGnawableActor* Best = nullptr;
	float BestDistSq = FLT_MAX;

	for (TActorIterator<ABBGnawableActor> It(GetWorld()); It; ++It)
	{
		ABBGnawableActor* Candidate = *It;
		if (!Candidate || Candidate->bIsBroken)
		{
			continue;
		}
		const float MaxDistSq = FMath::Square(Candidate->GnawRange);
		const float DistSq = FVector::DistSquared(Loc, Candidate->GetActorLocation());
		if (DistSq <= MaxDistSq && DistSq < BestDistSq)
		{
			BestDistSq = DistSq;
			Best = Candidate;
		}
	}
	return Best;
}

void UBBGnawComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (BiteCooldown > 0.0f)
	{
		BiteCooldown -= DeltaTime;
	}

	if (!bWantsGnaw || !bAllowedToGnaw)
	{
		bIsGnawing = false;
		ActiveTarget = nullptr;
		return;
	}

	ABBGnawableActor* Target = FindNearestGnawable();
	ActiveTarget = Target;
	if (!Target)
	{
		bIsGnawing = false;
		return;
	}

	bIsGnawing = true;
	if (BiteCooldown <= 0.0f)
	{
		BiteCooldown = 1.0f / FMath::Max(1.0f, BitesPerSecond);
		const bool bBroke = Target->ApplyGnawBite(DamagePerBite);
		OnRatGnawBite.Broadcast(Target, bBroke);
		if (bBroke)
		{
			bIsGnawing = false;
			ActiveTarget = nullptr;
		}
	}
}
