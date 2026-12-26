#include "BBHUD.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "BBRatPawn.h"
#include "BBRatMovementComponent.h"
#include "BBRelicCarryComponent.h"
#include "BBPrologueDirector.h"
#include "BBPrologueActors.h"
#include "BBRelicActor.h"
#include "BBGnawableActor.h"
#include "EngineUtils.h"
#include "Engine/Canvas.h"
#include "Engine/Font.h"
#include "Engine/Engine.h"
#include "GameFramework/PlayerController.h"

void ABBHUD::StartFadeToBlack(float Duration)
{
	FadeTarget = 1.0f;
	FadeSpeed = 1.0f / FMath::Max(0.15f, Duration);
}

void ABBHUD::StartFadeFromBlack(float Duration)
{
	FadeAlpha = 1.0f;
	FadeTarget = 0.0f;
	FadeSpeed = 1.0f / FMath::Max(0.15f, Duration);
}

void ABBHUD::SetMuffledSubtitle(const FString& Text, float Duration)
{
	MuffledSubtitle = Text;
	SubtitleTimer = Duration;
}

void ABBHUD::SetSceneWhisper(const FString& Text, float Duration)
{
	SceneWhisper = Text;
	WhisperTimer = Duration;
}

void ABBHUD::SetTitleCardVisible(bool bVisible)
{
	bShowTitleCard = bVisible;
	if (!bVisible)
	{
		TitleCardAlpha = 0.0f;
	}
}

void ABBHUD::ToggleControlsOverlay()
{
	bShowControls = !bShowControls;
}

void ABBHUD::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	FadeAlpha = FMath::FInterpConstantTo(FadeAlpha, FadeTarget, DeltaSeconds, FadeSpeed);
	if (SubtitleTimer > 0.0f) { SubtitleTimer = FMath::Max(0.0f, SubtitleTimer - DeltaSeconds); }
	if (WhisperTimer > 0.0f) { WhisperTimer = FMath::Max(0.0f, WhisperTimer - DeltaSeconds); }
	if (bShowTitleCard)
	{
		TitleCardAlpha = FMath::FInterpConstantTo(TitleCardAlpha, 1.0f, DeltaSeconds, 0.35f);
	}
}

