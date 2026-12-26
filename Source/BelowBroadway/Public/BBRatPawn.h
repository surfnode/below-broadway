#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameplayTagContainer.h"
#include "BBTypes.h"
#include "BBRatPawn.generated.h"

class UBBRatMovementComponent;
class UBBRatCineCameraComponent;
class UBBBiologicalSensoryComponent;
class UBBXboxTactileComponent;
class UBBRelicCarryComponent;
class UBBGnawComponent;
class UInputMappingContext;
class UInputAction;
class UAnimSequence;
class USoundBase;
class ABBInteractableActor;
class ABBPrologueDirector;
struct FInputActionValue;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnRatContextInteract, ABBInteractableActor*, Target);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnRatNoiseEmitted, float, NoiseRadius);

UCLASS()
class BELOWBROADWAY_API ABBRatPawn : public ACharacter
{
	GENERATED_BODY()

public:
	ABBRatPawn(const FObjectInitializer& ObjectInitializer);

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

	// ---- Core Modular Components ----
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Rat|Components")
	TObjectPtr<UBBRatCineCameraComponent> MacroCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Rat|Components")
	TObjectPtr<UBBBiologicalSensoryComponent> SensoryComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Rat|Components")
	TObjectPtr<UBBXboxTactileComponent> TactileComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Rat|Components")
	TObjectPtr<UBBRelicCarryComponent> CarryComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Rat|Components")
	TObjectPtr<UBBGnawComponent> GnawComp;

	// ---- Gameplay Tags & Biomechanical State ----
	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	FGameplayTagContainer ActiveTags;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsDrinking = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsCurledResting = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsLungeBiting = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsSidleShoving = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	bool bIsUprightBoxing = false;

	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	FString CurrentDiegeticHint;

	/** What the prompt drawn in the world belongs to, its key, and what it does */
	UPROPERTY(BlueprintReadOnly, Category = "Rat|State")
	TObjectPtr<AActor> PromptActor;
	FString PromptKeyboard, PromptPad, PromptText;
	float PromptProgress = -1.0f;

	UPROPERTY(BlueprintAssignable, Category = "Rat|Events")
	FOnRatContextInteract OnContextInteract;

	UPROPERTY(BlueprintAssignable, Category = "Rat|Events")
	FOnRatNoiseEmitted OnNoiseEmitted;

	// ---- Helpers ----
	UFUNCTION(BlueprintPure, Category = "Rat")
	UBBRatMovementComponent* GetRatMovement() const;

	UFUNCTION(BlueprintCallable, Category = "Rat")
	void ApplyStun(float Duration);

	UFUNCTION(BlueprintCallable, Category = "Rat")
	void TriggerDrinkAction(float Duration = 1.6f);

	UFUNCTION(BlueprintCallable, Category = "Rat")
	void TriggerCurlRest(bool bEnable);

	void TriggerEatAction(float Duration = 1.0f);

	UFUNCTION(BlueprintCallable, Category = "Rat")
	void ApplyVibrationImpulse(float LowFreq, float HighFreq, float CamShake, float PanicBoost);

	UFUNCTION(BlueprintPure, Category = "Rat")
	ABBInteractableActor* FindNearestInteractable() const;

protected:
	void BuildRuntimeInputMapping();
	void LoadProceduralAssets();
	void SyncGameplayTags();
	void UpdateAnimationDriver(float DeltaTime);
	void UpdateDiegeticHint();
	void PlayClipIfChanged(FName ClipKey, bool bLooping = true, float PlayRate = 1.0f);

	// Input Handlers
	void OnMove(const FInputActionValue& Value);
	void OnMoveCompleted(const FInputActionValue& Value);
	void OnLook(const FInputActionValue& Value);
	void OnZoom(const FInputActionValue& Value);
	void OnJumpStarted(const FInputActionValue& Value);
	void OnJumpCompleted(const FInputActionValue& Value);
	void OnFlattenStarted(const FInputActionValue& Value);
	void OnFlattenCompleted(const FInputActionValue& Value);
	void OnSprintStarted(const FInputActionValue& Value);
	void OnSprintCompleted(const FInputActionValue& Value);
	void OnScentFocusTriggered(const FInputActionValue& Value);
	void OnScentFocusCompleted(const FInputActionValue& Value);
	void OnJawStarted(const FInputActionValue& Value);
	void OnJawCompleted(const FInputActionValue& Value);
	void OnContextStarted(const FInputActionValue& Value);
	void OnDropRelicStarted(const FInputActionValue& Value);
	void OnSwapCarryOrShakeStarted(const FInputActionValue& Value);
	void OnBoxGuardStarted(const FInputActionValue& Value);
	void OnBoxGuardCompleted(const FInputActionValue& Value);
	void OnSidleShoveStarted(const FInputActionValue& Value);
	void OnDebugScene1(const FInputActionValue& Value);
	void OnDebugScene2(const FInputActionValue& Value);
	void OnDebugScene3(const FInputActionValue& Value);
	void OnToggleControlsHint(const FInputActionValue& Value);

	UFUNCTION()
	void HandleGnawBite(class ABBGnawableActor* Target, bool bBroke);

	UFUNCTION()
	void HandleCarryChanged(class ABBRelicActor* Item, bool bPickedUp);

private:
	// Runtime Enhanced Input Objects
	UPROPERTY(Transient) TObjectPtr<UInputMappingContext> IMC_RatCore;
	float SqueezeExcess = 0.0f;
	float WallBlend = 0.0f;
	FVector ClimbHeading = FVector::UpVector;

	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Move;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Look;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Zoom;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Jump;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Flatten;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Sprint;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_ScentFocus;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Jaw;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Context;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_DropRelic;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_SwapCarry;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_BoxGuard;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_SidleShove;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Debug1;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Debug2;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_Debug3;
	UPROPERTY(Transient) TObjectPtr<UInputAction> IA_ToggleHelp;

	// Loaded procedural AnimSequences
	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<UAnimSequence>> AnimClips;

	// Loaded procedural SFX
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxGnaw;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxLatchSnap;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxRingClink;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxScurry;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxShavingsRustle;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxSniff;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxRatChirp;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxWaterLap;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxEat;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SfxClaw;

	FName ActiveClipKey = NAME_None;
	float StunTimer = 0.0f;
	float DrinkTimer = 0.0f;
	float ActionAnimTimer = 0.0f;
	float FootstepSoundTimer = 0.0f;
	float SniffSoundTimer = 0.0f;
	float IdleLifeTimer = 2.5f;
};
