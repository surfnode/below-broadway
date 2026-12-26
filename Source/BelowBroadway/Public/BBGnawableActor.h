#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBGnawableActor.generated.h"

class UStaticMeshComponent;
class UBoxComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnGnawProgress, ABBGnawableActor*, Target, float, RemainingRatio);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnGnawBroken, ABBGnawableActor*, Target);

UCLASS()
class BELOWBROADWAY_API ABBGnawableActor : public AActor
{
	GENERATED_BODY()

public:
	ABBGnawableActor();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gnaw")
	TObjectPtr<UStaticMeshComponent> IntactMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gnaw")
	TObjectPtr<UBoxComponent> BlockingVolume;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gnaw")
	FString MaterialLabel = TEXT("Cracked Plastic Latch");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gnaw")
	float MaxDurability = 420.0f;	// about 11 s of gnawing, spread over several bursts

	UPROPERTY(BlueprintReadOnly, Category = "Gnaw")
	float CurrentDurability = 100.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Gnaw")
	bool bIsBroken = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gnaw")
	float GnawRange = 22.0f * 5.0f;

	UPROPERTY(BlueprintAssignable, Category = "Gnaw")
	FOnGnawProgress OnGnawProgress;

	UPROPERTY(BlueprintAssignable, Category = "Gnaw")
	FOnGnawBroken OnGnawBroken;

	UFUNCTION(BlueprintCallable, Category = "Gnaw")
	bool ApplyGnawBite(float Damage);

	UFUNCTION(BlueprintCallable, Category = "Gnaw")
	void ResetGnawable();

	/** Somebody presses the latch back into shape */
	void Repair(float Ratio);

	UFUNCTION(BlueprintPure, Category = "Gnaw")
	float GetProgressAlpha() const { return 1.0f - FMath::Clamp(CurrentDurability / FMath::Max(1.0f, MaxDurability), 0.0f, 1.0f); }
};
