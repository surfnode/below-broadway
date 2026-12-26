#include "BBRatCineCameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "CineCameraComponent.h"
#include "BBRatMovementComponent.h"
#include "GameFramework/Character.h"
#include "Engine/World.h"

namespace
{
	constexpr float S = BBTags::StageScale;
}

UBBRatCineCameraComponent::UBBRatCineCameraComponent()
{
	PrimaryComponentTick.bCanEverTick = true;

	BaseArmLength = 43.0f * S;
	CarryingArmLength = 38.0f * S;
	MinTightArmLength = 22.0f * S;
	WhiskerTraceLength = 12.0f * S;

	SpringArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("RatSpringArm"));
	SpringArm->SetupAttachment(this);
	SpringArm->TargetArmLength = BaseArmLength;
	SpringArm->bUsePawnControlRotation = true;
	SpringArm->bDoCollisionTest = true;
	SpringArm->ProbeSize = 1.0f * S;
	SpringArm->bEnableCameraLag = true;
	SpringArm->CameraLagSpeed = 12.0f;
	SpringArm->bEnableCameraRotationLag = true;
	SpringArm->CameraRotationLagSpeed = 16.0f;
	// Low, but above and off the shoulder, so the rump never blocks the view ahead
	SpringArm->SocketOffset = FVector(0.0f, 3.0f * S, 4.6f * S);

	CineCamera = CreateDefaultSubobject<UCineCameraComponent>(TEXT("RatCineCamera"));
	CineCamera->SetupAttachment(SpringArm, USpringArmComponent::SocketName);
	CineCamera->bUsePawnControlRotation = false;

	// Teaser v5 exact filmic lens: 38mm, f/2.4 shallow macro bokeh DOF at 5x stage scale!
	CineCamera->Filmback.SensorWidth = 36.0f;
	CineCamera->Filmback.SensorHeight = 20.25f;
	CineCamera->LensSettings.MinFStop = 0.1f;
	CineCamera->LensSettings.MinFocalLength = 4.0f;
	CineCamera->LensSettings.MinimumFocusDistance = 2.0f;
	CineCamera->CurrentFocalLength = 38.0f;
	CineCamera->CurrentAperture = 2.4f;
	CineCamera->FocusSettings.FocusMethod = ECameraFocusMethod::Manual;
	CineCamera->FocusSettings.ManualFocusDistance = 32.0f * S;
	CineCamera->bOverride_CustomNearClippingPlane = true;
	CineCamera->CustomNearClippingPlane = 3.0f;

	// Teaser v5 filmic post-processing grade (manual exposure, crisp contrast, cool shadow lift, subtle fringe & grain)
	FPostProcessSettings& PP = CineCamera->PostProcessSettings;
	PP.bOverride_AutoExposureMethod = true;
	PP.AutoExposureMethod = EAutoExposureMethod::AEM_Manual;
	PP.bOverride_AutoExposureApplyPhysicalCameraExposure = true;
	PP.AutoExposureApplyPhysicalCameraExposure = false;
	PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureBias = 0.20f;
	PP.bOverride_VignetteIntensity = true;
	PP.VignetteIntensity = 0.55f;
	PP.bOverride_FilmGrainIntensity = true;
	PP.FilmGrainIntensity = 0.20f;
	PP.bOverride_SceneFringeIntensity = true;
	PP.SceneFringeIntensity = 0.32f;
	PP.bOverride_BloomIntensity = true;
	PP.BloomIntensity = 0.55f;
	PP.bOverride_LumenSceneDetail = true;
	PP.LumenSceneDetail = 2.0f;
	PP.bOverride_LumenFinalGatherQuality = true;
	PP.LumenFinalGatherQuality = 2.0f;
	PP.bOverride_LumenReflectionQuality = true;
	PP.LumenReflectionQuality = 2.0f;
	PP.bOverride_ColorSaturation = true;
	PP.ColorSaturation = FVector4(1.0f, 1.0f, 1.0f, 1.0f);
	PP.bOverride_ColorContrast = true;
	PP.ColorContrast = FVector4(1.08f, 1.08f, 1.08f, 1.0f);
	PP.bOverride_ColorGain = true;
	PP.ColorGain = FVector4(1.0f, 1.0f, 1.0f, 1.0f);
	PP.bOverride_ColorGainShadows = true;
	PP.ColorGainShadows = FVector4(0.88f, 0.97f, 1.12f, 1.0f);
}

void UBBRatCineCameraComponent::OnRegister()
{
	Super::OnRegister();
	if (SpringArm && !SpringArm->GetAttachParent()) { SpringArm->SetupAttachment(this); }
	if (CineCamera && SpringArm && !CineCamera->GetAttachParent()) { CineCamera->SetupAttachment(SpringArm, USpringArmComponent::SocketName); }
}

