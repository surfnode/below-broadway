#include "BBRelicCarryComponent.h"
#include "BBRelicActor.h"
#include "BBCampaignSubsystem.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/GameInstance.h"
#include "EngineUtils.h"
#include "Engine/World.h"

UBBRelicCarryComponent::UBBRelicCarryComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

ABBRelicActor* UBBRelicCarryComponent::FindNearestCarryable() const
{
	AActor* Owner = GetOwner();
	if (!Owner || !GetWorld())
	{
		return nullptr;
	}
	const FVector OwnerLoc = Owner->GetActorLocation();
	ABBRelicActor* Best = nullptr;
	float BestDistSq = FMath::Square(PickupRadius);

	for (TActorIterator<ABBRelicActor> It(GetWorld()); It; ++It)
	{
		ABBRelicActor* Candidate = *It;
		if (!Candidate || Candidate->bIsHeld || Candidate->IsHidden())
		{
			continue;
		}
		const float DistSq = FVector::DistSquared(OwnerLoc, Candidate->GetActorLocation());
		if (DistSq < BestDistSq)
		{
			BestDistSq = DistSq;
			Best = Candidate;
		}
	}
	return Best;
}

bool UBBRelicCarryComponent::TryPickUpNearest(USkeletalMeshComponent* RatMesh)
{
	if (HeldItem)
	{
		return false;
	}
	ABBRelicActor* Candidate = FindNearestCarryable();
	if (!Candidate)
	{
		return false;
	}

	HeldItem = Candidate;
	CarryMode = ERatCarryMode::MouthCarry;
	HeldItem->SetHeldState(true);
	AttachItemForCurrentMode(RatMesh);

	if (HeldItem->bIsPopsRelic)
	{
		if (UGameInstance* GI = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
		{
			if (UBelowBroadwayCampaignSubsystem* Sub = GI->GetSubsystem<UBelowBroadwayCampaignSubsystem>())
			{
				Sub->SetRelicState(ERelicState::InJaw);
			}
		}
	}

	OnCarryStateChanged.Broadcast(HeldItem, true);
	return true;
}

bool UBBRelicCarryComponent::DropHeldItem()
{
	if (!HeldItem)
	{
		return false;
	}

	ABBRelicActor* Dropped = HeldItem;
	HeldItem = nullptr;
	CarryMode = ERatCarryMode::None;

	Dropped->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	if (AActor* Owner = GetOwner())
	{
		constexpr float S = BBTags::StageScale;
		FVector DropLoc = Owner->GetActorLocation() + Owner->GetActorForwardVector() * (11.0f * S);
		if (GetWorld())
		{
			FHitResult Hit;
			FCollisionQueryParams Params(SCENE_QUERY_STAT(RelicDropFloor), false, Owner);
			Params.AddIgnoredActor(Dropped);
			if (GetWorld()->LineTraceSingleByChannel(Hit, DropLoc + FVector(0, 0, 8.0f * S), DropLoc - FVector(0, 0, 40.0f * S), ECC_WorldStatic, Params))
			{
				DropLoc = Hit.ImpactPoint + FVector(0.0f, 0.0f, 0.35f * S);
			}
		}
		Dropped->SetActorLocation(DropLoc);
		Dropped->SetActorRotation(FRotator(0.0f, Owner->GetActorRotation().Yaw, 0.0f));
	}
	Dropped->SetHeldState(false);

	if (Dropped->bIsPopsRelic)
	{
		if (UGameInstance* GI = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
		{
			if (UBelowBroadwayCampaignSubsystem* Sub = GI->GetSubsystem<UBelowBroadwayCampaignSubsystem>())
			{
				Sub->SetRelicState(ERelicState::DroppedInWorld);
			}
		}
	}

	OnCarryStateChanged.Broadcast(Dropped, false);
	return true;
}

void UBBRelicCarryComponent::ToggleCarryMode(USkeletalMeshComponent* RatMesh)
{
	if (!HeldItem)
	{
		return;
	}
	CarryMode = (CarryMode == ERatCarryMode::MouthCarry)
		? ERatCarryMode::BimanualPawHold
		: ERatCarryMode::MouthCarry;
	AttachItemForCurrentMode(RatMesh);
}

void UBBRelicCarryComponent::AttachItemForCurrentMode(USkeletalMeshComponent* RatMesh)
{
	if (!HeldItem || !GetOwner())
	{
		return;
	}
	constexpr float S = BBTags::StageScale;
	if (RatMesh && RatMesh->DoesSocketExist(FName("dangle")))
	{
		HeldItem->AttachToComponent(RatMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, FName("dangle"));
		if (CarryMode == ERatCarryMode::BimanualPawHold)
		{
			HeldItem->SetActorRelativeLocation(FVector(2.2f * S, 0.0f, -1.8f * S));
			HeldItem->SetActorRelativeRotation(FRotator(35.0f, 0.0f, 0.0f));
		}
		else
		{
			HeldItem->SetActorRelativeLocation(FVector(0.0f, 0.0f, -1.2f * S));
			HeldItem->SetActorRelativeRotation(FRotator(0.0f, 0.0f, 0.0f));
		}
	}
	else
	{
		HeldItem->AttachToActor(GetOwner(), FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		const FVector Offset = (CarryMode == ERatCarryMode::BimanualPawHold)
			? FVector(11.5f * S, 0.0f, -0.5f * S)
			: FVector(11.0f * S, 0.0f, -1.2f * S);
		HeldItem->SetActorRelativeLocation(Offset);
	}
}

bool UBBRelicCarryComponent::IsCarryingPopsRelic() const
{
	return HeldItem != nullptr && HeldItem->bIsPopsRelic;
}

void UBBRelicCarryComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (HeldItem && GetOwner())
	{
		SwayTime += DeltaTime;
		const float SpeedAlpha = FMath::Clamp(GetOwner()->GetVelocity().Size2D() / (100.0f * BBTags::StageScale), 0.0f, 1.0f);
		if (CarryMode == ERatCarryMode::MouthCarry)
		{
			// Damped pendulum sway on the brass ring + red shoelace while scurrying
			const float PitchSway = -SpeedAlpha * 24.0f + FMath::Sin(SwayTime * 11.0f) * SpeedAlpha * 7.0f;
			const float RollSway = FMath::Sin(SwayTime * 6.5f) * (3.0f + SpeedAlpha * 14.0f);
			HeldItem->SetActorRelativeRotation(FRotator(PitchSway, 0.0f, RollSway));
		}
		else if (CarryMode == ERatCarryMode::BimanualPawHold)
		{
			// Subtle two-paw inspection rotation (grasp paw + guide paw from rat mechanics PDF)
			const float InspectYaw = FMath::Sin(SwayTime * 2.4f) * 18.0f;
			HeldItem->SetActorRelativeRotation(FRotator(38.0f, InspectYaw, 0.0f));
		}
	}
}
