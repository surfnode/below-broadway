#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBPrologueActors.generated.h"

class UStaticMeshComponent;
class USkeletalMeshComponent;
class USphereComponent;
class UBoxComponent;
class USpotLightComponent;
class UPointLightComponent;
class UAnimSequence;
class ABBRatPawn;

UENUM(BlueprintType)
enum class EBBInteractType : uint8
{
	DrinkWater		UMETA(DisplayName = "Drink Water"),
	EatCracker		UMETA(DisplayName = "Nibble Cracker"),
	CurlWarmSleeve	UMETA(DisplayName = "Curl Against Pops' Warm Sleeve"),
	NudgeColdHand	UMETA(DisplayName = "Nudge Pops' Wrist"),
	Crumb			UMETA(DisplayName = "Hidden Crumb (collected by touch)")
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnBBInteractTriggered, ABBInteractableActor*, Actor, ABBRatPawn*, Rat);

UCLASS()
class BELOWBROADWAY_API ABBInteractableActor : public AActor
{
	GENERATED_BODY()

public:
	ABBInteractableActor();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	/** Warm pulse that marks a usable thing in the world */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Interact")
	TObjectPtr<UPointLightComponent> Glow;

	/** Drop onto whatever surface is below at start (pickups placed on shelves and crates) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interact")
	bool bSnapToSurface = false;

	bool IsCrumb() const { return InteractType == EBBInteractType::Crumb; }
	void SetAvailable(bool bAvailable);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Interact")
	TObjectPtr<UStaticMeshComponent> VisualMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Interact")
	TObjectPtr<USphereComponent> TriggerSphere;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interact")
	EBBInteractType InteractType = EBBInteractType::DrinkWater;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interact")
	FString ActionLabel = TEXT("Drink");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interact")
	float InteractRadius = 26.0f * 5.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interact")
	bool bEnabled = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interact")
	bool bSingleUse = false;

	UPROPERTY(BlueprintReadOnly, Category = "Interact")
	bool bUsed = false;

	UPROPERTY(BlueprintAssignable, Category = "Interact")
	FOnBBInteractTriggered OnInteractTriggered;

	UFUNCTION(BlueprintCallable, Category = "Interact")
	void TriggerInteract(ABBRatPawn* Rat);
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnBBZoneEntered, FName, ZoneId, ABBRatPawn*, Rat);

UCLASS()
class BELOWBROADWAY_API ABBZoneTriggerActor : public AActor
{
	GENERATED_BODY()

public:
	ABBZoneTriggerActor();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Zone")
	TObjectPtr<UBoxComponent> TriggerBox;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Zone")
	FName ZoneId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Zone")
	bool bTriggerOnce = true;

	UPROPERTY(BlueprintReadOnly, Category = "Zone")
	bool bTriggered = false;

	UPROPERTY(BlueprintAssignable, Category = "Zone")
	FOnBBZoneEntered OnZoneEntered;

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void HandleOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};

UCLASS()
class BELOWBROADWAY_API ABBCagedRatActor : public AActor
{
	GENERATED_BODY()

public:
	ABBCagedRatActor();

	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Rat")
	TObjectPtr<USkeletalMeshComponent> RatMesh;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rat")
	float PhaseOffset = 0.0f;
};

/** A skinned person playing one baked performance (path, footsteps and acting are authored in Source_Gen/scripts/human.py). */
UCLASS()
class BELOWBROADWAY_API ABBHumanBootActor : public AActor
{
	GENERATED_BODY()

public:
	ABBHumanBootActor();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Human")
	TObjectPtr<USkeletalMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Human")
	TObjectPtr<USpotLightComponent> FlashlightCone;

	/** Mesh name under /Game/Mesh, e.g. HumanEMTA */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Human")
	FString HumanName = TEXT("HumanEMTA");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Human")
	FString StepSoundPath = TEXT("/Game/Audio/SFX_EMTBootThud.SFX_EMTBootThud");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Human")
	bool bEnableFlashlight = true;

	/** Stay visible in the idle loop until the performance starts */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Human")
	bool bIdleBeforePerformance = false;

	UFUNCTION(BlueprintCallable, Category = "Human")
	void StartPerformance();

	UFUNCTION(BlueprintCallable, Category = "Human")
	void ResetPerformance();

	bool IsPerforming() const { return bIsPerforming; }

	/** 0..1: how squarely the torch beam is on the rat right now, with cover taken into account */
	float GetBeamExposure(const ABBRatPawn* Rat) const;

	UPROPERTY(BlueprintReadOnly, Category = "Human")
	bool bIsPerforming = false;

private:
	void UpdateFoot(int32 Index, float DeltaTime);

	UPROPERTY(Transient) TObjectPtr<UAnimSequence> PerformAnim;
	UPROPERTY(Transient) TObjectPtr<UAnimSequence> IdleAnim;
	UPROPERTY(VisibleAnywhere, Category = "Human") TObjectPtr<USphereComponent> FootBlocker[2];

	float Elapsed = 0.0f;
	FVector LastFoot[2] = { FVector::ZeroVector, FVector::ZeroVector };
	bool bFootMoving[2] = { false, false };
};