void ABBHUD::DrawHUD()
{
	Super::DrawHUD();
	if (!Canvas || !GEngine)
	{
		return;
	}

	const float W = Canvas->ClipX;
	const float H = Canvas->ClipY;
	if (!UiFont) { UiFont = LoadObject<UFont>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto")); }
	UFont* SmallFont = GEngine->GetSmallFont();
	UFont* LargeFont = GEngine->GetLargeFont();

	// 1. Subtle scene header whisper (fades out cleanly)
	if (WhisperTimer > 0.0f && !SceneWhisper.IsEmpty() && SmallFont)
	{
		const float Alpha = FMath::Clamp(WhisperTimer, 0.0f, 1.0f) * 0.78f;
		Text(SceneWhisper, 20, FLinearColor(0.88f, 0.85f, 0.78f, Alpha), W * 0.5f, H * 0.235f, true);
	}

	// 2. Subtitles
	if (SubtitleTimer > 0.0f && !MuffledSubtitle.IsEmpty())
	{
		const float Alpha = FMath::Clamp(SubtitleTimer * 1.5f, 0.0f, 1.0f);
		const FVector2D Sz = Measure(MuffledSubtitle, 22);
		DrawRect(FLinearColor(0.0f, 0.0f, 0.0f, 0.62f * Alpha), (W - Sz.X) * 0.5f - 16.0f * Ui(), H * 0.80f - 7.0f * Ui(), Sz.X + 32.0f * Ui(), Sz.Y + 14.0f * Ui());
		Text(MuffledSubtitle, 22, FLinearColor(0.96f, 0.96f, 0.94f, Alpha), W * 0.5f, H * 0.80f, true);
	}

	// 3. Prompts, markers and challenge meters
	if (!bShowTitleCard) { DrawChallengeUi(W, H); }

	// 4. Playable Curb-Drain Title Card: BELOW BROADWAY
	if (bShowTitleCard && LargeFont)
	{
		const FString Title = TEXT("B E L O W   B R O A D W A Y");
		float TW = 0.0f, TH = 0.0f;
		Canvas->StrLen(LargeFont, Title, TW, TH);
		const float Scale = 2.6f;
		DrawText(Title, FLinearColor(0.96f, 0.95f, 0.92f, TitleCardAlpha), (W - TW * Scale) * 0.5f, H * 0.42f, LargeFont, Scale);

		if (SmallFont && TitleCardAlpha > 0.6f)
		{
			const FString Sub = TEXT("PROLOGUE COMPLETE   |   [1] The Cage   [2] Broadway Overhang   [3] Cold Hands");
			for (TActorIterator<ABBPrologueDirector> It(GetWorld()); It; ++It)
			{
				Text(FString::Printf(TEXT("Crumbs found  %d / %d        Times caught  %d"), It->CrumbsFound, It->CrumbsTotal, It->TimesCaught), 24, FLinearColor(1.0f, 0.80f, 0.42f, (TitleCardAlpha - 0.6f) * 2.0f), W * 0.5f, H * 0.60f, true);
			}
			float SW = 0.0f, SH = 0.0f;
			Canvas->StrLen(SmallFont, Sub, SW, SH);
			DrawText(Sub, FLinearColor(0.76f, 0.78f, 0.80f, (TitleCardAlpha - 0.6f) * 2.0f), (W - SW * 1.1f) * 0.5f, H * 0.54f, SmallFont, 1.1f);
		}
	}

	// 5. Optional Controls Sheet ([H] / [Tab])
	if (bShowControls && SmallFont)
	{
		const float Bx = 36.0f, By = 36.0f, Bw = 470.0f, Bh = 334.0f;
		DrawRect(FLinearColor(0.02f, 0.02f, 0.03f, 0.80f), Bx, By, Bw, Bh);
		static const TArray<FString> Lines = {
			TEXT("BELOW BROADWAY — CONTROLS  ([H] / [Tab] to close)"),
			TEXT("Move / Micro-Gait:       Left Stick  /  WASD"),
			TEXT("Macro Camera Look:       Right Stick /  Mouse"),
			TEXT("Camera Zoom:             Mouse Wheel"),
			TEXT("Scent Focus Inhale:      Hold LT     /  RMB or V"),
			TEXT("Jaw (Pick Up / Gnaw):    RT          /  LMB or E"),
			TEXT("Flatten / Squeeze:       Hold LB     /  Left Ctrl or C"),
			TEXT("Bound Sprint:            Hold RB     /  Left Shift"),
			TEXT("Hop / Charged Leap:      Tap/Hold A  /  Space"),
			TEXT("Climb:                   A / push in  /  Space or push into wall"),
			TEXT("Context (Drink/Nudge):   X           /  F"),
			TEXT("Drop Relic / Paw-Hold:   B / Y       /  Q / R"),
			TEXT("Boxing Guard / Sidle:    DPad D / R  /  G / T"),
			TEXT("Jump to Scene:           [1] Cage  [2] Overhang  [3] Cold Hands")
		};
		float Y = By + 16.0f;
		for (int32 i = 0; i < Lines.Num(); ++i)
		{
			const FLinearColor Col = (i == 0) ? FLinearColor(0.98f, 0.78f, 0.42f, 0.95f) : FLinearColor(0.86f, 0.88f, 0.90f, 0.90f);
			DrawText(Lines[i], Col, Bx + 18.0f, Y, SmallFont, 1.05f);
			Y += 22.0f;
		}
	}

	// 6. Black scene transition veil
	if (FadeAlpha > 0.005f)
	{
		DrawRect(FLinearColor(0.0f, 0.0f, 0.0f, FadeAlpha), 0.0f, 0.0f, W, H);
	}
}

// ---------------------------------------------------------------- challenge UI

float ABBHUD::Ui() const { return FMath::Max(0.75f, Canvas->ClipY / 900.0f); }

FVector2D ABBHUD::Measure(const FString& S, int32 Size) const
{
	FSlateFontInfo Info(UiFont, FMath::RoundToInt(Size * Ui() * 0.75f), FName("Bold"));
	// Measured with the exact face and size Text() draws, so backing boxes always fit
	return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, Info);
}

