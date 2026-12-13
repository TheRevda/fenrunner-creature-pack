#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameFramework/Character.h"
#include "GameFramework/SaveGame.h"
#include "Animation/BlendSpace1D.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "FenrunnerCharacter.generated.h"

UCLASS()
class FENRUNNER_API UFenrunnerContentLibrary : public UBlueprintFunctionLibrary {
GENERATED_BODY()
public:
UFUNCTION(BlueprintCallable,Category="Authoring") static void Configure(UBlendSpace1D* Space,class UAnimSequence* Idle,class UAnimSequence* Walk,class UAnimSequence* Run);
};

UCLASS(BlueprintType)
class FENRUNNER_API UFenrunnerAbility : public UDataAsset {
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability") FString DisplayName=TEXT("Bite");
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability",meta=(ClampMin="0")) float Damage=24;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability",meta=(ClampMin="0")) float StaminaCost=15;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability",meta=(ClampMin="0.1")) float Cooldown=1;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability",meta=(ClampMin="1")) float Reach=220;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability",meta=(ClampMin="0")) float ImpactDelay=.25f;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability") bool bLaunch=false;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability") FString Description;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability") TObjectPtr<class UTexture2D> Icon;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability") bool bGuard=false;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Ability") float GuardDuration=4;

};

UCLASS()
class FENRUNNER_API UFenrunnerProfile : public USaveGame {
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame) int32 Version=1;
    UPROPERTY(SaveGame) int32 Bite=0;
    UPROPERTY(SaveGame) int32 Utility=0;
    UPROPERTY(SaveGame) int32 Trait=0;
    UPROPERTY(SaveGame) int32 Skin=0;
};

UCLASS(Blueprintable)
class FENRUNNER_API AFenrunnerCharacter : public ACharacter {
    GENERATED_BODY()
public:
    AFenrunnerCharacter();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Assets") TObjectPtr<class USkeletalMesh> CreatureMesh;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Assets") TObjectPtr<class UAnimSequence> IdleAnimation;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Assets") TObjectPtr<class UAnimSequence> WalkAnimation;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Assets") TObjectPtr<class UAnimSequence> RunAnimation;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Assets") TObjectPtr<class UAnimSequence> BiteAnimation;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Abilities") TObjectPtr<UFenrunnerAbility> BiteAbility;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Abilities") TObjectPtr<UFenrunnerAbility> DashAbility;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Skin") bool bSunset=false;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Assets") TObjectPtr<UBlendSpace1D> Locomotion;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Abilities") TArray<TObjectPtr<UFenrunnerAbility>> BiteChoices;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Creature|Abilities") TArray<TObjectPtr<UFenrunnerAbility>> UtilityChoices;
    UPROPERTY(BlueprintReadOnly,Category="Creature|Loadout") int32 BiteChoice=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature|Loadout") int32 UtilityChoice=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature|Loadout") int32 TraitChoice=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature|Loadout") int32 SkinChoice=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature|Loadout") float GuardRemaining=0;
    bool bCustomizationOpen=false;
    int32 DraftBite=0,DraftUtility=0,DraftTrait=0,DraftSkin=0;
    bool CanCustomize() const;
    void ToggleCustomization();
    void PreviewSkin(int32 Index);
    bool ApplyCustomization();
    void CancelCustomization();
    bool SetLoadout(int32 Bite,int32 Utility,int32 Trait,int32 Skin,bool bPersist=true);
    bool RestoreProfile(const UFenrunnerProfile* Profile);
    UFenrunnerProfile* MakeProfile() const;
    FString SkinName() const;
    UPROPERTY(BlueprintReadOnly,Category="Creature") float Stamina=100;
    UPROPERTY(BlueprintReadOnly,Category="Creature") float Health=100;
    UPROPERTY(BlueprintReadOnly,Category="Creature") float ScentRemaining=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature") float ScentCooldown=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature") float DodgeRemaining=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature") float DodgeCooldown=0;
    UPROPERTY(BlueprintReadOnly,Category="Creature") bool bExhausted=false;
    UFUNCTION(BlueprintCallable,Category="Creature") void Scent();
    UFUNCTION(BlueprintCallable,Category="Creature") void Dodge();
    UFUNCTION(BlueprintCallable,Category="Creature") void Interact();
    UFUNCTION(BlueprintCallable,Category="Creature") void SetSprinting(bool Value) { bSprint=Value; }
    void ReceiveThreat(float Damage);
    void ToggleCursor();
    UPROPERTY(BlueprintReadOnly,Category="Creature") FString LastAction=TEXT("Q: scent food | E: gather | Space: evade Mireclaw | Tab: mouse look");
    UFUNCTION(BlueprintCallable,Category="Creature") void UseBite();
    UFUNCTION(BlueprintCallable,Category="Creature") void UseDash();
    UFUNCTION(BlueprintCallable,Category="Creature") void SwapSkin();
    UFUNCTION(BlueprintCallable,Category="Creature") void ResetShowcase();
    UFUNCTION(BlueprintPure,Category="Creature") float CooldownFor(UFenrunnerAbility* Ability) const;
private:
    UPROPERTY() TObjectPtr<class USpringArmComponent> Arm;
    UPROPERTY() TObjectPtr<class UCameraComponent> Camera;
    UPROPERTY() TObjectPtr<UFenrunnerAbility> PendingAbility;
    UPROPERTY() TObjectPtr<UAnimSequence> CurrentAnimation;
    TMap<UFenrunnerAbility*,float> Cooldowns;
    float ImpactRemaining=0;
    float AttackRemaining=0;
    bool bSprint=false;
    float RecoveryDelay=0;
    float SmoothedSpeed=0;
    bool bLocomotionPlaying=false;
    void TryAbility(UFenrunnerAbility* Ability);
    void MouseBite();
    void ApplySkin();
    void ApplySkinIndex(int32 Index);
    void LoadCustomization();
    bool SaveCustomization() const;
    bool bPreviousCursor=true;
    FRotator PreviousView;

    void Forward(float Value);
    void Right(float Value);
    void Turn(float Value);
    void Look(float Value);
    void SprintOn();
    void SprintOff();
};
