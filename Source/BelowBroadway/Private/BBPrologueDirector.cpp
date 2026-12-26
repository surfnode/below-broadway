#include "BBPrologueDirector.h"
#include "BBPrologueActors.h"
#include "BBRatPawn.h"
#include "BBRatMovementComponent.h"
#include "BBRatCineCameraComponent.h"
#include "BBBiologicalSensoryComponent.h"
#include "BBGnawableActor.h"
#include "BBRelicActor.h"
#include "BBRelicCarryComponent.h"
#include "BBCampaignSubsystem.h"
#include "BBHUD.h"
#include "BelowBroadway.h"

#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Components/AudioComponent.h"
#include "Components/LightComponent.h"
#include "Engine/Light.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundAttenuation.h"

namespace
{
	// Seconds into HumanWorker's Perform clip when his palm lands (printed by Source_Gen/scripts/human.py)
	constexpr float WorkerSlapTime = 6.49f;
	constexpr float DirS = BBTags::StageScale;
	constexpr float StageX2 = 15000.0f, StageX3 = 45000.0f;

	int32 SceneOfX(float X) { return X < 10000.0f ? 0 : (X < 30000.0f ? 1 : 2); }

	struct FTimedLine { float Time; int32 Who; const TCHAR* Wav; const TCHAR* Text; };
	// Seconds after the nudge. Who: 0 = older medic with the torch, 1 = younger medic
	const FTimedLine EmtLines[] = {
		{ 3.4f, 0, TEXT("VO_EMTA_OverHere"), TEXT("Over here. By the wall.") },
		{ 6.2f, 1, TEXT("VO_EMTB_Sir"), TEXT("Sir? Sir, can you hear me?") },
		{ 12.6f, 1, TEXT("VO_EMTB_NoPulse"), TEXT("No pulse. He's cold. Probably been a couple hours.") },
		{ 18.0f, 0, TEXT("VO_EMTA_Pockets"), TEXT("Check his pockets for an I.D.") },
		{ 21.5f, 1, TEXT("VO_EMTB_Nothing"), TEXT("Nothing. Nobody even called him in.") },
		{ 26.0f, 0, TEXT("VO_EMTA_CallIt"), TEXT("Alright. Call it. Four fifty-two A.M.") },
	};
}

ABBPrologueDirector::ABBPrologueDirector()
{
	PrimaryActorTick.bCanEverTick = true;

	// Default 5x stage-scaled scene anchors inside L_Prologue_TheCage
	constexpr float S = BBTags::StageScale;
	Spawn01_Cage = FTransform(FRotator(0.0f, 26.0f, 0.0f), FVector(0.0f * S, 2.0f * S, 94.5f * S));
	Spawn02_Overhang = FTransform(FRotator(0.0f, -135.0f, 0.0f), FVector(15000.0f + 308.0f * S, 112.0f * S, 22.0f * S));
	Spawn03_ColdHands = FTransform(FRotator(0.0f, -135.0f, 0.0f), FVector(45000.0f + 308.0f * S, 112.0f * S, 22.0f * S));
}

void ABBPrologueDirector::BeginPlay()
{
	Super::BeginPlay();

	if (BusHeadlightActor)
	{
		BusHeadlightActor->SetActorHiddenInGame(true);
	}
	if (PopsWeddingBand)
	{
		PopsWeddingBand->SetActorHiddenInGame(true);
	}
	if (BusBodyActor) { BusBodyActor->SetActorHiddenInGame(true); }

	VoiceAttenuation = NewObject<USoundAttenuation>(this);
	VoiceAttenuation->Attenuation.bAttenuate = true;
	VoiceAttenuation->Attenuation.bSpatialize = true;
	VoiceAttenuation->Attenuation.AttenuationShapeExtents = FVector(260.0f * DirS, 0.0f, 0.0f);
	VoiceAttenuation->Attenuation.FalloffDistance = 1100.0f * DirS;
	if (DroppedBreadCrust) { CrustHome = DroppedBreadCrust->GetActorTransform(); }

	BindWorldActors();
	StartScene(EPrologueScene::Scene01_FluorescentWire);
}

void ABBPrologueDirector::BindWorldActors()
{
	if (!GetWorld())
	{
		return;
	}

	if (ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0)))
	{
		Rat->OnNoiseEmitted.AddUniqueDynamic(this, &ABBPrologueDirector::HandleRatNoise);
		if (Rat->CarryComp)
		{
			Rat->CarryComp->OnCarryStateChanged.AddUniqueDynamic(this, &ABBPrologueDirector::HandleCarryChanged);
		}
	}

	if (!CageCornerLatch)
	{
		TActorIterator<ABBGnawableActor> It(GetWorld());
		if (It)
		{
			CageCornerLatch = *It;
		}
	}
	if (CageCornerLatch)
	{
		CageCornerLatch->OnGnawProgress.AddUniqueDynamic(this, &ABBPrologueDirector::HandleLatchProgress);
		CageCornerLatch->OnGnawBroken.AddUniqueDynamic(this, &ABBPrologueDirector::HandleLatchBroken);
	}

	for (TActorIterator<ABBInteractableActor> It(GetWorld()); It; ++It)
	{
		It->OnInteractTriggered.AddUniqueDynamic(this, &ABBPrologueDirector::HandleInteractTriggered);
	}
	for (TActorIterator<ABBZoneTriggerActor> It(GetWorld()); It; ++It)
	{
		It->OnZoneEntered.AddUniqueDynamic(this, &ABBPrologueDirector::HandleZoneEntered);
	}
}