void UBBRatCineCameraComponent::UpdateCameraState(bool bFlattened, bool bCarryingRelic, float ScentFocusAlpha, float PanicLevel, float Hydration, float ThermalComfort)
{
	bCachedFlattened = bFlattened;
	bCachedCarrying = bCarryingRelic;
	CachedScentAlpha = FMath::Clamp(ScentFocusAlpha, 0.0f, 1.0f);
	CachedPanic = FMath::Clamp(PanicLevel, 0.0f, 1.0f);
	CachedHydration = FMath::Clamp(Hydration, 0.0f, 1.0f);
	CachedThermal = FMath::Clamp(ThermalComfort, 0.0f, 1.0f);
}

void UBBRatCineCameraComponent::AddVibrationShake(float Intensity, float Duration)
{
	ShakeMagnitude = FMath::Max(ShakeMagnitude, FMath::Clamp(Intensity, 0.0f, 1.5f));
	ShakeRemaining = FMath::Max(ShakeRemaining, Duration);
}

void UBBRatCineCameraComponent::SetTitleCardMode(bool bEnabled)
{
	bTitleCardLocked = bEnabled;
}

void UBBRatCineCameraComponent::AddZoomSteps(float Steps)
{
	TargetZoom = FMath::Clamp(TargetZoom * FMath::Pow(1.14f, -Steps), MinZoom, MaxZoom);
}

void UBBRatCineCameraComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	NoiseTime += DeltaTime;
	if (ShakeRemaining > 0.0f)
	{
		ShakeRemaining = FMath::Max(0.0f, ShakeRemaining - DeltaTime);
		if (ShakeRemaining <= 0.0f) { ShakeMagnitude = 0.0f; }
	}

	RunWhiskerTraces();

	CurrentZoom = FMath::FInterpTo(CurrentZoom, TargetZoom, DeltaTime, 9.0f);
	if (SpringArm)
	{
		const ACharacter* Char = Cast<ACharacter>(GetOwner());
		const UBBRatMovementComponent* Move = Char ? Cast<UBBRatMovementComponent>(Char->GetCharacterMovement()) : nullptr;
		// In the open a crouched rat is seen from above its back; under a ceiling the camera has to come down with it
		const float FlatRise = Move ? FMath::Clamp(Move->FlattenCeiling / S - 2.6f, 1.8f, 7.4f) : 2.4f;
		const float DesiredZ = (bCachedFlattened ? 0.6f : 1.8f) * S;
		FVector Rel = SpringArm->GetRelativeLocation();
		Rel.Z = FMath::FInterpTo(Rel.Z, DesiredZ, DeltaTime, 10.0f);
		SpringArm->SetRelativeLocation(Rel);
		const FVector DesiredSocket = bCachedFlattened ? FVector(0.0f, 1.5f * S, FlatRise * S) : FVector(0.0f, 3.0f * S, 5.2f * S * (0.55f + 0.45f * CurrentZoom));
		SpringArm->SocketOffset = FMath::VInterpTo(SpringArm->SocketOffset, DesiredSocket, DeltaTime, 6.0f);

		float DesiredArm = bCachedCarrying ? CarryingArmLength : BaseArmLength;
		if (bTitleCardLocked) { DesiredArm = 11.0f * S; }
		const float SqueezeTight = (Move && (Move->bIsClimbing || Move->bIsMantling)) ? 0.0f : FMath::Max(Whiskers.SqueezePressure, 1.0f - Whiskers.TopClearance);
		if (!bTitleCardLocked) { DesiredArm *= CurrentZoom; }
		// Ease in a little in tight spots; the wall probe already handles real obstructions
		DesiredArm = FMath::Lerp(DesiredArm, FMath::Min(DesiredArm, MinTightArmLength * CurrentZoom), SqueezeTight * 0.45f);
		SpringArm->TargetArmLength = FMath::FInterpTo(SpringArm->TargetArmLength, DesiredArm, DeltaTime, 8.0f);
	}

	UpdateDynamicFocus(DeltaTime);
	UpdateHandheldNoise(DeltaTime);
	UpdatePostProcess();
}

void UBBRatCineCameraComponent::RunWhiskerTraces()
{
	AActor* Owner = GetOwner();
	if (!Owner || !GetWorld()) { return; }

	const FVector Origin = Owner->GetActorLocation() + Owner->GetActorForwardVector() * (8.0f * S);
	const FVector Fwd = Owner->GetActorForwardVector();
	const FVector Right = Owner->GetActorRightVector();
	const FVector Up = FVector::UpVector;

	FCollisionQueryParams Params(SCENE_QUERY_STAT(RatWhisker6Ray), false, Owner);
	auto RayRatio = [&](const FVector& Dir) -> float
	{
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, Origin, Origin + Dir.GetSafeNormal() * WhiskerTraceLength, ECC_Visibility, Params))
		{
			return FMath::Clamp(Hit.Distance / WhiskerTraceLength, 0.0f, 1.0f);
		}
		return 1.0f;
	};

	Whiskers.LeftClearance = RayRatio(-Right);
	Whiskers.RightClearance = RayRatio(Right);
	Whiskers.TopClearance = RayRatio(Up);
	Whiskers.ForwardLeftClearance = RayRatio(Fwd - Right * 0.65f);
	Whiskers.ForwardRightClearance = RayRatio(Fwd + Right * 0.65f);
	Whiskers.ForwardClearance = RayRatio(Fwd);

	const float LatTight = 1.0f - FMath::Min(Whiskers.LeftClearance, Whiskers.RightClearance);
	const float TopTight = 1.0f - Whiskers.TopClearance;
	Whiskers.SqueezePressure = FMath::Clamp(FMath::Max(LatTight, TopTight) * (bCachedFlattened ? 1.15f : 0.7f), 0.0f, 1.0f);
}

