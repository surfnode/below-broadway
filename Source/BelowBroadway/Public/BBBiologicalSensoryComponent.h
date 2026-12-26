#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BBBiologicalSensoryComponent.generated.h"

class ABBScentRibbonActor;

UCLASS(ClassGroup=(BelowBroadway), meta=(BlueprintSpawnableComponent))
class BELOWBROADWAY_API UBBBiologicalSensoryComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBBBiologicalSensoryComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(BlueprintReadOnly, Category = "Sensory")
	float ScentFocusAlpha = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Sensory")
	float PanicLevel = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Sensory")
	float ThermalComfortAlpha = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Sensory")
	bool bWantsScentFocus = false;

	UFUNCTION(BlueprintCallable, Category = "Sensory")
	void SetScentFocusInput(float AnalogPull);

	UFUNCTION(BlueprintCallable, Category = "Sensory")
	void AddPanicImpulse(float Amount);

	UFUNCTION(BlueprintCallable, Category = "Sensory")
	void SetAmbientThreatPanicFloor(float MinPanic);

	UFUNCTION(BlueprintCallable, Category = "Sensory")
	void SetThermalComfortTarget(float TargetWarmth);

	UFUNCTION(BlueprintCallable, Category = "Sensory")
	void RefreshScentCache();

private:
	float TargetScentInput = 0.0f;
	float AmbientPanicFloor = 0.0f;
	float TargetThermal = 0.0f;
	float CacheRefreshTimer = 0.0f;

	UPROPERTY(Transient)
	TArray<TWeakObjectPtr<ABBScentRibbonActor>> CachedRibbons;
};
