#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "BBTypes.h"
#include "BBCampaignSubsystem.generated.h"

UCLASS()
class BELOWBROADWAY_API UBBSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Save")
	FBelowBroadwayCampaignState State;
};

UCLASS()
class BELOWBROADWAY_API UBelowBroadwayCampaignSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	UPROPERTY(BlueprintReadWrite, Category = "Campaign")
	FBelowBroadwayCampaignState CampaignState;

	UFUNCTION(BlueprintCallable, Category = "Campaign")
	void SetRelicState(ERelicState NewState);

	UFUNCTION(BlueprintCallable, Category = "Campaign")
	void MarkPrologueCompleted();

	UFUNCTION(BlueprintCallable, Category = "Campaign")
	bool SaveCampaign(const FString& SlotName = TEXT("BelowBroadway_Slot0"));

	UFUNCTION(BlueprintCallable, Category = "Campaign")
	bool LoadCampaign(const FString& SlotName = TEXT("BelowBroadway_Slot0"));
};
