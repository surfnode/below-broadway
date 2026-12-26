#include "BBRatMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/Character.h"
#include "Engine/World.h"

namespace
{
	constexpr float S = BBTags::StageScale;
}

UBBRatMovementComponent::UBBRatMovementComponent()
{
	MaxStepHeight = 2.2f * S;
	SetWalkableFloorAngle(44.0f);
	MaxWalkSpeed = TrotSpeed;
	MaxAcceleration = 520.0f * S;
	BrakingDecelerationWalking = 580.0f * S;
	GroundFriction = 8.5f;
	BrakingFrictionFactor = 1.6f;

	bOrientRotationToMovement = true;
	RotationRate = FRotator(0.0f, 760.0f, 0.0f);

	// GravityScale = 5.0 preserves exact real-world jump airtime t = sqrt(2*h/g) at 5x stage scale!
	GravityScale = S;
	JumpZVelocity = MinHopZVelocity;
	AirControl = 0.42f;
	PerchRadiusThreshold = 1.5f * S;
	NavAgentProps.AgentRadius = StandingRadius;
	NavAgentProps.AgentHeight = StandingHalfHeight * 2.0f;
}

void UBBRatMovementComponent::SetAnalogInputMagnitude(float Mag)
{
	AnalogMoveMagnitude = FMath::Clamp(Mag, 0.0f, 1.0f);
}

float UBBRatMovementComponent::GetMaxSpeed() const
{
	if (bIsStunned) { return 0.0f; }
	if (bIsClimbing) { return ClimbSpeed * (bWantsSprint ? 1.45f : 1.0f); }
	if (bIsUprightGuard || bIsBimanualHold) { return CreepSpeed * 0.85f; }

	float TargetSpeed = WalkSpeed;
	if (bIsFlattened)
	{
		TargetSpeed = FlattenedSpeed;
	}
	else if (bWantsSprint && Stamina > 0.06f && AnalogMoveMagnitude > 0.25f)
	{
		TargetSpeed = FMath::Lerp(GallopSpeed, FullBoundSpeed, FMath::Clamp((AnalogMoveMagnitude - 0.5f) * 2.0f, 0.0f, 1.0f));
	}
	else
	{
		if (AnalogMoveMagnitude <= 0.30f)
		{
			TargetSpeed = FMath::Lerp(CreepSpeed, WalkSpeed, AnalogMoveMagnitude / 0.30f);
		}
		else if (AnalogMoveMagnitude <= 0.78f)
		{
			TargetSpeed = FMath::Lerp(WalkSpeed, TrotSpeed, (AnalogMoveMagnitude - 0.30f) / 0.48f);
		}
		else
		{
			TargetSpeed = FMath::Lerp(TrotSpeed, GallopSpeed * 0.86f, (AnalogMoveMagnitude - 0.78f) / 0.22f);
		}
	}

	if (bIsCarryingRelic) { TargetSpeed *= RelicSpeedMultiplier; }
	if (bIsInScentFocus) { TargetSpeed *= ScentFocusSpeedMultiplier; }
	if (Hydration < 0.35f)
	{
		TargetSpeed *= FMath::Lerp(0.78f, 1.0f, Hydration / 0.35f);
	}
	return TargetSpeed;
}

void UBBRatMovementComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	if (IsMovingOnGround()) { TimeSinceGrounded = 0.0f; }
	else { TimeSinceGrounded += DeltaTime; }

	if (JumpBufferRemaining > 0.0f)
	{
		JumpBufferRemaining = FMath::Max(0.0f, JumpBufferRemaining - DeltaTime);
		if (TimeSinceGrounded <= CoyoteTime && !bIsStunned)
		{
			ExecuteRatJump(LeapChargeAlpha);
			JumpBufferRemaining = 0.0f;
		}
	}

	if (bChargingJump)
	{
		JumpChargeElapsed += DeltaTime;
		LeapChargeAlpha = FMath::Clamp(JumpChargeElapsed / MaxLeapChargeTime, 0.0f, 1.0f);
	}

	const float Speed2D = Velocity.Size2D();
	if (bWantsSprint && Speed2D > TrotSpeed * 0.9f && IsMovingOnGround())
	{
		const float DrainRate = bIsCarryingRelic ? 0.26f : 0.18f;
		Stamina = FMath::Clamp(Stamina - DrainRate * DeltaTime, 0.0f, 1.0f);
	}
	else if (!bIsClimbing)
	{
		const float RegenRate = FMath::Lerp(0.10f, 0.28f, Hydration);
		Stamina = FMath::Clamp(Stamina + RegenRate * DeltaTime, 0.0f, 1.0f);
	}

	UpdateCapsuleFlatten(DeltaTime);
	UpdateFlattenCeiling();
	ClimbCooldown = FMath::Max(0.0f, ClimbCooldown - DeltaTime);
	if (bIsClimbing || bIsMantling) { UpdateClimbing(DeltaTime); }
	else
	{
		// Leaning into a tall climbable wall, or hitting one mid-jump, starts the climb by itself
		FHitResult Wall;
		const bool bPushing = !GetCurrentAcceleration().IsNearlyZero() && FindClimbSurface(Wall)
			&& FVector::DotProduct(GetCurrentAcceleration().GetSafeNormal(), -Wall.ImpactNormal) > 0.8f;
		WallPushTime = bPushing ? WallPushTime + DeltaTime : 0.0f;
		if (bPushing && ClimbCooldown <= 0.0f && (IsFalling() || WallPushTime > 0.45f))
		{
			FHitResult Upper;
			// A gap at floor level (the exit door) is first of all something to crawl under: climbing it takes a longer push
			const FVector Feet = GetCharacterOwner()->GetActorLocation() - FVector(0.0f, 0.0f, StandingHalfHeight - 2.2f * S);
			FCollisionQueryParams GapParams(SCENE_QUERY_STAT(RatClimbGap), false, GetCharacterOwner());
			const bool bGapBelow = !GetWorld()->LineTraceTestByChannel(Feet, Feet + GetCharacterOwner()->GetActorForwardVector() * (15.0f * S), ECC_WorldStatic, GapParams);
			if (IsFalling() || (WallPushTime > (bGapBelow ? 1.6f : 0.45f) && ProbeWall(GetCharacterOwner()->GetActorLocation() + FVector(0.0f, 0.0f, 9.0f * S), GetCharacterOwner()->GetActorForwardVector(), 13.0f * S, Upper))) { BeginClimb(Wall); }
		}
	}

	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (IsFalling() && Velocity.Z > -180.0f * S && !bIsStunned)
	{
		TryLedgeScramble();
	}

	UpdateGaitTier();
	UpdateSlopeTelemetry();
}

void UBBRatMovementComponent::UpdateCapsuleFlatten(float DeltaTime)
{
	ACharacter* OwnerChar = GetCharacterOwner();
	if (!OwnerChar || !OwnerChar->GetCapsuleComponent()) { return; }

	const bool bTargetFlat = !bIsClimbing && !bIsMantling && (bWantsFlatten || !CanUnflatten());
	bIsFlattened = bTargetFlat;

	UCapsuleComponent* Cap = OwnerChar->GetCapsuleComponent();
	const float TargetHalfH = bTargetFlat ? FlattenedHalfHeight : StandingHalfHeight;
	const float TargetRad = bTargetFlat ? FlattenedRadius : StandingRadius;

	const float CurHalfH = Cap->GetUnscaledCapsuleHalfHeight();
	const float CurRad = Cap->GetUnscaledCapsuleRadius();

	// Snap the last fraction so the capsule really reaches its target size (tight gaps need the full reduction)
	float NewHalfH = FMath::FInterpTo(CurHalfH, TargetHalfH, DeltaTime, 14.0f);
	float NewRad = FMath::FInterpTo(CurRad, TargetRad, DeltaTime, 14.0f);
	if (FMath::Abs(NewHalfH - TargetHalfH) < 0.25f) { NewHalfH = TargetHalfH; NewRad = TargetRad; }

	if (CurHalfH != NewHalfH || CurRad != NewRad)
	{
		const float DeltaH = NewHalfH - CurHalfH;
		Cap->SetCapsuleSize(NewRad, NewHalfH, true);
		OwnerChar->AddActorWorldOffset(FVector(0.0f, 0.0f, DeltaH), true);
	}
}