void UBBRatCineCameraComponent::UpdateDynamicFocus(float DeltaTime)
{
	if (!CineCamera || !GetWorld() || !GetOwner()) { return; }

	// Anchor focus crisply onto the rat's head/whiskers so the hero fur & eyes stay razor-sharp while background blurs!
	const FVector CamLoc = CineCamera->GetComponentLocation();
	const FVector HeadTarget = GetOwner()->GetActorLocation() + GetOwner()->GetActorForwardVector() * (7.5f * S);
	float TargetFocus = FVector::Dist(CamLoc, HeadTarget);

	if (CachedPanic > 0.50f)
	{
		const float HuntAmp = (CachedPanic - 0.50f) * (9.0f * S);
		TargetFocus += FMath::Sin(NoiseTime * 11.3f) * HuntAmp + FMath::Sin(NoiseTime * 19.7f) * HuntAmp * 0.45f;
	}

	CurrentFocusDistance = FMath::FInterpTo(CurrentFocusDistance, FMath::Max(5.0f * S, TargetFocus), DeltaTime, 10.0f);
	CineCamera->FocusSettings.ManualFocusDistance = CurrentFocusDistance;

	const float TargetMM = bCachedCarrying ? 42.0f : (38.0f + CachedScentAlpha * 4.5f);
	CineCamera->CurrentFocalLength = FMath::FInterpTo(CineCamera->CurrentFocalLength, TargetMM, DeltaTime, 4.0f);
}

void UBBRatCineCameraComponent::UpdateHandheldNoise(float DeltaTime)
{
	if (!CineCamera) { return; }

	const float BaseAmp = FMath::Lerp(0.10f * S, 0.55f * S, CachedPanic);
	const float VibAmp = ShakeMagnitude * (0.95f * S);
	const float TotalAmp = BaseAmp + VibAmp;

	const float Ox = (FMath::Sin(NoiseTime * 2.1f) + 0.5f * FMath::Sin(NoiseTime * 5.7f)) * TotalAmp * 0.4f;
	const float Oy = (FMath::Sin(NoiseTime * 1.7f + 1.3f) + 0.5f * FMath::Sin(NoiseTime * 6.3f)) * TotalAmp * 0.5f;
	const float Oz = (FMath::Sin(NoiseTime * 2.9f + 2.1f) + 0.5f * FMath::Sin(NoiseTime * 14.0f) * ShakeMagnitude) * TotalAmp * 0.6f;

	CineCamera->SetRelativeLocation(FVector(Ox, Oy, Oz));
	const float RollJitter = FMath::Sin(NoiseTime * 3.1f) * (0.20f + CachedPanic * 1.1f + ShakeMagnitude * 1.5f);
	CineCamera->SetRelativeRotation(FRotator(0.0f, 0.0f, RollJitter));
}

void UBBRatCineCameraComponent::UpdatePostProcess()
{
	if (!CineCamera) { return; }
	FPostProcessSettings& PP = CineCamera->PostProcessSettings;

	PP.AutoExposureBias = FMath::FInterpTo(PP.AutoExposureBias, SceneExposureBias, GetWorld() ? GetWorld()->GetDeltaSeconds() : 0.016f, 3.0f);

	const float DehyDesat = FMath::Lerp(0.16f, 0.0f, FMath::Clamp(CachedHydration / 0.55f, 0.0f, 1.0f));
	const float Sat = FMath::Clamp(1.0f - CachedScentAlpha * 0.25f - DehyDesat, 0.55f, 1.0f);
	PP.ColorSaturation = FVector4(Sat, Sat, Sat, 1.0f);

	const float Vig = 0.50f + CachedScentAlpha * 0.25f + CachedPanic * 0.22f + DehyDesat * 0.4f;
	PP.VignetteIntensity = FMath::Clamp(Vig, 0.40f, 1.15f);

	const float WarmR = 1.0f + CachedThermal * 0.07f;
	const float WarmB = 1.0f - CachedThermal * 0.05f;
	PP.ColorGain = FVector4(WarmR, 1.0f + CachedThermal * 0.02f, WarmB, 1.0f);
}
