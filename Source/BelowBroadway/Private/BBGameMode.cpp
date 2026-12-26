#include "BBGameMode.h"
#include "BBRatPawn.h"
#include "BBHUD.h"

ABBGameMode::ABBGameMode()
{
	DefaultPawnClass = ABBRatPawn::StaticClass();
	HUDClass = ABBHUD::StaticClass();
}