void UBBRatMovementComponent::UpdateFlattenCeiling()
{
	FlattenCeiling = 10.0f * S;
	const ACharacter* OwnerChar = GetCharacterOwner();
	if (!bIsFlattened || !OwnerChar || !GetWorld()) { return; }

	const float HalfH = OwnerChar->GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight();
	const FVector Base = OwnerChar->GetActorLocation() - FVector(0.0f, 0.0f, HalfH);
	const FVector Fwd = OwnerChar->GetActorForwardVector();
	FCollisionQueryParams Params(SCENE_QUERY_STAT(RatFlattenCeiling), false, OwnerChar);

	// Snout-to-rump probes; the first ones look ahead so the body is already low when the head reaches the edge
	for (const float X : { 14.0f, 11.0f, 8.0f, 4.0f, 0.0f, -4.0f, -8.0f })
	{
		const FVector P = Base + Fwd * (X * S);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, P + FVector(0.0f, 0.0f, 1.8f * S), P + FVector(0.0f, 0.0f, 10.0f * S), ECC_WorldStatic, Params)
			&& Hit.ImpactNormal.Z < -0.3f)
		{
			FlattenCeiling = FMath::Min(FlattenCeiling, Hit.ImpactPoint.Z - Base.Z);
		}
	}
}

bool UBBRatMovementComponent::CanUnflatten() const
{
	const ACharacter* OwnerChar = GetCharacterOwner();
	if (!OwnerChar || !GetWorld()) { return true; }
	const FVector BaseLoc = OwnerChar->GetActorLocation() - FVector(0.0f, 0.0f, OwnerChar->GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight());
	const FVector Start = BaseLoc + FVector(0.0f, 0.0f, 3.0f * S);
	const FVector End = BaseLoc + FVector(0.0f, 0.0f, StandingHalfHeight * 2.0f - 1.8f * S);

	FCollisionQueryParams Params(SCENE_QUERY_STAT(RatUnflattenCheck), false, OwnerChar);
	FHitResult Hit;
	return !GetWorld()->SweepSingleByChannel(Hit, Start, End, FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeSphere(1.8f * S), Params);
}

void UBBRatMovementComponent::BeginJumpCharge()
{
	if (bIsStunned) { return; }
	if (bIsClimbing)
	{
		const FVector Away = ClimbWallNormal;
		StopClimbing();
		Launch(Away * (95.0f * S) + FVector(0.0f, 0.0f, MinHopZVelocity));
		return;
	}
	bChargingJump = true;
	JumpChargeElapsed = 0.0f;
	LeapChargeAlpha = 0.0f;
}

void UBBRatMovementComponent::ReleaseJumpCharge()
{
	if (!bChargingJump) { return; }
	const float Ratio = LeapChargeAlpha;
	bChargingJump = false;
	JumpChargeElapsed = 0.0f;
	LeapChargeAlpha = 0.0f;

	if (bIsStunned) { return; }
	if (TryStartClimbing()) { return; }

	if (TimeSinceGrounded <= CoyoteTime)
	{
		ExecuteRatJump(Ratio);
	}
	else
	{
		JumpBufferRemaining = JumpBufferTime;
	}
}

void UBBRatMovementComponent::ExecuteRatJump(float ChargeRatio)
{
	if (bIsFlattened && !CanUnflatten()) { return; }

	const float RelicScale = bIsCarryingRelic ? 0.78f : 1.0f;
	const float LaunchZ = FMath::Lerp(MinHopZVelocity, MaxChargedLeapZVelocity, ChargeRatio) * RelicScale;
	const FVector Fwd = GetCharacterOwner() ? GetCharacterOwner()->GetActorForwardVector() : FVector::ForwardVector;
	const float FwdBoost = FMath::Lerp(30.0f * S, 92.0f * S, ChargeRatio) * RelicScale;

	FVector LaunchVel = Velocity;
	LaunchVel.Z = LaunchZ;
	LaunchVel += Fwd * FwdBoost;
	Launch(LaunchVel);
	TimeSinceGrounded = CoyoteTime + 0.1f;
}