void ABBHUD::Text(const FString& S, int32 Size, const FLinearColor& Col, float X, float Y, bool bCentre)
{
	if (!UiFont) { return; }
	FSlateFontInfo Info(UiFont, FMath::RoundToInt(Size * Ui() * 0.75f), FName("Bold"));
	FCanvasTextItem Item(FVector2D(X, Y), FText::FromString(S), Info, Col);
	Item.bCentreX = bCentre;
	Item.EnableShadow(FLinearColor(0.0f, 0.0f, 0.0f, 0.85f * Col.A), FVector2D(1.5f, 1.5f));
	Item.BlendMode = SE_BLEND_Translucent;
	Canvas->DrawItem(Item);
}

void ABBHUD::Diamond(const FVector2D& P, float R, const FLinearColor& Col)
{
	Canvas->K2_DrawPolygon(nullptr, P, FVector2D(R + 2.5f * Ui(), R + 2.5f * Ui()), 4, FLinearColor(0.0f, 0.0f, 0.0f, 0.7f * Col.A));
	Canvas->K2_DrawPolygon(nullptr, P, FVector2D(R, R), 4, Col);
}

void ABBHUD::Meter(const FString& Label, float Value, const FLinearColor& Col, float X, float Y, float BarW)
{
	const float U = Ui(), Hh = 12.0f * U;
	Text(Label, 17, FLinearColor(0.95f, 0.95f, 0.92f, 0.95f), X + BarW * 0.5f, Y - 24.0f * U, true);
	DrawRect(FLinearColor(0.0f, 0.0f, 0.0f, 0.70f), X - 3.0f * U, Y - 3.0f * U, BarW + 6.0f * U, Hh + 6.0f * U);
	DrawRect(Col, X, Y, BarW * FMath::Clamp(Value, 0.0f, 1.0f), Hh);
}

