#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBTypes.h"
#include "BBScentRibbonActor.generated.h"

class UStaticMeshComponent;
class UMaterialInstanceDynamic;

UCLASS()
class BELOWBROADWAY_API ABBScentRibbonActor : public AActor
{
	GENERATED_BODY()

public:
	ABBScentRibbonActor();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Scent")
	TObjectPtr<UStaticMeshComponent> RibbonMesh;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scent")
	EScentType ScentType = EScentType::Amber;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scent")
	float BaseOpacity = 0.20f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scent")
	float FocusOpacity = 0.88f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scent")
	float MaxDetectDistance = 420.0f * BBTags::StageScale;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scent")
	bool bActive = true;

	UFUNCTION(BlueprintCallable, Category = "Scent")
	void SetScentFocusVisibility(float FocusAlpha, float ProximityAlpha);

	UFUNCTION(BlueprintCallable, Category = "Scent")
	void SetScentActive(bool bNewActive);

private:
	void ApplyScentColor();

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> DynamicMat;

	float CurrentIntensity = 0.2f;
	float DriftTime = 0.0f;
	FVector InitialLocation = FVector::ZeroVector;
};
