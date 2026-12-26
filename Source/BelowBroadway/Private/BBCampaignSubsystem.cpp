#include "BBCampaignSubsystem.h"
#include "BelowBroadway.h"
#include "Kismet/GameplayStatics.h"

void UBelowBroadwayCampaignSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	LoadCampaign();
}

void UBelowBroadwayCampaignSubsystem::SetRelicState(ERelicState NewState)
{
	CampaignState.RelicState = NewState;
	UE_LOG(LogBelowBroadway, Log, TEXT("Campaign RelicState -> %d"), static_cast<int32>(NewState));
}

void UBelowBroadwayCampaignSubsystem::MarkPrologueCompleted()
{
	CampaignState.bPrologueCompleted = true;
	CampaignState.RelicState = ERelicState::InJaw;
	SaveCampaign();
}

bool UBelowBroadwayCampaignSubsystem::SaveCampaign(const FString& SlotName)
{
	UBBSaveGame* SaveObj = Cast<UBBSaveGame>(UGameplayStatics::CreateSaveGameObject(UBBSaveGame::StaticClass()));
	if (!SaveObj)
	{
		return false;
	}
	SaveObj->State = CampaignState;
	return UGameplayStatics::SaveGameToSlot(SaveObj, SlotName, 0);
}

bool UBelowBroadwayCampaignSubsystem::LoadCampaign(const FString& SlotName)
{
	if (!UGameplayStatics::DoesSaveGameExist(SlotName, 0))
	{
		return false;
	}
	if (UBBSaveGame* Loaded = Cast<UBBSaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName, 0)))
	{
		CampaignState = Loaded->State;
		return true;
	}
	return false;
}
