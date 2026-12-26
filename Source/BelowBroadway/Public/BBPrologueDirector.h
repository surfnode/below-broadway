#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBTypes.h"
#include "BBPrologueActors.h"
#include "BBPrologueDirector.generated.h"

class ABBRatPawn;
class ABBGnawableActor;
class ABBRelicActor;
class ABBInteractableActor;
class ABBZoneTriggerActor;
class ABBHumanBootActor;
class UPointLightComponent;
class USpotLightComponent;
class UAudioComponent;
class USoundBase;
class USoundAttenuation;

/**
 * Orchestrates Prologue: The Cage (Scenes 0.1 Fluorescent Wire -> 0.2 Four Inches Off the Tile ->
 * 0.3 Cold Hands -> Playable Curb-Drain Title Card) with zero cutscene lockouts.
 */
UCLASS()
class BELOWBROADWAY_API ABBPrologueDirector : public AActor
{
	GENERATED_BODY()

public:
	ABBPrologueDirector();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	UPROPERTY(BlueprintReadOnly, Category = "Prologue")
	EPrologueScene CurrentScene = EPrologueScene::Scene01_FluorescentWire;

	// ---- Spawn Anchors (set by level builder) ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Spawns")
	FTransform Spawn01_Cage;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Spawns")
	FTransform Spawn02_Overhang;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Spawns")
	FTransform Spawn03_ColdHands;

	// ---- Per-scene exposure (EV) ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Look")
	float Exposure01 = 0.6f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Look")
	float Exposure02 = 0.9f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Look")
	float Exposure03 = 1.3f;

	// ---- Scene 0.1 References ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene01")
	TObjectPtr<ABBGnawableActor> CageCornerLatch;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene01")
	TObjectPtr<ABBHumanBootActor> StockWorker;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene01")
	TObjectPtr<AActor> FluorescentLightActor;

	// ---- Scene 0.2 References ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene02")
	TObjectPtr<ABBRelicActor> DroppedBreadCrust;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene02")
	TObjectPtr<AActor> BusHeadlightActor;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene02")
	TObjectPtr<AActor> BusBodyActor;

	// ---- Scene 0.3 References ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	TObjectPtr<ABBRelicActor> PopsWeddingBand;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	TObjectPtr<ABBHumanBootActor> EMTBootPatrolA;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	TObjectPtr<ABBHumanBootActor> EMTBootPatrolB;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	TObjectPtr<AActor> EMTRedStrobeActor;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	TObjectPtr<AActor> EMTBlueStrobeActor;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	TObjectPtr<AActor> AmbulanceActor;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	FVector RelicSkitterStart = FVector(6045.0f, -15.0f, 3.0f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue|Scene03")
	FVector RelicSkitterEnd = FVector(6150.0f, 65.0f, 1.0f);

	UFUNCTION(BlueprintCallable, Category = "Prologue")
	void StartScene(EPrologueScene Scene);

	// ---- Challenge state, read by the HUD ----
	/** Scene 1: how loud the gnawing has been. Full = the stock worker comes to look */
	UPROPERTY(BlueprintReadOnly, Category = "Prologue|Challenge") float NoiseLevel = 0.0f;
	/** Scene 3: how much of the rat the torch has seen. Full = spotted */
	UPROPERTY(BlueprintReadOnly, Category = "Prologue|Challenge") float DetectionLevel = 0.0f;
	UPROPERTY(BlueprintReadOnly, Category = "Prologue|Challenge") int32 CrumbsFound = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Prologue|Challenge") int32 CrumbsTotal = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Prologue|Challenge") int32 TimesCaught = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Prologue|Challenge") FString Banner;
	UPROPERTY(BlueprintReadOnly, Category = "Prologue|Challenge") bool bBannerDanger = false;
	float BannerTimer = 0.0f;

	/** What to do now, and where. Returns false when there is nothing to point at */
	bool GetObjective(FString& OutText, FVector& OutLocation) const;

protected:
	void BindWorldActors();
	void UpdateScene01(float DeltaTime);
	void UpdateScene02(float DeltaTime);
	void UpdateScene03(float DeltaTime);
	void TriggerFadeTransition(EPrologueScene NextScene, float FadeOutSecs = 1.4f);
	void ShowMuffledSubtitle(const FString& Line, float Duration);
	void ShowBanner(const FString& Text, float Duration, bool bDanger);
	void UpdateCrumbs();
	void ResetPickups(EPrologueScene Scene);
	ABBInteractableActor* FindInteract(EBBInteractType Type) const;
	/** Voice line from a character's head (or 2D when Speaker is null), with a named subtitle */
	void Say(const TCHAR* Line, const TCHAR* Speaker, const TCHAR* Subtitle, AActor* From, FName Bone = NAME_None);
	void PlayAt(const TCHAR* Sfx, const FVector& Loc, float Volume = 1.0f);
	void SendWorker();
	void StartBus();
	void RatCaught(float Stun);
	void StopAmbientLoop();
	void StartAmbientLoop(const TCHAR* SoundAssetPath, float Volume = 0.55f);

	UFUNCTION()
	void HandleLatchProgress(ABBGnawableActor* Target, float RemainingRatio);

	UFUNCTION()
	void HandleLatchBroken(ABBGnawableActor* Target);

	UFUNCTION()
	void HandleRatNoise(float NoiseRadius);

	UFUNCTION()
	void HandleInteractTriggered(ABBInteractableActor* Actor, ABBRatPawn* Rat);

	UFUNCTION()
	void HandleZoneEntered(FName ZoneId, ABBRatPawn* Rat);

	UFUNCTION()
	void HandleCarryChanged(ABBRelicActor* Item, bool bPickedUp);

private:
	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> AmbientAudioComp;

	// Scene 0.1 state
	bool bWorkerEventTriggered = false;
	bool bWorkerDangerWindow = false;
	bool bCaughtThisVisit = false;
	float SceneTime = 0.0f;

	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> VoiceAttenuation;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> VoiceComp;
	float WorkerEventTimer = 0.0f;
	float FlickerTime = 0.0f;

	// Scene 0.2 state
	bool bDrankWater = false;
	bool bBusTriggered = false;
	float BusTimer = 0.0f;
	bool bCurledWithPops = false;

	// Scene 0.3 state
	bool bColdHandNudged = false;
	bool bEMTActive = false;
	bool bRelicSkittered = false;
	bool bTitleCardShown = false;
	float EMTTimer = 0.0f;
	float StrobeTime = 0.0f;

	// Fade state machine
	bool bPendingTransition = false;
	EPrologueScene PendingScene = EPrologueScene::Scene01_FluorescentWire;
	float TransitionTimer = 0.0f;

	// Scene 0.2 challenge
	bool bFedPops = false;
	bool bBlownThisBus = false;
	float NextBusTimer = 0.0f;
	FTransform CrustHome;

	// Scene 0.3 challenge
	float SpottedGrace = 0.0f;
};
