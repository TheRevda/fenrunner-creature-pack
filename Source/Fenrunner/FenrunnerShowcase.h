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
    UPROPERTY() TObjectPtr<class AMireclawEnemy> Enemy;
    bool bCombatDemo=false;
    bool bCombatRest=false;
    float CombatClock=0;
    virtual void Tick(float Dt) override;
    UPROPERTY() TArray<TObjectPtr<class AStaticMeshActor>> Food;
    TArray<bool> Collected;
    FVector Nest=FVector(-200,0,0);
    int Samples=0; bool bComplete=false;
    float ThreatWindup=0,ThreatCooldown=2,WarningFlash=0,TourTime=0;
    int TourStep=0; bool bTour=false,bOrbit=false;
    FString Objective() const;
    void Interact(class AFenrunnerCharacter* Player);
    void ResetExpedition();
    void StartTour();
    void StartCombatDemo();
private:
    void ValidatePack();
};

UCLASS()
class FENRUNNER_API AFenrunnerHUD : public AHUD {
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
    virtual void NotifyHitBoxClick(FName BoxName) override;
    void DrawCustomization(class AFenrunnerCharacter* Player);
    bool HandleCustomization(FName BoxName,class AFenrunnerCharacter* Player);
};
