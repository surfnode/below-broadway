#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BBGnawComponent.generated.h"

class ABBGnawableActor;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnRatGnawBite, ABBGnawableActor*, Target, bool, bBrokeTarget);

UCLASS(ClassGroup=(BelowBroadway), meta=(BlueprintSpawnableComponent))
class BELOWBROADWAY_API UBBGnawComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBBGnawComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gnaw")
	float BitesPerSecond = 5.2f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gnaw")
	float DamagePerBite = 7.5f;

	UPROPERTY(BlueprintReadOnly, Category = "Gnaw")
	bool bIsGnawing = false;

	UPROPERTY(BlueprintReadOnly, Category = "Gnaw")
	TObjectPtr<ABBGnawableActor> ActiveTarget = nullptr;

	UPROPERTY(BlueprintAssignable, Category = "Gnaw")
	FOnRatGnawBite OnRatGnawBite;

	UFUNCTION(BlueprintCallable, Category = "Gnaw")
	void SetGnawHeld(bool bHeld, bool bCanGnaw);

	UFUNCTION(BlueprintPure, Category = "Gnaw")
	ABBGnawableActor* FindNearestGnawable() const;

private:
	bool bWantsGnaw = false;
	bool bAllowedToGnaw = true;
	float BiteCooldown = 0.0f;
};
