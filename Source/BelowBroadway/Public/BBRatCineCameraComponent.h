#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "BBTypes.h"
#include "BBRatCineCameraComponent.generated.h"

class USpringArmComponent;
class UCineCameraComponent;

/**
 * Enforces Four-Inch Macro Discipline (8.5-10 cm standing, 5.0 cm flattened, NearClip=1.5 cm),
 * 6-ray whisker clearance, damped snout focus pull with panic focus-hunting, handheld micro-noise,
 * and photographic Scent Focus post-processing.
 */
UCLASS(ClassGroup=(BelowBroadway), meta=(BlueprintSpawnableComponent))
class BELOWBROADWAY_API UBBRatCineCameraComponent : public USceneComponent
{
	GENERATED_BODY()

public:
	UBBRatCineCameraComponent();

	virtual void OnRegister() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<USpringArmComponent> SpringArm;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCineCameraComponent> CineCamera;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|FourInch")
	float StandingHeightOffset = 8.8f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|FourInch")
	float FlattenedHeightOffset = 4.6f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|FourInch")
	float BaseArmLength = 26.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|FourInch")
	float CarryingArmLength = 21.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|FourInch")
	float MinTightArmLength = 9.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|FourInch")
	float WhiskerTraceLength = 12.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Camera|Telemetry")
	FWhiskerTelemetry Whiskers;

	UPROPERTY(BlueprintReadOnly, Category = "Camera|Telemetry")
	float CurrentFocusDistance = 40.0f;

	UFUNCTION(BlueprintCallable, Category = "Camera")
	void UpdateCameraState(bool bFlattened, bool bCarryingRelic, float ScentFocusAlpha, float PanicLevel, float Hydration, float ThermalComfort);

	UFUNCTION(BlueprintCallable, Category = "Camera")
	void AddVibrationShake(float Intensity, float Duration = 0.28f);

	void SetTitleCardMode(bool bEnabled);

	/** Mouse-wheel zoom: positive steps move closer. */
	UFUNCTION(BlueprintCallable, Category = "Camera")
	void AddZoomSteps(float Steps);

	/** Multiplies the arm length; kept across scenes. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|Zoom")
	float TargetZoom = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|Zoom")
	float MinZoom = 0.45f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera|Zoom")
	float MaxZoom = 2.4f;

	/** Manual exposure (EV) for the current scene; set by the prologue director. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera")
	float SceneExposureBias = 0.2f;

private:
	void RunWhiskerTraces();
	void UpdateDynamicFocus(float DeltaTime);
	void UpdateHandheldNoise(float DeltaTime);
	void UpdatePostProcess();

	bool bCachedFlattened = false;
	bool bCachedCarrying = false;
	bool bTitleCardLocked = false;
	float CachedScentAlpha = 0.0f;
	float CachedPanic = 0.0f;
	float CachedHydration = 1.0f;
	float CachedThermal = 0.0f;

	float CurrentZoom = 1.0f;
	float NoiseTime = 0.0f;
	float ShakeMagnitude = 0.0f;
	float ShakeRemaining = 0.0f;
};