void ABBPrologueDirector::StartScene(EPrologueScene Scene)
{
	CurrentScene = Scene;
	bPendingTransition = false;
	StopAmbientLoop();

	ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	ABBHUD* HUD = PC ? Cast<ABBHUD>(PC->GetHUD()) : nullptr;

	if (HUD)
	{
		HUD->SetTitleCardVisible(Scene == EPrologueScene::TitleCard);
		HUD->StartFadeFromBlack(1.6f);
	}

	if (Rat)
	{
		Rat->TriggerCurlRest(false);
		if (Rat->MacroCamera) { Rat->MacroCamera->SetTitleCardMode(Scene == EPrologueScene::TitleCard);
			Rat->MacroCamera->SceneExposureBias = (Scene == EPrologueScene::Scene01_FluorescentWire) ? Exposure01
				: (Scene == EPrologueScene::Scene02_FourInchesTile) ? Exposure02 : Exposure03;
		}
		if (Rat->SensoryComp) { Rat->SensoryComp->SetAmbientThreatPanicFloor(0.0f); }
	}

	// Reset zone triggers for re-playability
	for (TActorIterator<ABBZoneTriggerActor> It(GetWorld()); It; ++It)
	{
		It->bTriggered = false;
	}
	for (TActorIterator<ABBInteractableActor> It(GetWorld()); It; ++It)
	{
		if (!It->IsCrumb()) { It->SetAvailable(true); }
	}
	SceneTime = 0.0f;
	NoiseLevel = DetectionLevel = SpottedGrace = BannerTimer = 0.0f;
	if (VoiceComp) { VoiceComp->Stop(); VoiceComp = nullptr; }
	ShowMuffledSubtitle(FString(), 0.0f);
	if (Scene != EPrologueScene::TitleCard) { ResetPickups(Scene); }

	switch (Scene)
	{
	case EPrologueScene::Scene01_FluorescentWire:
		TimesCaught = 0;
		bWorkerEventTriggered = false;
		bWorkerDangerWindow = false;
		WorkerEventTimer = 0.0f;
		if (CageCornerLatch) { CageCornerLatch->ResetGnawable(); }
		if (StockWorker) { StockWorker->ResetPerformance(); }
		if (Rat)
		{
			if (Rat->CarryComp && Rat->CarryComp->IsCarryingAnyItem()) { Rat->CarryComp->DropHeldItem(); }
			Rat->SetActorTransform(Spawn01_Cage, false, nullptr, ETeleportType::TeleportPhysics);
			if (PC) { PC->SetControlRotation(Spawn01_Cage.Rotator()); }
			if (UBBRatMovementComponent* Move = Rat->GetRatMovement()) { Move->Hydration = 0.85f; Move->Stamina = 1.0f; }
		}
		StartAmbientLoop(TEXT("/Game/Audio/SFX_FluorescentBuzz.SFX_FluorescentBuzz"), 0.36f);
		if (HUD) { HUD->SetSceneWhisper(TEXT("0.1  FLUORESCENT WIRE  —  2:10 AM"), 4.2f); }
		break;

	case EPrologueScene::Scene02_FourInchesTile:
		bDrankWater = false;
		bBusTriggered = false;
		BusTimer = 0.0f;
		bCurledWithPops = false;
		bFedPops = false;
		NextBusTimer = 0.0f;
		if (ABBInteractableActor* Sleeve = FindInteract(EBBInteractType::CurlWarmSleeve)) { Sleeve->bEnabled = false; }	// supper first
		if (BusHeadlightActor) { BusHeadlightActor->SetActorHiddenInGame(true); }
		if (BusBodyActor) { BusBodyActor->SetActorHiddenInGame(true); }
		if (Rat)
		{
			if (Rat->CarryComp && Rat->CarryComp->IsCarryingAnyItem()) { Rat->CarryComp->DropHeldItem(); }
			if (DroppedBreadCrust) { DroppedBreadCrust->SetHeldState(false); DroppedBreadCrust->SetActorTransform(CrustHome); DroppedBreadCrust->SetActorHiddenInGame(false); }
			Rat->SetActorTransform(Spawn02_Overhang, false, nullptr, ETeleportType::TeleportPhysics);
			if (PC) { PC->SetControlRotation(Spawn02_Overhang.Rotator()); }
			if (UBBRatMovementComponent* Move = Rat->GetRatMovement())
			{
				// Mild LA night dehydration so drinking Pops' bottle cap visibly restores clarity
				Move->Hydration = 0.36f;
				Move->Stamina = 0.85f;
			}
			if (Rat->SensoryComp) { Rat->SensoryComp->SetThermalComfortTarget(0.55f); }
		}
		StartAmbientLoop(TEXT("/Game/Audio/SFX_PopsBreathing.SFX_PopsBreathing"), 0.65f);
		if (HUD) { HUD->SetSceneWhisper(TEXT("0.2  FOUR INCHES OFF THE TILE  —  6 MONTHS LATER"), 4.5f); }
		break;

	case EPrologueScene::Scene03_ColdHands:
		bColdHandNudged = false;
		bEMTActive = false;
		bRelicSkittered = false;
		bTitleCardShown = false;
		EMTTimer = 0.0f;
		if (AmbulanceActor) { AmbulanceActor->SetActorHiddenInGame(true); AmbulanceActor->SetActorEnableCollision(false); }
		if (PopsWeddingBand) { PopsWeddingBand->SetActorHiddenInGame(true); }
		if (EMTBootPatrolA) { EMTBootPatrolA->ResetPerformance(); }
		if (EMTBootPatrolB) { EMTBootPatrolB->ResetPerformance(); }
		if (Rat)
		{
			if (Rat->CarryComp && Rat->CarryComp->IsCarryingAnyItem()) { Rat->CarryComp->DropHeldItem(); }
			Rat->SetActorTransform(Spawn03_ColdHands, false, nullptr, ETeleportType::TeleportPhysics);
			if (PC) { PC->SetControlRotation(Spawn03_ColdHands.Rotator()); }
			if (UBBRatMovementComponent* Move = Rat->GetRatMovement()) { Move->Hydration = 0.90f; Move->Stamina = 1.0f; }
			if (Rat->SensoryComp) { Rat->SensoryComp->SetThermalComfortTarget(0.0f); }
		}
		StartAmbientLoop(TEXT("/Game/Audio/SFX_RainNightAmbience.SFX_RainNightAmbience"), 0.55f);
		if (HUD) { HUD->SetSceneWhisper(TEXT("0.3  COLD HANDS  —  4:40 AM"), 4.5f); }
		break;

	case EPrologueScene::TitleCard:
		bTitleCardShown = true;
		if (Rat && Rat->MacroCamera)
		{
			Rat->MacroCamera->SetTitleCardMode(true);
		}
		if (UGameInstance* GI = GetGameInstance())
		{
			if (UBelowBroadwayCampaignSubsystem* Sub = GI->GetSubsystem<UBelowBroadwayCampaignSubsystem>())
			{
				Sub->MarkPrologueCompleted();
			}
		}
		StartAmbientLoop(TEXT("/Game/Audio/SFX_TitleHum.SFX_TitleHum"), 0.65f);
		if (HUD)
		{
			HUD->SetTitleCardVisible(true);
		}
		break;
	}
}

