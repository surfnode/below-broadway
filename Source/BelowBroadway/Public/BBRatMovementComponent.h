#pragma once

#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "BBTypes.h"
#include "BBRatMovementComponent.generated.h"

UCLASS(ClassGroup=(BelowBroadway), meta=(BlueprintSpawnableComponent))
class BELOWBROADWAY_API UBBRatMovementComponent : public UCharacterMovementComponent
{
	GENERATED_BODY()

public:
	UBBRatMovementComponent();

	virtual void TickComponent(float DeltaTime, enum ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual float GetMaxSpeed() const override;

	// ---- Real-world Norway rat speeds scaled by StageScale (1 real cm = 5 UU) ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float CreepSpeed = 16.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float WalkSpeed = 34.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float TrotSpeed = 72.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float GallopSpeed = 118.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float FullBoundSpeed = 168.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float FlattenedSpeed = 24.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float ClimbSpeed = 27.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float RelicSpeedMultiplier = 0.75f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Gait")
	float ScentFocusSpeedMultiplier = 0.65f;

	// ---- Jumping (exact 1:1 real-time kinematics with GravityScale = 5.0) ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Jump")
	float MinHopZVelocity = 195.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Jump")
	float MaxChargedLeapZVelocity = 335.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Jump")
	float MaxLeapChargeTime = 0.35f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Jump")
	float CoyoteTime = 0.14f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat|Jump")
	float JumpBufferTime = 0.14f;

	// ---- State & Telemetry ----
	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	ERatGaitTier CurrentGait = ERatGaitTier::Idle;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	float AnalogMoveMagnitude = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bWantsSprint = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bWantsFlatten = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsFlattened = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsClimbing = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsCarryingRelic = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsInScentFocus = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsUprightGuard = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsBimanualHold = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsStunned = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|Physiology")
	float Stamina = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|Physiology")
	float Hydration = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|Jump")
	float LeapChargeAlpha = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|Terrain")
	float GroundSlopePitchDeg = 0.0f;

	void SetAnalogInputMagnitude(float Mag);
	void BeginJumpCharge();
	void ReleaseJumpCharge();
	bool TryLedgeScramble();
	void ApplyExternalWindPush(const FVector& WindForce, float DeltaTime);
	void StopClimbing();
	bool TryStartClimbing();

	/** Climbable surface straight ahead within reach (brick, wood, cloth, wire; never the smooth cage plastic) */
	bool FindClimbSurface(FHitResult& OutHit) const;

	/** Wall-plane directions for the player's input while climbing */
	FVector GetClimbUp() const;
	FVector GetClimbRight() const;

	const FVector& GetClimbNormal() const { return ClimbWallNormal; }

	/** Distance from capsule centre to the wall (UU); the visual body sits on the surface */
	float ClimbWallDistance = 4.2f * BBTags::StageScale;

	/** Hauling the body over an edge */
	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsMantling = false;

	/** Lowest ceiling above the body while flattened, measured from the floor (UU). Drives visual body compression. */
	UPROPERTY(BlueprintReadOnly, Category = "Rat|Terrain")
	float FlattenCeiling = 10.0f * BBTags::StageScale;

	static constexpr float StandingRadius = 3.8f * BBTags::StageScale;
	static constexpr float StandingHalfHeight = 6.2f * BBTags::StageScale;
	static constexpr float FlattenedRadius = 1.9f * BBTags::StageScale;
	static constexpr float FlattenedHalfHeight = 1.9f * BBTags::StageScale;

private:
	void UpdateCapsuleFlatten(float DeltaTime);
	void UpdateGaitTier();
	void UpdateSlopeTelemetry();
	void UpdateClimbing(float DeltaTime);
	bool ProbeWall(const FVector& From, const FVector& Dir, float Reach, FHitResult& OutHit) const;
	bool TryMantle();
	void BeginClimb(const FHitResult& Hit);
	void UpdateFlattenCeiling();
	bool CanUnflatten() const;
	void ExecuteRatJump(float ChargeRatio);

	float TimeSinceGrounded = 0.0f;
	float JumpBufferRemaining = 0.0f;
	bool bChargingJump = false;
	float JumpChargeElapsed = 0.0f;
	FVector ClimbWallNormal = FVector::ForwardVector;
	float ClimbCooldown = 0.0f;
	float WallPushTime = 0.0f;
	float MantleAlpha = 0.0f;
	FVector MantleStart = FVector::ZeroVector;
	FVector MantleEnd = FVector::ZeroVector;
};
