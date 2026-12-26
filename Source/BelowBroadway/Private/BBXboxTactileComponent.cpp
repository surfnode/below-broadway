#include "BBXboxTactileComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

UBBXboxTactileComponent::UBBXboxTactileComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBBXboxTactileComponent::PulseVibrationImpact(float LowFreqIntensity, float HighFreqDetail, float Duration)
{
	ImpulseLeftLarge = FMath::Max(ImpulseLeftLarge, FMath::Clamp(LowFreqIntensity, 0.0f, 1.0f));
	ImpulseRightSmall = FMath::Max(ImpulseRightSmall, FMath::Clamp(HighFreqDetail, 0.0f, 1.0f));
	ImpulseDecayTimer = FMath::Max(ImpulseDecayTimer, Duration);
}

void UBBXboxTactileComponent::PulseGnawBite(bool bSparkSurge)
{
	if (bSparkSurge)
	{
		PulseVibrationImpact(0.45f, 0.90f, 0.16f);
	}
	else
	{
		// Doc 07: Left Grip 0.15 jaw-impact thud, Right Grip 0.45 tooth-scrape + RT blend
		PulseVibrationImpact(0.15f, 0.58f, 0.09f);
	}
}

void UBBXboxTactileComponent::PulseHeartbeat(float PanicLevel)
{
	const float Amp = FMath::Lerp(0.16f, 0.62f, FMath::Clamp(PanicLevel, 0.0f, 1.0f));
	PulseVibrationImpact(Amp, Amp * 0.22f, 0.08f);
}

void UBBXboxTactileComponent::SetContinuousState(bool bInCarryingRelic, float InSqueezePressure, float InMoveSpeedAlpha, float InPanicLevel)
{
	CachedPanic = FMath::Clamp(InPanicLevel, 0.0f, 1.0f);

	float Left = 0.0f;
	float Right = 0.0f;

	// Relic carry: subtle heavy sway & jaw-tension hum while moving
	if (bInCarryingRelic && InMoveSpeedAlpha > 0.08f)
	{
		Left += 0.07f * InMoveSpeedAlpha;
		Right += 0.09f * InMoveSpeedAlpha; // RT 0.12 blended at ~40% + metallic tap
	}

	// Squeezing tight gaps: chest compression + scrape friction proportional to velocity
	if (InSqueezePressure > 0.05f)
	{
		Left += 0.20f * InSqueezePressure;
		Right += (0.28f * InMoveSpeedAlpha + 0.10f) * InSqueezePressure;
	}

	ContinuousLeftLarge = FMath::Clamp(Left, 0.0f, 1.0f);
	ContinuousRightSmall = FMath::Clamp(Right, 0.0f, 1.0f);
}

void UBBXboxTactileComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// Procedural double-beat lub-dub heartbeat when panicked (70 -> 180 BPM)
	if (CachedPanic > 0.18f)
	{
		const float BPM = FMath::Lerp(72.0f, 178.0f, CachedPanic);
		const float BeatInterval = 60.0f / BPM;
		const float SubDelay = bLubBeat ? BeatInterval * 0.24f : BeatInterval * 0.76f;
		HeartbeatAccum += DeltaTime;
		if (HeartbeatAccum >= SubDelay)
		{
			HeartbeatAccum = 0.0f;
			const float Mult = bLubBeat ? 1.0f : 0.62f;
			PulseHeartbeat(CachedPanic * Mult);
			bLubBeat = !bLubBeat;
		}
	}
	else
	{
		HeartbeatAccum = 0.0f;
		bLubBeat = true;
	}

	if (ImpulseDecayTimer > 0.0f)
	{
		ImpulseDecayTimer = FMath::Max(0.0f, ImpulseDecayTimer - DeltaTime);
		if (ImpulseDecayTimer <= 0.0f)
		{
			ImpulseLeftLarge = 0.0f;
			ImpulseRightSmall = 0.0f;
		}
	}

	APawn* OwnerPawn = Cast<APawn>(GetOwner());
	APlayerController* PC = OwnerPawn ? Cast<APlayerController>(OwnerPawn->GetController()) : nullptr;
	if (!PC)
	{
		return;
	}

	const float FinalLeft = FMath::Clamp(FMath::Max(ContinuousLeftLarge, ImpulseLeftLarge) * GlobalRumbleScale, 0.0f, 1.0f);
	const float FinalRight = FMath::Clamp(FMath::Max(ContinuousRightSmall, ImpulseRightSmall) * GlobalRumbleScale, 0.0f, 1.0f);

	if (FinalLeft > 0.01f || FinalRight > 0.01f)
	{
		if (FinalLeft >= FinalRight)
		{
			PC->PlayDynamicForceFeedback(FinalLeft, 0.08f, true, false, false, FinalRight > 0.08f, EDynamicForceFeedbackAction::Update, FLatentActionInfo());
		}
		else
		{
			PC->PlayDynamicForceFeedback(FinalRight, 0.08f, FinalLeft > 0.08f, false, false, true, EDynamicForceFeedbackAction::Update, FLatentActionInfo());
		}
	}
}