void ABBPrologueDirector::HandleLatchProgress(ABBGnawableActor* Target, float RemainingRatio)
{
	if (CurrentScene != EPrologueScene::Scene01_FluorescentWire)
	{
		return;
	}
	// Once the latch is about half gone he always comes to look, however quiet you were
	if (!bWorkerEventTriggered && RemainingRatio <= 0.55f) { SendWorker(); }
}

void ABBPrologueDirector::SendWorker()
{
	if (!StockWorker || StockWorker->IsPerforming()) { return; }
	const bool bFirst = !bWorkerEventTriggered;
	bWorkerEventTriggered = true;
	bWorkerDangerWindow = true;
	bCaughtThisVisit = false;
	WorkerEventTimer = 0.0f;
	StockWorker->StartPerformance();
	Say(bFirst ? TEXT("VO_Worker_Hear") : TEXT("VO_Worker_Again"), TEXT("STOCK WORKER"), bFirst ? TEXT("Hang on. You hear that?") : TEXT("There it is again."), StockWorker, FName("head"));
	ShowBanner(TEXT("HE HEARD YOU. STOP GNAWING"), 4.6f, true);

	if (ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0)))
	{
		if (Rat->SensoryComp)
		{
			Rat->SensoryComp->SetAmbientThreatPanicFloor(0.68f);
			Rat->SensoryComp->AddPanicImpulse(0.45f);
		}
	}
}

void ABBPrologueDirector::HandleLatchBroken(ABBGnawableActor* Target)
{
	UE_LOG(LogBelowBroadway, Log, TEXT("Cage latch chewed open — squeeze gap active!"));
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (ABBHUD* HUD = Cast<ABBHUD>(PC->GetHUD()))
		{
			HUD->SetSceneWhisper(TEXT("The corner is open"), 3.0f);
			ShowBanner(TEXT("HOLD  C  TO FLATTEN AND SQUEEZE OUT"), 5.0f, false);
		}
	}
}

void ABBPrologueDirector::HandleRatNoise(float NoiseRadius)
{
	if (CurrentScene != EPrologueScene::Scene01_FluorescentWire) { return; }
	if (bWorkerDangerWindow)
	{
		if (WorkerEventTimer > WorkerSlapTime - 1.0f && WorkerEventTimer < WorkerSlapTime + 2.7f) { RatCaught(3.0f); }
		return;
	}
	// Bites add up faster than the room goes quiet again: gnaw in bursts
	NoiseLevel = FMath::Min(1.0f, NoiseLevel + 0.105f);
	if (NoiseLevel >= 1.0f)
	{
		NoiseLevel = 0.0f;
		SendWorker();
	}
}

/** Seen or heard. Each scene takes something back, never the whole scene. */
void ABBPrologueDirector::RatCaught(float Stun)
{
	ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Rat) { return; }
	if (CurrentScene == EPrologueScene::Scene01_FluorescentWire)
	{
		if (bCaughtThisVisit) { return; }
		bCaughtThisVisit = true;
		if (CageCornerLatch) { CageCornerLatch->Repair(0.60f); }
		PlayAt(TEXT("SFX_LidSlap"), Rat->GetActorLocation() + FVector(0.0f, 0.0f, 20.0f * DirS), 1.0f);
		Say(TEXT("VO_Worker_Caught"), TEXT("STOCK WORKER"), TEXT("Hey! Quit chewing on that!"), StockWorker, FName("head"));
		ShowBanner(TEXT("CAUGHT. HE PUSHED THE LATCH BACK"), 3.2f, true);
	}
	else if (CurrentScene == EPrologueScene::Scene03_ColdHands)
	{
		SpottedGrace = 4.0f;
		DetectionLevel = 0.0f;
		if (Rat->CarryComp && Rat->CarryComp->IsCarryingPopsRelic())
		{
			Rat->CarryComp->DropHeldItem();
			if (PopsWeddingBand) { PopsWeddingBand->TriggerSkitterAcrossFloor(PopsWeddingBand->GetActorLocation(), RelicSkitterEnd, 0.9f); }
			PlayAt(TEXT("SFX_RingSkitter"), Rat->GetActorLocation(), 0.9f);
		}
		PlayAt(TEXT("SFX_EMTBootThud"), Rat->GetActorLocation(), 1.0f);
		Say(TEXT("VO_EMTA_Rat"), TEXT("OLDER MEDIC"), TEXT("Whoa! Rat! Get outta here!"), EMTBootPatrolA, FName("head"));
		ShowBanner(TEXT("SPOTTED. STAY OUT OF THE LIGHT"), 3.2f, true);
	}
	++TimesCaught;
	PlayAt(TEXT("SFX_RatPain"), Rat->GetActorLocation(), 0.8f);
	Rat->ApplyStun(Stun);
}

