#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBRelicActor.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class USphereComponent;

/**
 * Pops' brass wedding band knotted to a frayed red shoelace (or a small carryable food crust).
 */
UCLASS()
class BELOWBROADWAY_API ABBRelicActor : public AActor
{
	GENERATED_BODY()

public:
	ABBRelicActor();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Relic")
	TObjectPtr<UStaticMeshComponent> RelicMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Relic")
	TObjectPtr<USphereComponent> PickupSphere;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Relic")
	TObjectPtr<UPointLightComponent> AmberBeaconLight;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Relic")
	bool bIsPopsRelic = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Relic")
	FString ItemDisplayName = TEXT("Pops' Brass Ring");

	UPROPERTY(BlueprintReadOnly, Category = "Relic")
	bool bIsHeld = false;

	UFUNCTION(BlueprintCallable, Category = "Relic")
	void SetHeldState(bool bNewHeld);

	UFUNCTION(BlueprintCallable, Category = "Relic")
	void TriggerSkitterAcrossFloor(const FVector& StartLoc, const FVector& EndLoc, float Duration = 1.15f);

private:
	bool bSkittering = false;
	FVector SkitterStart = FVector::ZeroVector;
	FVector SkitterEnd = FVector::ZeroVector;
	float SkitterElapsed = 0.0f;
	float SkitterDuration = 1.15f;
	float BeaconPulseTime = 0.0f;
};