bool UBBRatMovementComponent::ProbeWall(const FVector& From, const FVector& Dir, float Reach, FHitResult& OutHit) const
{
	// A fat probe also finds thin things: shelf posts, pipes, cage wire
	FCollisionQueryParams Params(SCENE_QUERY_STAT(RatClimbProbe), false, GetCharacterOwner());
	if (!GetWorld()->SweepSingleByChannel(OutHit, From, From + Dir * Reach, FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeSphere(1.2f * S), Params)) { return false; }
	if (OutHit.bStartPenetrating || FMath::Abs(OutHit.ImpactNormal.Z) > 0.55f) { return false; }
	const bool bTagged = (OutHit.GetActor() && OutHit.GetActor()->ActorHasTag(FName("Climbable")))
		|| (OutHit.GetComponent() && OutHit.GetComponent()->ComponentHasTag(FName("Climbable")));
	return bTagged;
}

bool UBBRatMovementComponent::FindClimbSurface(FHitResult& OutHit) const
{
	const ACharacter* Char = GetCharacterOwner();
	if (!Char || !GetWorld() || bIsCarryingRelic || bIsFlattened || bIsStunned || bIsClimbing || bIsMantling || Stamina < 0.12f) { return false; }
	const FVector Fwd = Char->GetActorForwardVector();
	// The alley door is something to crawl under: holding forward there must not start a climb
	const FVector L = Char->GetActorLocation() / S;
	if (L.X > 325.0f && L.X < 400.0f && FMath::Abs(L.Y) < 48.0f && L.Z < 20.0f && Fwd.X > 0.4f) { return false; }
	return ProbeWall(Char->GetActorLocation(), Fwd, 11.0f * S, OutHit) && FVector::DotProduct(-OutHit.ImpactNormal, Fwd) > 0.55f;
}

void UBBRatMovementComponent::BeginClimb(const FHitResult& Hit)
{
	ClimbWallNormal = Hit.ImpactNormal.GetSafeNormal();
	bIsClimbing = true;
	bChargingJump = false;
	WallPushTime = 0.0f;
	bOrientRotationToMovement = false;
	BrakingDecelerationFlying = 700.0f * S;
	SetMovementMode(MOVE_Flying);
	Velocity = FVector::ZeroVector;
}

bool UBBRatMovementComponent::TryStartClimbing()
{
	FHitResult Hit;
	if (ClimbCooldown > 0.0f || !FindClimbSurface(Hit)) { return false; }
	BeginClimb(Hit);
	return true;
}

void UBBRatMovementComponent::StopClimbing()
{
	if (bIsClimbing || bIsMantling)
	{
		bIsClimbing = false;
		bIsMantling = false;
		ClimbCooldown = 0.45f;
		bOrientRotationToMovement = true;
		SetMovementMode(MOVE_Falling);
	}
}

FVector UBBRatMovementComponent::GetClimbUp() const
{
	return FVector::VectorPlaneProject(FVector::UpVector, ClimbWallNormal).GetSafeNormal();
}

FVector UBBRatMovementComponent::GetClimbRight() const
{
	return FVector::CrossProduct(GetClimbUp(), -ClimbWallNormal).GetSafeNormal();
}

bool UBBRatMovementComponent::TryMantle()
{
	ACharacter* Char = GetCharacterOwner();
	const FVector Loc = Char->GetActorLocation();
	const FVector In = FVector(-ClimbWallNormal.X, -ClimbWallNormal.Y, 0.0f).GetSafeNormal();
	FCollisionQueryParams Params(SCENE_QUERY_STAT(RatMantle), false, Char);

	for (const float Depth : { 5.0f, 8.0f, 2.5f, 1.0f })	// the last two: a narrow lip with something standing on it
	{
		const FVector P = Loc + In * (ClimbWallDistance + Depth * S);
		FHitResult Top;
		if (!GetWorld()->LineTraceSingleByChannel(Top, P + FVector(0.0f, 0.0f, 16.0f * S), P - FVector(0.0f, 0.0f, 6.0f * S), ECC_WorldStatic, Params)) { continue; }
		if (Top.bStartPenetrating || Top.ImpactNormal.Z < GetWalkableFloorZ()) { continue; }
		const FVector End = Top.ImpactPoint + FVector(0.0f, 0.0f, StandingHalfHeight + 0.4f * S);
		if (GetWorld()->OverlapBlockingTestByChannel(End, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(StandingRadius * 0.9f, StandingHalfHeight * 0.95f), Params)) { continue; }
		MantleStart = Loc;
		MantleEnd = End;
		MantleAlpha = 0.0f;
		bIsMantling = true;
		Velocity = FVector::ZeroVector;
		return true;
	}
	return false;
}