void ABBPrologueDirector::HandleInteractTriggered(ABBInteractableActor* Actor, ABBRatPawn* Rat)
{
	if (!Actor || !Rat)
	{
		return;
	}
	switch (Actor->InteractType)
	{
	case EBBInteractType::DrinkWater:
		bDrankWater = true;
		Rat->TriggerDrinkAction(1.5f);
		ShowBanner(TEXT("HOLD  V  TO SMELL THE WAY TO FOOD"), 5.0f, false);
		break;

	case EBBInteractType::EatCracker:
		Rat->TriggerEatAction(1.0f);
		Actor->SetActorHiddenInGame(true);
		break;

	case EBBInteractType::Crumb:
		break;

	case EBBInteractType::CurlWarmSleeve:
		if (CurrentScene == EPrologueScene::Scene02_FourInchesTile && !bCurledWithPops)
		{
			bCurledWithPops = true;
			Say(TEXT("VO_Pops_Night"), TEXT("POPS"), TEXT("Get in here. It's cold out. Night, little fella."), FindInteract(EBBInteractType::CurlWarmSleeve));
			Rat->TriggerCurlRest(true);
			// Two soft familiar finger taps against the cardboard
			if (USoundBase* Taps = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_TwoFingerTap.SFX_TwoFingerTap")))
			{
				UGameplayStatics::PlaySound2D(this, Taps, 0.88f);
			}
			Rat->ApplyVibrationImpulse(0.14f, 0.20f, 0.06f, 0.0f);
			TriggerFadeTransition(EPrologueScene::Scene03_ColdHands, 4.6f);
		}
		break;

	case EBBInteractType::NudgeColdHand:
		if (CurrentScene == EPrologueScene::Scene03_ColdHands && !bColdHandNudged)
		{
			bColdHandNudged = true;
			bEMTActive = true;
			if (AmbulanceActor) { AmbulanceActor->SetActorHiddenInGame(false); AmbulanceActor->SetActorEnableCollision(true); }
			EMTTimer = 0.0f;
			// Distant sirens swell into play
			if (USoundBase* Sirens = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_EMTSirens.SFX_EMTSirens")))
			{
				UGameplayStatics::PlaySound2D(this, Sirens, 0.70f);
			}
			if (Rat->SensoryComp)
			{
				Rat->SensoryComp->SetAmbientThreatPanicFloor(0.45f);
			}
		}
		break;
	}
}

void ABBPrologueDirector::HandleZoneEntered(FName ZoneId, ABBRatPawn* Rat)
{
	if (!Rat)
	{
		return;
	}

	if (ZoneId == FName("AlleyDoorEscape") && CurrentScene == EPrologueScene::Scene01_FluorescentWire)
	{
		// Hard cut to black on the roar of a passing city bus -> Scene 0.2
		if (USoundBase* Bus = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_BusRoar.SFX_BusRoar")))
		{
			UGameplayStatics::PlaySound2D(this, Bus, 0.95f);
		}
		Rat->ApplyVibrationImpulse(0.95f, 0.35f, 0.85f, 0.4f);
		TriggerFadeTransition(EPrologueScene::Scene02_FourInchesTile, 1.3f);
	}
	else if (ZoneId == FName("CurbForageZone") && CurrentScene == EPrologueScene::Scene02_FourInchesTile && !bBusTriggered)
	{
		StartBus();
	}
	else if (ZoneId == FName("CurbDrainShelter") && CurrentScene == EPrologueScene::Scene03_ColdHands)
	{
		if (Rat->CarryComp && Rat->CarryComp->IsCarryingPopsRelic())
		{
			// Massive black boot slams down behind the curb drain -> Playable Title Card!
			if (USoundBase* BootSfx = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_EMTBootThud.SFX_EMTBootThud")))
			{
				UGameplayStatics::PlaySound2D(this, BootSfx, 1.0f);
			}
			Rat->ApplyVibrationImpulse(0.95f, 0.45f, 0.90f, 0.25f);
			StartScene(EPrologueScene::TitleCard);
		}
		else if (bRelicSkittered)
		{
			if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
			{
				if (ABBHUD* HUD = Cast<ABBHUD>(PC->GetHUD()))
				{
					HUD->SetSceneWhisper(TEXT("Pops' brass ring is still out on the wet tile..."), 3.2f);
				}
			}
		}
	}
}

void ABBPrologueDirector::HandleCarryChanged(ABBRelicActor* Item, bool bPickedUp)
{
	if (!Item || !bPickedUp)
	{
		return;
	}
	if (CurrentScene == EPrologueScene::Scene03_ColdHands && Item->bIsPopsRelic)
	{
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		{
			if (ABBHUD* HUD = Cast<ABBHUD>(PC->GetHUD()))
			{
				HUD->SetSceneWhisper(TEXT("Pops' ring"), 3.0f);
			}
		}
	}
}

void ABBPrologueDirector::TriggerFadeTransition(EPrologueScene NextScene, float FadeOutSecs)
{
	bPendingTransition = true;
	PendingScene = NextScene;
	TransitionTimer = FadeOutSecs;
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (ABBHUD* HUD = Cast<ABBHUD>(PC->GetHUD()))
		{
			HUD->StartFadeToBlack(FadeOutSecs);
		}
	}
}

void ABBPrologueDirector::ShowMuffledSubtitle(const FString& Line, float Duration)
{
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (ABBHUD* HUD = Cast<ABBHUD>(PC->GetHUD()))
		{
			HUD->SetMuffledSubtitle(Line, Duration);
		}
	}
}

void ABBPrologueDirector::StopAmbientLoop()
{
	if (AmbientAudioComp)
	{
		AmbientAudioComp->Stop();
		AmbientAudioComp->DestroyComponent();
		AmbientAudioComp = nullptr;
	}
}

void ABBPrologueDirector::StartAmbientLoop(const TCHAR* SoundAssetPath, float Volume)
{
	StopAmbientLoop();
	if (USoundBase* Snd = LoadObject<USoundBase>(nullptr, SoundAssetPath))
	{
		AmbientAudioComp = UGameplayStatics::SpawnSound2D(this, Snd, Volume, 1.0f, 0.0f, nullptr, false, false);
	}
}

void ABBPrologueDirector::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	SceneTime += DeltaTime;
	BannerTimer = FMath::Max(0.0f, BannerTimer - DeltaTime);
	UpdateCrumbs();

	if (bPendingTransition)
	{
		TransitionTimer -= DeltaTime;
		if (TransitionTimer <= 0.0f)
		{
			bPendingTransition = false;
			StartScene(PendingScene);
		}
	}

	switch (CurrentScene)
	{
	case EPrologueScene::Scene01_FluorescentWire:
		UpdateScene01(DeltaTime);
		break;
	case EPrologueScene::Scene02_FourInchesTile:
		UpdateScene02(DeltaTime);
		break;
	case EPrologueScene::Scene03_ColdHands:
	case EPrologueScene::TitleCard:
		UpdateScene03(DeltaTime);
		break;
	}
}

void ABBPrologueDirector::UpdateScene01(float DeltaTime)
{
	// Subtle 60Hz dying fluorescent tube flicker
	FlickerTime += DeltaTime;
	if (ALight* LightAct = Cast<ALight>(FluorescentLightActor))
	{
		if (ULightComponent* LC = LightAct->GetLightComponent())
		{
			const float Dip = (FMath::Frac(FMath::Sin(FMath::FloorToFloat(FlickerTime * 14.0f) * 91.7f) * 437.0f) > 0.07f) ? 1.0f : 0.58f;
			LC->SetIntensity(920.0f * Dip);
		}
	}

	if (const ABBRatPawn* AtDoor = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0)))
	{
		const FVector L = AtDoor->GetActorLocation() / DirS;
		const UBBRatMovementComponent* M = AtDoor->GetRatMovement();
		if (L.X > 318.0f && L.Z < 25.0f && FMath::Abs(L.Y) < 48.0f && M && !M->bIsFlattened) { ShowBanner(TEXT("HOLD  C  TO SLIP UNDER THE DOOR"), 0.6f, false); }
	}
	auto At = [&](float T) { return SceneTime >= T && SceneTime - DeltaTime < T; };
	if (At(2.0f) && !bWorkerEventTriggered) { Say(TEXT("VO_Worker_Phone"), TEXT("STOCK WORKER"), TEXT("Nah, tell him Tuesday. I'm locking up right now."), StockWorker, FName("head")); }
	if (At(6.5f) && !bWorkerEventTriggered) { ShowBanner(TEXT("GNAW IN SHORT BURSTS. KEEP THE NOISE DOWN"), 5.0f, false); }

	if (!bWorkerDangerWindow)
	{
		NoiseLevel = FMath::Max(0.0f, NoiseLevel - 0.22f * DeltaTime);
		return;
	}

	WorkerEventTimer += DeltaTime;

	ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0));

	// His footsteps come from the walk itself; the slap on the neighbouring tub is timed to the animation
	if (WorkerEventTimer >= WorkerSlapTime && WorkerEventTimer - DeltaTime < WorkerSlapTime)
	{
		if (Rat) { Rat->ApplyVibrationImpulse(0.95f, 0.55f, 0.85f, 0.35f); }
		if (!bCaughtThisVisit) { Say(TEXT("VO_Worker_Settle"), TEXT("STOCK WORKER"), TEXT("Settle down in there!"), StockWorker, FName("head")); }
		if (USoundBase* Slap = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_LidSlap.SFX_LidSlap")))
		{
			UGameplayStatics::PlaySound2D(this, Slap, 0.92f);
		}
	}
	else if (WorkerEventTimer >= WorkerSlapTime - 1.0f && WorkerEventTimer - DeltaTime < WorkerSlapTime - 1.0f)
	{
		ShowBanner(TEXT("FREEZE"), 3.7f, true);
	}
	else if (WorkerEventTimer > WorkerSlapTime - 0.4f && WorkerEventTimer < WorkerSlapTime + 2.7f)
	{
		// Only matters while the rat is in the cage he is looking into
		if (Rat && Rat->GetActorLocation().Z > 86.0f * DirS && Rat->GetVelocity().Size() > 9.0f * DirS) { RatCaught(1.5f); }
	}
	else if (WorkerEventTimer >= WorkerSlapTime + 3.4f)
	{
		bWorkerDangerWindow = false;
		NoiseLevel = 0.0f;
		Say(TEXT("VO_Worker_Leave"), TEXT("STOCK WORKER"), TEXT("Stupid rats."), StockWorker, FName("head"));
		ShowBanner(TEXT("HE'S LEAVING"), 2.5f, false);
		if (Rat && Rat->SensoryComp)
		{
			Rat->SensoryComp->SetAmbientThreatPanicFloor(0.12f);
		}
	}
}

