#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "FenrunnerShowcase.generated.h"

UCLASS()
class FENRUNNER_API AFenrunnerDummy : public AActor {
    GENERATED_BODY()
public:
    AFenrunnerDummy();
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UStaticMeshComponent> Body;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UTextRenderComponent> Label;
    UPROPERTY(BlueprintReadOnly) float Health=150;
    void Hit(float Damage);
};

UCLASS()
class FENRUNNER_API AFenrunnerShowcase : public AGameModeBase {
    GENERATED_BODY()
public:
    AFenrunnerShowcase();
    virtual void BeginPlay() override;
    UPROPERTY() TObjectPtr<AFenrunnerDummy> Dummy;
private:
    void ValidatePack();
};

UCLASS()
class FENRUNNER_API AFenrunnerHUD : public AHUD {
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