void ABBHUD::DrawChallengeUi(float W, float H)
{
	ABBRatPawn* Rat = Cast<ABBRatPawn>(GetOwningPawn());
	APlayerController* PC = GetOwningPlayerController();
	if (!Rat || !PC || !UiFont) { return; }
	const float U = Ui();
	const float Time = GetWorld()->GetTimeSeconds();
	const float Pulse = 0.5f + 0.5f * FMath::Sin(Time * 5.0f);
	const FLinearColor Gold(1.0f, 0.74f, 0.26f, 1.0f), Red(1.0f, 0.22f, 0.14f, 1.0f), White(0.97f, 0.97f, 0.95f, 1.0f);
	const FVector RatLoc = Rat->GetActorLocation();
	constexpr float S = BBTags::StageScale;

	// Show the button names of whatever was touched last
	for (const FKey& K : { EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_RightTrigger, EKeys::Gamepad_LeftShoulder }) { if (PC->IsInputKeyDown(K)) { bPad = true; } }
	if (FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX)) + FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)) > 0.4f) { bPad = true; }
	for (const FKey& K : { EKeys::W, EKeys::A, EKeys::S, EKeys::D, EKeys::E, EKeys::F, EKeys::SpaceBar, EKeys::C, EKeys::LeftMouseButton }) { if (PC->IsInputKeyDown(K)) { bPad = false; } }

	auto Screen = [&](const FVector& L, FVector2D& Out)
	{
		const FVector P = Project(L, true);
		Out = FVector2D(P.X, P.Y);
		return P.Z > 0.0f;
	};

	// Things you can use nearby: a dot from a distance, the key once in reach
	auto Mark = [&](AActor* A, const FVector& L, float Range, float R, const FLinearColor& Col)
	{
		if (A == Rat->PromptActor) { return; }
		const float D = FVector::Dist(L, RatLoc) / S;
		FVector2D P;
		if (D < Range && Screen(L, P)) { Diamond(P, R * U, Col.CopyWithNewOpacity(FMath::Clamp((Range - D) / 40.0f, 0.0f, 1.0f) * (0.65f + 0.35f * Pulse))); }
	};
	for (TActorIterator<ABBInteractableActor> It(GetWorld()); It; ++It)
	{
		if (It->bEnabled && !It->IsHidden()) { Mark(*It, It->GetActorLocation() + FVector(0, 0, (It->IsCrumb() ? 3.5f : 6.0f) * S), It->IsCrumb() ? 130.0f : 220.0f, It->IsCrumb() ? 5.0f : 8.0f, It->IsCrumb() ? Gold : White); }
	}
	for (TActorIterator<ABBRelicActor> It(GetWorld()); It; ++It) { if (!It->bIsHeld && !It->IsHidden()) { Mark(*It, It->GetActorLocation() + FVector(0, 0, 5.0f * S), 220.0f, 8.0f, Gold); } }

	FVector2D PromptPos;
	if (Rat->PromptActor)
	{
		// Behind the camera: show it low in the middle rather than not at all
		if (!Screen(Rat->PromptActor->GetActorLocation() + FVector(0, 0, 6.0f * S), PromptPos)) { PromptPos = FVector2D(W * 0.5f, H * 0.66f); }
		const FString Key = bPad ? Rat->PromptPad : Rat->PromptKeyboard;
		const float Box = 46.0f * U;
		const FVector2D T = Measure(Rat->PromptText, 22);
		const float Total = Box + 12.0f * U + T.X;
		PromptPos.X = FMath::Clamp(PromptPos.X, Total * 0.5f + 20.0f, W - Total * 0.5f - 20.0f);
		PromptPos.Y = FMath::Clamp(PromptPos.Y - 34.0f * U, H * 0.20f, H * 0.70f);
		const float X = PromptPos.X - Total * 0.5f, Y = PromptPos.Y - Box * 0.5f;
		DrawRect(FLinearColor(0.0f, 0.0f, 0.0f, 0.66f), X - 10.0f * U, Y - 8.0f * U, Total + 26.0f * U, Box + 16.0f * U);
		DrawRect(FMath::Lerp(White, Gold, Pulse), X, Y, Box, Box);
		DrawRect(FLinearColor(0.05f, 0.05f, 0.06f, 1.0f), X + 3.0f * U, Y + 3.0f * U, Box - 6.0f * U, Box - 6.0f * U);
		Text(Key, 26, White, X + Box * 0.5f, Y + 6.0f * U, true);
		Text(Rat->PromptText, 22, White, X + Box + 12.0f * U, Y + 9.0f * U, false);
		if (Rat->PromptProgress >= 0.0f)
		{
			DrawRect(FLinearColor(0.25f, 0.25f, 0.25f, 0.9f), X, Y + Box + 4.0f * U, Total, 6.0f * U);
			DrawRect(Gold, X, Y + Box + 4.0f * U, Total * Rat->PromptProgress, 6.0f * U);
		}
	}
	if (!Rat->CurrentDiegeticHint.IsEmpty())
	{
		const FVector2D T = Measure(Rat->CurrentDiegeticHint, 20);
		DrawRect(FLinearColor(0.0f, 0.0f, 0.0f, 0.60f), (W - T.X) * 0.5f - 14.0f * U, H * 0.90f - 6.0f * U, T.X + 28.0f * U, T.Y + 12.0f * U);
		Text(Rat->CurrentDiegeticHint, 20, White, W * 0.5f, H * 0.90f, true);
	}

	ABBPrologueDirector* Dir = nullptr;
	for (TActorIterator<ABBPrologueDirector> It(GetWorld()); It; ++It) { Dir = *It; }
	if (!Dir) { return; }

	// Objective: text top left, marker in the world, pinned to the screen edge when it is out of view
	FString Goal; FVector GoalLoc;
	if (Dir->GetObjective(Goal, GoalLoc))
	{
		Diamond(FVector2D(46.0f * U, 58.0f * U), 9.0f * U, Gold);
		Text(Goal, 26, White, 66.0f * U, 40.0f * U, false);
		const FVector2D Mid(W * 0.5f, H * 0.5f);
		FVector2D P;
		FVector CamLoc; FRotator CamRot; PC->GetPlayerViewPoint(CamLoc, CamRot);
		const FVector L = CamRot.UnrotateVector(GoalLoc - CamLoc);	// X ahead, Y right, Z up
		bool bOff = !Screen(GoalLoc + FVector(0, 0, 8.0f * S), P) || L.X <= 0.0f;
		if (bOff)
		{
			FVector2D Way(L.Y, -L.Z);
			if (Way.IsNearlyZero()) { Way = FVector2D(0.0, 1.0); }
			P = Mid + Way.GetSafeNormal() * W;
		}
		const FVector2D In(FMath::Clamp(P.X, 60.0f * U, W - 60.0f * U), FMath::Clamp(P.Y, 110.0f * U, H * 0.74f));
		const float Dist = FVector::Dist(GoalLoc, RatLoc) / S;
		const bool bPromptHere = Rat->PromptActor && FVector::Dist(Rat->PromptActor->GetActorLocation(), GoalLoc) < 14.0f * S;
		if (!bPromptHere)
		{
			Diamond(In, (11.0f + 2.0f * Pulse) * U, Gold);
			Text(Dist > 100.0f ? FString::Printf(TEXT("%.1f m"), Dist / 100.0f) : FString::Printf(TEXT("%d cm"), FMath::RoundToInt(Dist)), 17, White, In.X, In.Y + 16.0f * U, true);
		}
	}
	Text(FString::Printf(TEXT("Crumbs  %d / %d"), Dir->CrumbsFound, Dir->CrumbsTotal), 20, Gold, 40.0f * U, 78.0f * U, false);

	const float BarW = 320.0f * U, Bx = (W - BarW) * 0.5f, By = 74.0f * U;
	if (Dir->CurrentScene == EPrologueScene::Scene01_FluorescentWire && Dir->NoiseLevel > 0.02f) { Meter(TEXT("NOISE"), Dir->NoiseLevel, FMath::Lerp(Gold, Red, FMath::SmoothStep(0.45f, 0.85f, Dir->NoiseLevel)), Bx, By, BarW); }
	if (Dir->CurrentScene == EPrologueScene::Scene03_ColdHands && Dir->DetectionLevel > 0.02f) { Meter(TEXT("IN THE LIGHT"), Dir->DetectionLevel, FMath::Lerp(White, Red, Dir->DetectionLevel), Bx, By, BarW); }
	if (const UBBRatMovementComponent* M = Rat->GetRatMovement())
	{
		if (M->Stamina < 0.97f) { Meter(TEXT("STAMINA"), M->Stamina, FLinearColor(0.45f, 0.85f, 0.45f, 0.95f), 40.0f * U, H - 60.0f * U, 200.0f * U); }
	}

	if (Dir->BannerTimer > 0.0f)
	{
		const float A = FMath::Clamp(Dir->BannerTimer * 2.0f, 0.0f, 1.0f);
		FString Line = Dir->Banner;
		if (bPad) { Line.ReplaceInline(TEXT("HOLD  C "), TEXT("HOLD  LB ")); }
		const FVector2D T = Measure(Line, 32);
		const float Y = H * 0.155f;
		DrawRect(Dir->bBannerDanger ? FLinearColor(0.32f, 0.02f, 0.01f, 0.80f * A) : FLinearColor(0.0f, 0.0f, 0.0f, 0.66f * A), (W - T.X) * 0.5f - 26.0f * U, Y - 10.0f * U, T.X + 52.0f * U, T.Y + 20.0f * U);
		Text(Line, 32, (Dir->bBannerDanger ? White : Gold).CopyWithNewOpacity(A), W * 0.5f, Y, true);
	}
}