void ABBPrologueDirector::StartBus()
{
	bBusTriggered = true;
	bBlownThisBus = false;
	BusTimer = 0.0f;
	if (BusHeadlightActor) { BusHeadlightActor->SetActorHiddenInGame(false); }
	if (USoundBase* Bus = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_BusRoar.SFX_BusRoar"))) { UGameplayStatics::PlaySound2D(this, Bus, 0.95f); }
	ShowBanner(TEXT("BUS!  HOLD  C  TO FLATTEN"), 2.6f, true);
}

void ABBPrologueDirector::UpdateScene02(float DeltaTime)
{
	ABBRatPawn* Rat02 = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	auto At = [&](float T) { return SceneTime >= T && SceneTime - DeltaTime < T; };
	ABBInteractableActor* Sleeve = FindInteract(EBBInteractType::CurlWarmSleeve);
	if (At(2.6f) && !bDrankWater) { Say(TEXT("VO_Pops_Hello"), TEXT("POPS"), TEXT("There you are, little fella. Saved you some water."), Sleeve); }

	// Supper delivered
	if (!bFedPops && Rat02 && Sleeve && Rat02->CarryComp && Rat02->CarryComp->HeldItem == DroppedBreadCrust && DroppedBreadCrust
		&& FVector::Dist(Rat02->GetActorLocation(), Sleeve->GetActorLocation()) < 32.0f * DirS)
	{
		Rat02->CarryComp->DropHeldItem();
		DroppedBreadCrust->SetActorHiddenInGame(true);
		bFedPops = true;
		Sleeve->SetAvailable(true);
		PlayAt(TEXT("SFX_TwoFingerTap"), Sleeve->GetActorLocation(), 0.8f);
		Say(TEXT("VO_Pops_Thanks"), TEXT("POPS"), TEXT("Well, look at that. You brought me supper."), Sleeve);
	}
	if (!bBusTriggered) { return; }
	// More buses while the rat is still out in the gutter
	if (BusTimer > 4.2f && !bFedPops && Rat02)
	{
		const FVector L = Rat02->GetActorLocation();
		if (L.Y < 40.0f * DirS && L.X < StageX2 + 260.0f * DirS) { NextBusTimer += DeltaTime; }
		if (NextBusTimer > 11.0f) { NextBusTimer = 0.0f; StartBus(); }
	}
	BusTimer += DeltaTime;
	if (BusTimer <= 4.2f)
	{
		const float Alpha = BusTimer / 4.2f;
		// Bus crosses the alley mouth (stage x = 1400 cm); its headlights rake down the alley toward the rat
		constexpr float S = BBTags::StageScale;
		constexpr float OX2 = 15000.0f;
		if (BusBodyActor)
		{
			BusBodyActor->SetActorHiddenInGame(false);
			BusBodyActor->SetActorLocation(FVector(OX2 + 1400.0f * S, FMath::Lerp(-2000.0f, 2000.0f, Alpha) * S, 0.0f));
		}
		if (BusHeadlightActor)
		{
			const FVector P(OX2 + 1240.0f * S, FMath::Lerp(-230.0f, 140.0f, Alpha) * S, 95.0f * S);
			const FVector Aim(OX2, FMath::Lerp(150.0f, -220.0f, Alpha) * S, 10.0f * S);
			BusHeadlightActor->SetActorLocationAndRotation(P, (Aim - P).Rotation());
		}
		// Wind blast & sub-bass tremor peak as bus passes right beside curb
		const float Peak = FMath::Sin(Alpha * PI);
		if (!bBlownThisBus && BusTimer > 1.7f && BusTimer < 2.7f && Rat02)
		{
			const UBBRatMovementComponent* M = Rat02->GetRatMovement();
			const bool bInStreet = Rat02->GetActorLocation().Y < 40.0f * DirS;
			if (M && bInStreet && !M->bIsFlattened)
			{
				bBlownThisBus = true;
				++TimesCaught;
				if (Rat02->CarryComp && Rat02->CarryComp->IsCarryingAnyItem())
				{
					Rat02->CarryComp->DropHeldItem();
					const FVector From = Rat02->GetActorLocation();
					const FVector To(FMath::Clamp(From.X - 60.0f * DirS, StageX2 - 150.0f * DirS, StageX2 + 200.0f * DirS), 24.0f * DirS, 0.4f * DirS);
					if (DroppedBreadCrust) { DroppedBreadCrust->TriggerSkitterAcrossFloor(From, To, 1.0f); }
				}
				PlayAt(TEXT("SFX_RatPain"), Rat02->GetActorLocation(), 0.8f);
				Rat02->ApplyStun(1.0f);
				ShowBanner(TEXT("BLOWN OVER. FLATTEN BEFORE IT PASSES"), 3.0f, true);
			}
		}
		if (ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0)))
		{
			if (UBBRatMovementComponent* Move = Rat->GetRatMovement())
			{
				Move->ApplyExternalWindPush(FVector(135.0f * S * Peak, 175.0f * S * Peak, 0.0f), DeltaTime);
			}
			Rat->ApplyVibrationImpulse(0.80f * Peak, 0.20f * Peak, 0.45f * Peak, 0.05f * DeltaTime);
		}
	}
	else if (BusHeadlightActor)
	{
		BusHeadlightActor->SetActorHiddenInGame(true);
		if (BusBodyActor) { BusBodyActor->SetActorHiddenInGame(true); }
	}
}

