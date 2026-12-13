#include "MireclawEnemy.h"
#include "FenrunnerCharacter.h"
#include "FenrunnerShowcase.h"
#include "AIController.h"
#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"

AMireclawEnemy::AMireclawEnemy() {
    PrimaryActorTick.bCanEverTick=true;
    GetCapsuleComponent()->InitCapsuleSize(58,80);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    GetMesh()->SetRelativeLocation(FVector(0,0,-80));GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    AutoPossessAI=EAutoPossessAI::PlacedInWorldOrSpawned;AIControllerClass=AAIController::StaticClass();
    bUseControllerRotationYaw=false;GetCharacterMovement()->bOrientRotationToMovement=false;
    GetCharacterMovement()->MaxWalkSpeed=185;GetCharacterMovement()->MaxAcceleration=650;
    GetCharacterMovement()->BrakingDecelerationWalking=700;
}
void AMireclawEnemy::BeginPlay() {
    Super::BeginPlay();Home=GetActorLocation();SpawnDefaultController();
    EnemyMesh=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Fenrunner/Enemy/SK_Mireclaw.SK_Mireclaw"));
    GetMesh()->SetSkeletalMesh(EnemyMesh);GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
    if(EnemyMesh) GetMesh()->SetRelativeLocation(FVector(0,0,-GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()-EnemyMesh->GetBounds().GetBox().Min.Z));
    IdleClip=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Fenrunner/Enemy/A_Mireclaw_Idle.A_Mireclaw_Idle"));
    WalkClip=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Fenrunner/Enemy/A_Mireclaw_Walk.A_Mireclaw_Walk"));
    AttackClip=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Fenrunner/Enemy/A_Mireclaw_Attack.A_Mireclaw_Attack"));
    DeathClip=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Fenrunner/Enemy/A_Mireclaw_Death.A_Mireclaw_Death"));
    const TCHAR* Slots[]={TEXT("Shell"),TEXT("Joints"),TEXT("Ridge"),TEXT("Eye"),TEXT("Pupil")};
    for(int I=0;I<5;++I) {
        const FString P=FString::Printf(TEXT("/Game/Fenrunner/Enemy/MI_Mireclaw_%s.MI_Mireclaw_%s"),Slots[I],Slots[I]);
        GetMesh()->SetMaterial(I,LoadObject<UMaterialInterface>(nullptr,*P));
    }
    Animate();
}
FString AMireclawEnemy::StateName() const {
    switch(State) {
        case EMireclawState::Patrol:return TEXT("PATROLLING");case EMireclawState::Chase:return TEXT("PURSUING");
        case EMireclawState::Investigate:return TEXT("SEARCHING");case EMireclawState::Windup:return TEXT("PINCER WIND-UP");
        case EMireclawState::Recover:return TEXT("RECOVERING");case EMireclawState::ReturnHome:return TEXT("RETURNING");
        default:return TEXT("DEFEATED");
    }
}
bool AMireclawEnemy::CanSee(AFenrunnerCharacter* P) const {
    if(!P || P->Health<=0) return false;
    FVector Delta=P->GetActorLocation()-GetActorLocation();Delta.Z=0;const float Distance=Delta.Size();
    if(Distance>850) return false;
    if(Distance>240 && FVector::DotProduct(Delta.GetSafeNormal(),GetActorForwardVector())<.25f) return false;
    FHitResult Hit;FCollisionQueryParams Q(SCENE_QUERY_STAT(MireclawSight),false,this);
    bool Blocked=GetWorld()->LineTraceSingleByChannel(Hit,GetActorLocation()+FVector(0,0,20),P->GetActorLocation()+FVector(0,0,20),ECC_Visibility,Q);
    return !Blocked || Hit.GetActor()==P;
}
FVector AMireclawEnemy::SteerToward(FVector Goal) const {
    FVector Direction=(Goal-GetActorLocation()).GetSafeNormal2D();if(Direction.IsNearlyZero()) return Direction;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(MireclawSteer),false,this);
    FCollisionObjectQueryParams Objects;Objects.AddObjectTypesToQuery(ECC_WorldStatic);Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    auto Clear=[&](FVector D) {
        FHitResult Hit;
        return !GetWorld()->SweepSingleByObjectType(Hit,GetActorLocation(),GetActorLocation()+D*160,FQuat::Identity,Objects,FCollisionShape::MakeSphere(38),Q);
    };
    if(Clear(Direction)) return Direction;
    for(float Angle:{55.f,-55.f,100.f,-100.f,145.f,-145.f}) {
        FVector Alternative=Direction.RotateAngleAxis(Angle,FVector::UpVector);if(Clear(Alternative)) return Alternative;
    }
    return FVector::ZeroVector;
}
void AMireclawEnemy::MoveToward(FVector Goal) {
    FVector D=SteerToward(Goal);if(D.IsNearlyZero()) return;
    SetActorRotation(FMath::RInterpTo(GetActorRotation(),D.Rotation(),GetWorld()->GetDeltaSeconds(),5));AddMovementInput(D);
}
void AMireclawEnemy::UpdateBrain(float Dt,AFenrunnerCharacter* P) {
    if(Health<=0) {State=EMireclawState::Dead;return;}
    if(!P) return;
    const auto* Mode=Cast<AFenrunnerShowcase>(GetWorld()->GetAuthGameMode());
    const bool Safe=P->Health<=0 || (Mode && FVector::Dist2D(P->GetActorLocation(),Mode->Nest)<170);
    if(Safe && State!=EMireclawState::Patrol) {State=EMireclawState::ReturnHome;WindupRemaining=0;}
    if(State==EMireclawState::Windup) {
        GetCharacterMovement()->StopMovementImmediately();WindupRemaining-=Dt;
        if(WindupRemaining<=0) {
            const FVector To=P->GetActorLocation()-GetActorLocation();
            if(P->Health>0 && To.Size2D()<355 && FVector::DotProduct(To.GetSafeNormal2D(),AttackDirection)>.4f && CanSee(P)) P->ReceiveThreat(24);
            State=EMireclawState::Recover;RecoveryRemaining=1.1f;
        }
        return;
    }
    if(State==EMireclawState::Recover) {RecoveryRemaining-=Dt;if(RecoveryRemaining<=0) State=EMireclawState::Chase;return;}
    if(FVector::Dist2D(GetActorLocation(),Home)>1100) State=EMireclawState::ReturnHome;
    if(State==EMireclawState::ReturnHome) {
        GetCharacterMovement()->MaxWalkSpeed=150;
        if(FVector::Dist2D(GetActorLocation(),Home)>65) MoveToward(Home);else {State=EMireclawState::Patrol;MemoryRemaining=0;}
        return;
    }
    if(!Safe && CanSee(P)) {LastKnown=P->GetActorLocation();MemoryRemaining=4;State=EMireclawState::Chase;}
    else if(State==EMireclawState::Chase || State==EMireclawState::Investigate) {
        MemoryRemaining=FMath::Max(0.f,MemoryRemaining-Dt);State=MemoryRemaining>0 ? EMireclawState::Investigate : EMireclawState::ReturnHome;
    }
    if(State==EMireclawState::Chase) {
        GetCharacterMovement()->MaxWalkSpeed=225;
        if(FVector::Dist2D(GetActorLocation(),P->GetActorLocation())<310) {
            GetCharacterMovement()->StopMovementImmediately();AttackDirection=(P->GetActorLocation()-GetActorLocation()).GetSafeNormal2D();
            SetActorRotation(AttackDirection.Rotation());WindupRemaining=.72f;State=EMireclawState::Windup;
        } else MoveToward(LastKnown);
    } else if(State==EMireclawState::Investigate) MoveToward(LastKnown);
    else if(State==EMireclawState::Patrol) {
        GetCharacterMovement()->MaxWalkSpeed=100;
        const FVector Points[]={FVector(0,-180,0),FVector(-220,40,0),FVector(30,180,0),FVector(200,0,0)};
        FVector Goal=Home+Points[PatrolIndex%4];if(FVector::Dist2D(GetActorLocation(),Goal)<65) ++PatrolIndex;MoveToward(Goal);
    }
}
void AMireclawEnemy::Animate() {
    const bool Attacking=State==EMireclawState::Windup || (State==EMireclawState::Recover && RecoveryRemaining>.82f);
    UAnimSequence* Next=State==EMireclawState::Dead ? DeathClip.Get() : Attacking ? AttackClip.Get() : GetVelocity().Size2D()>10 ? WalkClip.Get() : IdleClip.Get();
    if(Next && Next!=Playing) {GetMesh()->PlayAnimation(Next,State!=EMireclawState::Dead && State!=EMireclawState::Windup);Playing=Next;}
    if(Next==WalkClip) GetMesh()->SetPlayRate(FMath::Clamp(GetVelocity().Size2D()/110.f,.45f,2.4f));else GetMesh()->SetPlayRate(1);
}
void AMireclawEnemy::Tick(float Dt) {Super::Tick(Dt);UpdateBrain(Dt,Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0)));Animate();}
void AMireclawEnemy::ReceiveDamage(float Damage) {
    if(Health<=0 || !FMath::IsFinite(Damage) || Damage<=0) return;
    Health=FMath::Max(0.f,Health-Damage);
    if(Health<=0) {State=EMireclawState::Dead;WindupRemaining=0;GetCharacterMovement()->StopMovementImmediately();GetCharacterMovement()->DisableMovement();GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);}
    else if(Damage>=35) {State=EMireclawState::Recover;RecoveryRemaining=.45f;WindupRemaining=0;}
    Animate();
}
void AMireclawEnemy::ResetEnemy() {
    Health=120;State=EMireclawState::Patrol;WindupRemaining=0;RecoveryRemaining=0;MemoryRemaining=0;PatrolIndex=0;
    GetCharacterMovement()->StopMovementImmediately();GetCharacterMovement()->SetMovementMode(MOVE_Walking);GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);SetActorLocation(Home);SetActorRotation(FRotator(0,180,0));Playing=nullptr;Animate();
}
