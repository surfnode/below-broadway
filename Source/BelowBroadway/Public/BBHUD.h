#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "BBHUD.generated.h"

/**
 * Zero-HUD minimalist canvas:
 * - Smooth scene black fades
 * - Muffled overheard human dialogue captions (TLOU2 grounded tone)
 * - Subtle contextual interaction whisper when physically touching an interactable
 * - Playable Curb-Drain Title Card ("BELOW BROADWAY")
 * - Optional toggleable controls reference ([H] / [Tab])
 */
UCLASS()
class BELOWBROADWAY_API ABBHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;
	virtual void Tick(float DeltaSeconds) override;

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void StartFadeToBlack(float Duration);

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void StartFadeFromBlack(float Duration);

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void SetMuffledSubtitle(const FString& Text, float Duration);

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void SetSceneWhisper(const FString& Text, float Duration);

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void SetTitleCardVisible(bool bVisible);

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void ToggleControlsOverlay();

private:
	float FadeAlpha = 1.0f;
	float FadeTarget = 0.0f;
	float FadeSpeed = 0.8f;

	FString MuffledSubtitle;
	float SubtitleTimer = 0.0f;

	FString SceneWhisper;
	float WhisperTimer = 0.0f;

	bool bShowTitleCard = false;
	float TitleCardAlpha = 0.0f;

	bool bShowControls = false;

	UPROPERTY(Transient) TObjectPtr<UFont> UiFont;
	bool bPad = false;

	float Ui() const;
	FVector2D Measure(const FString& S, int32 Size) const;
	void Text(const FString& S, int32 Size, const FLinearColor& Col, float X, float Y, bool bCentre);
	void Diamond(const FVector2D& P, float R, const FLinearColor& Col);
	void Meter(const FString& Label, float Value, const FLinearColor& Col, float X, float Y, float BarW);
	/** Objective, markers, key prompts, meters and banners */
	void DrawChallengeUi(float W, float H);
};