void ABBPrologueDirector::UpdateScene03(float DeltaTime)
{
	if (!bEMTActive)
	{
		return;
	}

	EMTTimer += DeltaTime;
	for (const FTimedLine& L : EmtLines)
	{
		if (EMTTimer >= L.Time && EMTTimer - DeltaTime < L.Time && SpottedGrace <= 0.0f && CurrentScene == EPrologueScene::Scene03_ColdHands)
		{
			Say(L.Wav, L.Who == 0 ? TEXT("OLDER MEDIC") : TEXT("YOUNGER MEDIC"), L.Text, L.Who == 0 ? EMTBootPatrolA : EMTBootPatrolB, FName("head"));
		}
	}

	// Torch stealth: the beam has to find the rat and stay on it. Flat in the shadows it takes much longer
	if (CurrentScene == EPrologueScene::Scene03_ColdHands)
	{
		SpottedGrace = FMath::Max(0.0f, SpottedGrace - DeltaTime);
		if (ABBRatPawn* Hunted = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0)))
		{
			const float Lit = (EMTBootPatrolA && SpottedGrace <= 0.0f) ? EMTBootPatrolA->GetBeamExposure(Hunted) : 0.0f;
			const UBBRatMovementComponent* M = Hunted->GetRatMovement();
			const float Rate = (M && M->bIsFlattened) ? 0.50f : 2.2f;
			DetectionLevel = FMath::Clamp(DetectionLevel + (Lit > 0.05f ? Lit * Rate : -0.45f) * DeltaTime, 0.0f, 1.0f);
			if (DetectionLevel >= 1.0f) { RatCaught(1.2f); }
		}
	}
	StrobeTime += DeltaTime;

	// Violent alternating red-and-blue EMT lightbar strobes splashing across wet terrazzo
	const float RedPulse = FMath::Pow(FMath::Max(0.0f, FMath::Sin(StrobeTime * 12.5f)), 3.0f);
	const float BluePulse = FMath::Pow(FMath::Max(0.0f, FMath::Sin(StrobeTime * 12.5f + PI)), 3.0f);
	const float Ramp = FMath::Clamp(EMTTimer / 2.5f, 0.0f, 1.0f);

	if (ALight* RedLight = Cast<ALight>(EMTRedStrobeActor))
	{
		if (ULightComponent* LC = RedLight->GetLightComponent()) { LC->SetIntensity(2800.0f * RedPulse * Ramp); }
	}
	if (ALight* BlueLight = Cast<ALight>(EMTBlueStrobeActor))
	{
		if (ULightComponent* LC = BlueLight->GetLightComponent()) { LC->SetIntensity(3000.0f * BluePulse * Ramp); }
	}

	// At t = 2.6s: Diesel idles, twin doors slam, EMT boots begin walking in + overheard clinical dialogue
	if (EMTTimer >= 2.6f && EMTTimer - DeltaTime < 2.6f)
	{
		if (USoundBase* Diesel = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_EMTDiesel.SFX_EMTDiesel")))
		{
			UGameplayStatics::PlaySound2D(this, Diesel, 0.65f);
		}
		ShowBanner(TEXT("STAY OUT OF THE TORCHLIGHT.  FLATTEN TO HIDE"), 5.0f, true);
		if (EMTBootPatrolA) { EMTBootPatrolA->StartPerformance(); }
		if (EMTBootPatrolB) { EMTBootPatrolB->StartPerformance(); }
		if (ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0)))
		{
			if (Rat->SensoryComp) { Rat->SensoryComp->SetAmbientThreatPanicFloor(0.75f); }
		}
	}

	// At t = 5.2s: Pops' brass wedding band + frayed red shoelace skitters across wet terrazzo!
	if (!bRelicSkittered && EMTTimer >= 5.2f)
	{
		bRelicSkittered = true;
		if (PopsWeddingBand)
		{
			PopsWeddingBand->TriggerSkitterAcrossFloor(RelicSkitterStart, RelicSkitterEnd, 1.25f);
		}
		if (USoundBase* Skitter = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/SFX_RingSkitter.SFX_RingSkitter")))
		{
			UGameplayStatics::PlaySound2D(this, Skitter, 0.92f);
		}
	}
}

