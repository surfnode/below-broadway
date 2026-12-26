#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BBXboxTactileComponent.generated.h"

/**
 * Unified 4-channel Xbox Wireless Controller tactile force-feedback mixer
 * (Left Grip Bass, Right Grip Detail, LT/RT Impulse Trigger blend fallback on Linux xpad).
 */
UCLASS(ClassGroup=(BelowBroadway), meta=(BlueprintSpawnableComponent))
class BELOWBROADWAY_API UBBXboxTactileComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBBXboxTactileComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics")
	float GlobalRumbleScale = 1.0f;

	UFUNCTION(BlueprintCallable, Category = "Haptics")
	void PulseVibrationImpact(float LowFreqIntensity, float HighFreqDetail, float Duration = 0.22f);

	UFUNCTION(BlueprintCallable, Category = "Haptics")
	void PulseGnawBite(bool bSparkSurge = false);

	UFUNCTION(BlueprintCallable, Category = "Haptics")
	void PulseHeartbeat(float PanicLevel);

	UFUNCTION(BlueprintCallable, Category = "Haptics")
	void SetContinuousState(bool bInCarryingRelic, float InSqueezePressure, float InMoveSpeedAlpha, float InPanicLevel);

private:
	float ContinuousLeftLarge = 0.0f;
	float ContinuousRightSmall = 0.0f;
	float ImpulseLeftLarge = 0.0f;
	float ImpulseRightSmall = 0.0f;
	float ImpulseDecayTimer = 0.0f;
	float HeartbeatAccum = 0.0f;
	float CachedPanic = 0.0f;
	bool bLubBeat = true;
};