void UBBRatMovementComponent::UpdateClimbing(float DeltaTime)
{
	ACharacter* Char = GetCharacterOwner();
	if (!Char || !GetWorld() || bIsCarryingRelic || bIsStunned) { StopClimbing(); return; }

	if (bIsMantling)
	{
		// Up first, then over the edge
		MantleAlpha = FMath::Min(1.0f, MantleAlpha + DeltaTime / 0.42f);
		const float Up = FMath::InterpEaseOut(0.0f, 1.0f, FMath::Clamp(MantleAlpha / 0.65f, 0.0f, 1.0f), 2.0f);
		const float In = FMath::SmoothStep(0.35f, 1.0f, MantleAlpha);
		FVector P = FMath::Lerp(MantleStart, MantleEnd, In);
		P.Z = FMath::Lerp(MantleStart.Z, MantleEnd.Z, Up);
		Char->SetActorLocation(P, false);
		Velocity = FVector::ZeroVector;
		if (MantleAlpha >= 1.0f)
		{
			bIsMantling = false;
			bIsClimbing = false;
			ClimbCooldown = 0.3f;
			bOrientRotationToMovement = true;
			SetMovementMode(MOVE_Walking);
		}
		return;
	}

	Stamina = FMath::Max(0.0f, Stamina - (Velocity.Size() > 3.0f * S ? 0.085f : 0.03f) * DeltaTime);
	if (bWantsFlatten || Stamina <= 0.01f) { StopClimbing(); return; }

	const FVector Loc = Char->GetActorLocation();
	const FVector Wish = GetCurrentAcceleration().GetSafeNormal();
	FHitResult Hit;

	// Inside corner: something climbable blocks the way sideways
	const FVector Side = Wish - ClimbWallNormal * FVector::DotProduct(Wish, ClimbWallNormal) - FVector::UpVector * Wish.Z;
	if (Side.Size() > 0.5f && ProbeWall(Loc, Side.GetSafeNormal(), 5.5f * S, Hit)) { ClimbWallNormal = Hit.ImpactNormal.GetSafeNormal(); }
	else if (ProbeWall(Loc, -ClimbWallNormal, 13.0f * S, Hit))
	{
		ClimbWallNormal = FMath::VInterpNormalRotationTo(ClimbWallNormal, Hit.ImpactNormal.GetSafeNormal(), DeltaTime, 540.0f);
		const float Dist = FVector::DotProduct(Loc - Hit.ImpactPoint, ClimbWallNormal);
		const float Fix = FMath::Clamp(ClimbWallDistance - Dist, -60.0f * S * DeltaTime, 60.0f * S * DeltaTime);
		FHitResult MoveHit;
		SafeMoveUpdatedComponent(ClimbWallNormal * Fix, UpdatedComponent->GetComponentQuat(), true, MoveHit);
	}
	else
	{
		if (!TryMantle()) { StopClimbing(); }
		return;
	}

	if (!Wish.IsNearlyZero())
	{
		// Never crawl off the edge of the surface: haul over the top, otherwise stop there
		if (Wish.Z > 0.3f && !ProbeWall(Loc + GetClimbUp() * (5.5f * S), -ClimbWallNormal, 13.0f * S, Hit) && TryMantle()) { return; }
		if (!ProbeWall(Loc + Wish * (4.5f * S), -ClimbWallNormal, 13.0f * S, Hit))
		{
			Velocity = FVector::ZeroVector;
			Acceleration = FVector::ZeroVector;
		}
		// Back on the ground
		if (Wish.Z < -0.3f)
		{
			FCollisionQueryParams Params(SCENE_QUERY_STAT(RatClimbFloor), false, Char);
			if (GetWorld()->LineTraceSingleByChannel(Hit, Loc, Loc - FVector(0.0f, 0.0f, StandingHalfHeight + 1.0f * S), ECC_WorldStatic, Params)) { StopClimbing(); return; }
		}
	}
	Velocity -= ClimbWallNormal * FVector::DotProduct(Velocity, ClimbWallNormal);
	Char->SetActorRotation(FMath::RInterpTo(Char->GetActorRotation(), FRotator(0.0f, (-ClimbWallNormal).Rotation().Yaw, 0.0f), DeltaTime, 14.0f));
}