// ---------------------------------------------------------------- challenge helpers

void ABBPrologueDirector::ShowBanner(const FString& Text, float Duration, bool bDanger)
{
	Banner = Text;
	BannerTimer = Duration;
	bBannerDanger = bDanger;
}

ABBInteractableActor* ABBPrologueDirector::FindInteract(EBBInteractType Type) const
{
	for (TActorIterator<ABBInteractableActor> It(GetWorld()); It; ++It) { if (It->InteractType == Type) { return *It; } }
	return nullptr;
}

void ABBPrologueDirector::PlayAt(const TCHAR* Sfx, const FVector& Loc, float Volume)
{
	if (USoundBase* Snd = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Audio/%s.%s"), Sfx, Sfx))) { UGameplayStatics::PlaySoundAtLocation(this, Snd, Loc, Volume, FMath::FRandRange(0.96f, 1.05f)); }
}

void ABBPrologueDirector::Say(const TCHAR* Line, const TCHAR* Speaker, const TCHAR* Subtitle, AActor* From, FName Bone)
{
	if (VoiceComp) { VoiceComp->Stop(); VoiceComp = nullptr; }
	float Length = 2.5f;
	if (USoundBase* Snd = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Audio/%s.%s"), Line, Line)))
	{
		Length = Snd->GetDuration();
		USceneComponent* Comp = From ? From->GetRootComponent() : nullptr;
		if (const ABBHumanBootActor* Human = Cast<ABBHumanBootActor>(From)) { Comp = Human->Body; }
		VoiceComp = Comp ? UGameplayStatics::SpawnSoundAttached(Snd, Comp, Bone, FVector::ZeroVector, EAttachLocation::SnapToTarget, true, 1.25f, 1.0f, 0.0f, VoiceAttenuation)
			: UGameplayStatics::SpawnSound2D(this, Snd, 1.0f);
	}
	else { UE_LOG(LogBelowBroadway, Error, TEXT("Missing voice line %s"), Line); }
	ShowMuffledSubtitle(FString::Printf(TEXT("%s:  %s"), Speaker, Subtitle), Length + 0.7f);
}

void ABBPrologueDirector::ResetPickups(EPrologueScene Scene)
{
	const int32 Want = static_cast<int32>(Scene);
	CrumbsFound = CrumbsTotal = 0;
	for (TActorIterator<ABBInteractableActor> It(GetWorld()); It; ++It)
	{
		if (!It->IsCrumb()) { continue; }
		++CrumbsTotal;
		if (SceneOfX(It->GetActorLocation().X) >= Want) { It->SetAvailable(true); }
		if (It->bUsed) { ++CrumbsFound; }
	}
}

void ABBPrologueDirector::UpdateCrumbs()
{
	ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Rat) { return; }
	for (TActorIterator<ABBInteractableActor> It(GetWorld()); It; ++It)
	{
		if (!It->IsCrumb() || !It->bEnabled || FVector::Dist(It->GetActorLocation(), Rat->GetActorLocation()) > 11.0f * DirS) { continue; }
		It->bEnabled = false;
		It->bUsed = true;
		It->SetActorHiddenInGame(true);
		++CrumbsFound;
		Rat->TriggerEatAction(0.7f);
		ShowBanner(FString::Printf(TEXT("CRUMB  %d / %d"), CrumbsFound, CrumbsTotal), 1.8f, false);
	}
}

bool ABBPrologueDirector::GetObjective(FString& OutText, FVector& OutLocation) const
{
	const ABBRatPawn* Rat = Cast<ABBRatPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Rat || bPendingTransition) { return false; }
	const FVector Up(0.0f, 0.0f, 4.0f * DirS);
	auto Point = [&](const TCHAR* Text, const FVector& L) { OutText = Text; OutLocation = L; return true; };
	switch (CurrentScene)
	{
	case EPrologueScene::Scene01_FluorescentWire:
		if (!CageCornerLatch) { return false; }
		if (!CageCornerLatch->bIsBroken) { return Point(TEXT("Chew through the cracked latch"), CageCornerLatch->GetActorLocation()); }
		if (Rat->GetActorLocation().Z > 86.0f * DirS) { return Point(TEXT("Squeeze out of the cage"), CageCornerLatch->GetActorLocation()); }
		return Point(TEXT("Get under the alley door"), FVector(345.0f, 0.0f, 4.0f) * DirS);
	case EPrologueScene::Scene02_FourInchesTile:
	{
		const AActor* Cap = FindInteract(EBBInteractType::DrinkWater);
		const AActor* Sleeve = FindInteract(EBBInteractType::CurlWarmSleeve);
		if (!Cap || !Sleeve) { return false; }
		if (bFedPops) { return Point(TEXT("Curl up with Pops"), Sleeve->GetActorLocation() + Up); }
		if (Rat->CarryComp && Rat->CarryComp->HeldItem && Rat->CarryComp->HeldItem == DroppedBreadCrust) { return Point(TEXT("Carry supper back to Pops"), Sleeve->GetActorLocation() + Up); }
		if (!bDrankWater) { return Point(TEXT("Drink from the bottle cap"), Cap->GetActorLocation() + Up); }
		return DroppedBreadCrust ? Point(TEXT("Bring Pops the bread from the curb"), DroppedBreadCrust->GetActorLocation() + Up) : false;
	}
	case EPrologueScene::Scene03_ColdHands:
	{
		const AActor* Wrist = FindInteract(EBBInteractType::NudgeColdHand);
		if (!bColdHandNudged) { return Wrist ? Point(TEXT("Wake Pops"), Wrist->GetActorLocation() + Up) : false; }
		if (Rat->CarryComp && Rat->CarryComp->IsCarryingPopsRelic()) { return Point(TEXT("Hide in the storm drain with the ring"), FVector(StageX3 + 7.0f * DirS, 52.0f * DirS, 5.0f * DirS)); }
		if (bRelicSkittered && PopsWeddingBand) { return Point(TEXT("Get Pops' ring"), PopsWeddingBand->GetActorLocation() + Up); }
		return false;
	}
	default: return false;
	}
}
