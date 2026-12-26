#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BBTypes.h"
#include "BBRelicCarryComponent.generated.h"

class ABBRelicActor;
class USkeletalMeshComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnCarryStateChanged, ABBRelicActor*, Item, bool, bPickedUp);

UCLASS(ClassGroup=(BelowBroadway), meta=(BlueprintSpawnableComponent))
class BELOWBROADWAY_API UBBRelicCarryComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBBRelicCarryComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(BlueprintReadOnly, Category = "Carry")
	TObjectPtr<ABBRelicActor> HeldItem = nullptr;

	UPROPERTY(BlueprintReadOnly, Category = "Carry")
	ERatCarryMode CarryMode = ERatCarryMode::None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Carry")
	float PickupRadius = 22.0f * BBTags::StageScale;

	UPROPERTY(BlueprintAssignable, Category = "Carry")
	FOnCarryStateChanged OnCarryStateChanged;

	UFUNCTION(BlueprintCallable, Category = "Carry")
	bool TryPickUpNearest(USkeletalMeshComponent* RatMesh);

	UFUNCTION(BlueprintCallable, Category = "Carry")
	bool DropHeldItem();

	UFUNCTION(BlueprintCallable, Category = "Carry")
	void ToggleCarryMode(USkeletalMeshComponent* RatMesh);

	UFUNCTION(BlueprintPure, Category = "Carry")
	bool IsCarryingPopsRelic() const;

	UFUNCTION(BlueprintPure, Category = "Carry")
	bool IsCarryingAnyItem() const { return HeldItem != nullptr; }

	UFUNCTION(BlueprintPure, Category = "Carry")
	ABBRelicActor* FindNearestCarryable() const;

private:
	void AttachItemForCurrentMode(USkeletalMeshComponent* RatMesh);
	float SwayTime = 0.0f;
};
