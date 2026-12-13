#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "MireclawEnemy.generated.h"

UENUM(BlueprintType)
enum class EMireclawState : uint8 { Patrol, Chase, Investigate, Windup, Recover, ReturnHome, Dead };

UCLASS()
class FENRUNNER_API AMireclawEnemy : public ACharacter {
    GENERATED_BODY()
public:
    AMireclawEnemy();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    UPROPERTY(BlueprintReadOnly) float Health=120;
    UPROPERTY(BlueprintReadOnly) EMireclawState State=EMireclawState::Patrol;
    UPROPERTY(BlueprintReadOnly) float WindupRemaining=0;
    UPROPERTY(BlueprintReadOnly) float RecoveryRemaining=0;
    UPROPERTY(BlueprintReadOnly) float MemoryRemaining=0;
    FVector Home,LastKnown,AttackDirection=FVector::ForwardVector;
    UPROPERTY() TObjectPtr<class USkeletalMesh> EnemyMesh;
    UPROPERTY() TObjectPtr<class UAnimSequence> IdleClip;
    UPROPERTY() TObjectPtr<class UAnimSequence> WalkClip;
    UPROPERTY() TObjectPtr<class UAnimSequence> AttackClip;
    UPROPERTY() TObjectPtr<class UAnimSequence> DeathClip;
    void UpdateBrain(float Dt,class AFenrunnerCharacter* Target);
    void ReceiveDamage(float Damage);
    void ResetEnemy();
    bool CanSee(class AFenrunnerCharacter* Target) const;
    FVector SteerToward(FVector Goal) const;
    FString StateName() const;
private:
    UPROPERTY() TObjectPtr<class UAnimSequence> Playing;
    int PatrolIndex=0;
    void MoveToward(FVector Goal);
    void Animate();
};
