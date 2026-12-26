#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "BBTypes.generated.h"

UENUM(BlueprintType)
enum class ERelicState : uint8
{
	NotFound			UMETA(DisplayName = "Not Yet Found"),
	InJaw				UMETA(DisplayName = "Carried in Jaw"),
	DroppedInWorld		UMETA(DisplayName = "Dropped in World"),
	StashedInNest		UMETA(DisplayName = "Stashed in Brick Warren Nest"),
	LeftWithEli			UMETA(DisplayName = "Left Beside Eli in Drain"),
	LostInSealedWarren	UMETA(DisplayName = "Sealed Behind Exterminator Plate"),
	DroppedToSaveCinder	UMETA(DisplayName = "Dropped in LA River Flood"),
	HeldAtBridge		UMETA(DisplayName = "Present at 4th St Bridge"),
	LaidOnBroadway		UMETA(DisplayName = "Laid Down on Broadway Terrazzo")
};

UENUM(BlueprintType)
enum class EScentType : uint8
{
	Amber		UMETA(DisplayName = "Amber (Food / Pops / Relic)"),
	CoolAir		UMETA(DisplayName = "Cool Night Air (Escape Crack)"),
	Violet		UMETA(DisplayName = "Violet (Poison / Bleach)"),
	Rust		UMETA(DisplayName = "Rust (Predator / Colony)"),
	PaleBlue	UMETA(DisplayName = "Pale Blue-Gray (CO / Gas)")
};

UENUM(BlueprintType)
enum class ERatGaitTier : uint8
{
	Idle		UMETA(DisplayName = "Idle"),
	Creep		UMETA(DisplayName = "Creep / Stalk"),
	Walk		UMETA(DisplayName = "Walk (3-Point Tripod)"),
	Trot		UMETA(DisplayName = "Trot (Smooth Scurry)"),
	Gallop		UMETA(DisplayName = "Gallop / Half-Bound"),
	FullBound	UMETA(DisplayName = "Full Bound Sprint")
};

UENUM(BlueprintType)
enum class ERatCarryMode : uint8
{
	None			UMETA(DisplayName = "Empty"),
	MouthCarry		UMETA(DisplayName = "Mouth-Carry (All Fours)"),
	BimanualPawHold	UMETA(DisplayName = "Bimanual Paw-Hold (Tripedal/Upright)")
};

UENUM(BlueprintType)
enum class EPrologueScene : uint8
{
	Scene01_FluorescentWire	UMETA(DisplayName = "0.1 Fluorescent Wire"),
	Scene02_FourInchesTile	UMETA(DisplayName = "0.2 Four Inches Off the Tile"),
	Scene03_ColdHands		UMETA(DisplayName = "0.3 Cold Hands"),
	TitleCard				UMETA(DisplayName = "Title Card: BELOW BROADWAY")
};

USTRUCT(BlueprintType)
struct FBelowBroadwayCampaignState
{
	GENERATED_BODY()

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	ERelicState RelicState = ERelicState::NotFound;

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	int32 ColonyTrustLevel = 0;

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	bool bPrologueCompleted = false;

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	bool bCarlosSavedCh1 = false;

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	bool bSaintJudeDeliveredCh3 = false;

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	bool bCinderSurvivedSweepCh4 = false;

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	bool bCinderAliveAtBridgeCh5 = false;

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Campaign")
	FTransform PopsDuffelAnchorTransform = FTransform::Identity;
};

USTRUCT(BlueprintType)
struct FWhiskerTelemetry
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Whiskers")
	float LeftClearance = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiskers")
	float RightClearance = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiskers")
	float TopClearance = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiskers")
	float ForwardLeftClearance = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiskers")
	float ForwardRightClearance = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiskers")
	float ForwardClearance = 1.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiskers")
	float SqueezePressure = 0.0f;
};

namespace BBTags
{
	// Matches Teaser v5 stage scale: authored in real cm, exported 5x (1 real cm = 5 UU)
	// for full Lumen GI, Virtual Shadow Map, SSS, and CineCamera macro bokeh precision.
	static constexpr float StageScale = 5.0f;

	inline FGameplayTag SafeTag(const TCHAR* Name)
	{
		return FGameplayTag::RequestGameplayTag(FName(Name), false);
	}
}
