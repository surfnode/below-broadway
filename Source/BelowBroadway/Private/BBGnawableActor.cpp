#include "BBGnawableActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/BoxComponent.h"

ABBGnawableActor::ABBGnawableActor()
{
	PrimaryActorTick.bCanEverTick = false;

	BlockingVolume = CreateDefaultSubobject<UBoxComponent>(TEXT("BlockingVolume"));
	RootComponent = BlockingVolume;
	BlockingVolume->InitBoxExtent(FVector(15.0f, 25.0f, 25.0f));
	BlockingVolume->SetCollisionProfileName(TEXT("BlockAll"));

	IntactMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("IntactMesh"));
	IntactMesh->SetupAttachment(BlockingVolume);
	IntactMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

bool ABBGnawableActor::ApplyGnawBite(float Damage)
{
	if (bIsBroken)
	{
		return false;
	}
	CurrentDurability = FMath::Max(0.0f, CurrentDurability - Damage);
	const float Ratio = CurrentDurability / FMath::Max(1.0f, MaxDurability);

	// Visually chip/shrink the plastic flange as teeth wear it down
	if (IntactMesh)
	{
		const float ScaleZ = FMath::Lerp(0.25f, 1.0f, Ratio);
		IntactMesh->SetRelativeScale3D(FVector(1.0f, FMath::Lerp(0.45f, 1.0f, Ratio), ScaleZ));
	}

	OnGnawProgress.Broadcast(this, Ratio);

	if (CurrentDurability <= 0.0f)
	{
		bIsBroken = true;
		if (IntactMesh)
		{
			IntactMesh->SetVisibility(false);
		}
		if (BlockingVolume)
		{
			BlockingVolume->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		}
		OnGnawBroken.Broadcast(this);
		return true;
	}
	return false;
}

void ABBGnawableActor::ResetGnawable()
{
	bIsBroken = false;
	CurrentDurability = MaxDurability;
	if (IntactMesh)
	{
		IntactMesh->SetVisibility(true);
		IntactMesh->SetRelativeScale3D(FVector::OneVector);
	}
	if (BlockingVolume)
	{
		BlockingVolume->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	}
}

void ABBGnawableActor::Repair(float Ratio)
{
	if (bIsBroken) { return; }
	CurrentDurability = FMath::Min(MaxDurability, CurrentDurability + MaxDurability * Ratio);
	const float R = CurrentDurability / FMath::Max(1.0f, MaxDurability);
	IntactMesh->SetRelativeScale3D(FVector(1.0f, FMath::Lerp(0.45f, 1.0f, R), FMath::Lerp(0.25f, 1.0f, R)));
}