bool UBBRatMovementComponent::TryLedgeScramble()
{
	ACharacter* OwnerChar = GetCharacterOwner();
	if (!OwnerChar || !GetWorld() || bIsFlattened) { return false; }

	const FVector Loc = OwnerChar->GetActorLocation();
	const FVector Fwd = OwnerChar->GetActorForwardVector();
	FCollisionQueryParams Params(SCENE_QUERY_STAT(RatLedgeScramble), false, OwnerChar);

	FHitResult WallHit;
	const FVector ChestStart = Loc + FVector(0.0f, 0.0f, 2.0f * S);
	if (!GetWorld()->LineTraceSingleByChannel(WallHit, ChestStart, ChestStart + Fwd * (9.5f * S), ECC_WorldStatic, Params))
	{
		return false;
	}

	FHitResult TopHit;
	const FVector TopProbeStart = WallHit.ImpactPoint + Fwd * (5.0f * S) + FVector(0.0f, 0.0f, 18.0f * S);
	const FVector TopProbeEnd = WallHit.ImpactPoint + Fwd * (5.0f * S) + FVector(0.0f, 0.0f, -2.0f * S);
	if (GetWorld()->LineTraceSingleByChannel(TopHit, TopProbeStart, TopProbeEnd, ECC_WorldStatic, Params))
	{
		if (TopHit.ImpactNormal.Z > 0.72f)
		{
			const float LipDeltaZ = TopHit.ImpactPoint.Z - (Loc.Z - StandingHalfHeight);
			if (LipDeltaZ > 3.0f * S && LipDeltaZ <= 19.0f * S)
			{
				const float EffG = 980.0f * GravityScale;
				const FVector Boost = Fwd * (45.0f * S) + FVector(0.0f, 0.0f, FMath::Sqrt(2.0f * EffG * (LipDeltaZ + 4.5f * S)));
				Velocity.X = Boost.X;
				Velocity.Y = Boost.Y;
				Velocity.Z = FMath::Max(Velocity.Z, Boost.Z);
				return true;
			}
		}
	}
	return false;
}

void UBBRatMovementComponent::ApplyExternalWindPush(const FVector& WindForce, float DeltaTime)
{
	const float DragScale = bIsFlattened ? 0.12f : 1.0f;
	Velocity += WindForce * DragScale * DeltaTime;
}

void UBBRatMovementComponent::UpdateGaitTier()
{
	const float SpeedCm = Velocity.Size2D() / S;
	if (SpeedCm < 2.2f) { CurrentGait = ERatGaitTier::Idle; }
	else if (SpeedCm < 22.0f) { CurrentGait = ERatGaitTier::Creep; }
	else if (SpeedCm < 46.0f) { CurrentGait = ERatGaitTier::Walk; }
	else if (SpeedCm < 92.0f) { CurrentGait = ERatGaitTier::Trot; }
	else if (SpeedCm < 135.0f) { CurrentGait = ERatGaitTier::Gallop; }
	else { CurrentGait = ERatGaitTier::FullBound; }
}

void UBBRatMovementComponent::UpdateSlopeTelemetry()
{
	if (CurrentFloor.bBlockingHit && GetCharacterOwner())
	{
		const FVector Fwd = GetCharacterOwner()->GetActorForwardVector();
		const FVector N = CurrentFloor.HitResult.ImpactNormal;
		const float Dot = FVector::DotProduct(Fwd, N);
		GroundSlopePitchDeg = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(-Dot, -0.8f, 0.8f)));
	}
	else
	{
		GroundSlopePitchDeg = FMath::FInterpTo(GroundSlopePitchDeg, 0.0f, GetWorld() ? GetWorld()->GetDeltaSeconds() : 0.016f, 8.0f);
	}
}
