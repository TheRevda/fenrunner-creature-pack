#include "FenrunnerCharacter.h"
#include "FenrunnerShowcase.h"
#include "MireclawEnemy.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Materials/MaterialInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

AFenrunnerCharacter::AFenrunnerCharacter() {
    PrimaryActorTick.bCanEverTick=true;
    GetCapsuleComponent()->InitCapsuleSize(45,88);
    GetMesh()->SetRelativeLocation(FVector(0,0,-93));
    GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Arm=CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraArm")); Arm->SetupAttachment(GetRootComponent());
    Arm->TargetArmLength=650; Arm->SocketOffset=FVector(0,0,30); Arm->bUsePawnControlRotation=true;
    Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("Camera")); Camera->SetupAttachment(Arm);
    bUseControllerRotationYaw=false; GetCharacterMovement()->bOrientRotationToMovement=true; GetCharacterMovement()->RotationRate=FRotator(0,260,0);
    GetCharacterMovement()->MaxWalkSpeed=160;
}
void AFenrunnerCharacter::BeginPlay() {
    Super::BeginPlay();
    GetMesh()->SetSkeletalMesh(CreatureMesh);
    if(CreatureMesh) GetMesh()->SetRelativeLocation(FVector(0,0,-GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()-CreatureMesh->GetBounds().GetBox().Min.Z));
    GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
    GetMesh()->PlayAnimation(Locomotion ? static_cast<UAnimationAsset*>(Locomotion.Get()) : IdleAnimation.Get(),true); CurrentAnimation=IdleAnimation; bLocomotionPlaying=Locomotion!=nullptr;
    LoadCustomization();
    ApplySkin();
    SetActorLocation(FVector(-200,0,88));
    if(APlayerController* PC=Cast<APlayerController>(GetController())) { PC->SetControlRotation(FRotator(-24,0,0)); PC->bEnableClickEvents=true; PC->bShowMouseCursor=true; }
}
void AFenrunnerCharacter::Tick(float Dt) {
    Super::Tick(Dt);
    if(bCustomizationOpen && !CanCustomize()) CancelCustomization();
    GuardRemaining=FMath::Max(0.f,GuardRemaining-Dt);
    RecoveryDelay=FMath::Max(0.f,RecoveryDelay-Dt);
    ScentRemaining=FMath::Max(0.f,ScentRemaining-Dt); ScentCooldown=FMath::Max(0.f,ScentCooldown-Dt);
    DodgeRemaining=FMath::Max(0.f,DodgeRemaining-Dt); DodgeCooldown=FMath::Max(0.f,DodgeCooldown-Dt);
    const bool Running=bSprint && !bExhausted && Health>0 && GetVelocity().Size2D()>80 && AttackRemaining<=0;
    if(Running) { Stamina=FMath::Max(0.f,Stamina-(TraitChoice==1 ? 22.f : 19.f)*Dt); RecoveryDelay=.8f; }
    else if(RecoveryDelay<=0 && Health>0) Stamina=FMath::Min(100.f,Stamina+(TraitChoice==0 ? 20.f : 16.f)*Dt);
    if(Stamina<=0) bExhausted=true;
    if(Stamina>=25) bExhausted=false;
    for(auto& Pair:Cooldowns) Pair.Value=FMath::Max(0.f,Pair.Value-Dt);
    GetCharacterMovement()->MaxWalkSpeed=Health<=0 ? 0.f : AttackRemaining>0 ? 60.f : Running ? 360.f : bExhausted ? 110.f : 160.f;
    if(PendingAbility) {
        ImpactRemaining-=Dt;
        if(ImpactRemaining<=0) {
            FHitResult Hit;
            FCollisionQueryParams Query(SCENE_QUERY_STAT(FenrunnerAbility),false,this);
            const FVector Start=GetActorLocation()+GetActorForwardVector()*50;
            const FVector End=GetActorLocation()+GetActorForwardVector()*PendingAbility->Reach;
            GetWorld()->SweepSingleByChannel(Hit,Start,End,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(35),Query);
            if(AFenrunnerDummy* Target=Cast<AFenrunnerDummy>(Hit.GetActor())) { Target->Hit(PendingAbility->Damage); LastAction=FString::Printf(TEXT("%s hit: %.0f damage"),*PendingAbility->DisplayName,PendingAbility->Damage); }
            else if(auto* Enemy=Cast<AMireclawEnemy>(Hit.GetActor())) { Enemy->ReceiveDamage(PendingAbility->Damage); LastAction=Enemy->Health>0 ? TEXT("Mireclaw hit. Watch its pincers and recover stamina.") : TEXT("Mireclaw defeated."); }
            else LastAction=PendingAbility->DisplayName+TEXT(" missed. Face the target and close the distance.");
            PendingAbility=nullptr;
        }
    }
    AttackRemaining=FMath::Max(0.f,AttackRemaining-Dt);
    if(AttackRemaining<=0) {
        if(Locomotion) {
            if(!bLocomotionPlaying) { GetMesh()->PlayAnimation(Locomotion,true); bLocomotionPlaying=true; }
            SmoothedSpeed=FMath::FInterpTo(SmoothedSpeed,GetVelocity().Size2D(),Dt,6);
            if(auto* I=GetMesh()->GetSingleNodeInstance()) I->SetBlendSpacePosition(FVector(SmoothedSpeed,0,0));
            return;
        }
        UAnimSequence* Next=GetVelocity().Size2D()>300 ? RunAnimation.Get() : GetVelocity().Size2D()>10 ? WalkAnimation.Get() : IdleAnimation.Get();
        if(Next!=CurrentAnimation) { GetMesh()->PlayAnimation(Next,true); CurrentAnimation=Next; }
    }
}
float AFenrunnerCharacter::CooldownFor(UFenrunnerAbility* Ability) const { return Cooldowns.FindRef(Ability); }
void AFenrunnerCharacter::TryAbility(UFenrunnerAbility* Ability) {
    if(bCustomizationOpen || !Ability || AttackRemaining>0 || Health<=0 || DodgeRemaining>0) return;
    if(!FMath::IsFinite(Ability->Damage) || !FMath::IsFinite(Ability->StaminaCost) || !FMath::IsFinite(Ability->Cooldown) || !FMath::IsFinite(Ability->Reach) || !FMath::IsFinite(Ability->ImpactDelay) || Ability->Damage<0 || Ability->StaminaCost<0 || Ability->Cooldown<=0 || Ability->Reach<=0 || Ability->ImpactDelay<0 || (Ability->bGuard && (!FMath::IsFinite(Ability->GuardDuration) || Ability->GuardDuration<=0))) { LastAction=TEXT("Invalid ability configuration"); return; }
    if(CooldownFor(Ability)>0) { LastAction=TEXT("Ability cooling down"); return; }
    if(Stamina<Ability->StaminaCost) { LastAction=TEXT("Not enough stamina"); return; }
    Stamina-=Ability->StaminaCost; RecoveryDelay=1.2f; Cooldowns.Add(Ability,Ability->Cooldown);
    if(Ability->bGuard) {
        GuardRemaining=Ability->GuardDuration;
        LastAction=FString::Printf(TEXT("Marsh Guard: 40%% less incoming damage for %.1f seconds."),Ability->GuardDuration);
        return;
    }
    PendingAbility=Ability; ImpactRemaining=Ability->ImpactDelay;
    AttackRemaining=FMath::Max(BiteAnimation ? BiteAnimation->GetPlayLength() : .75f,Ability->ImpactDelay);
    GetMesh()->PlayAnimation(BiteAnimation,false); CurrentAnimation=BiteAnimation; bLocomotionPlaying=false;
    LastAction=Ability->DisplayName;
    if(Ability->bLaunch) LaunchCharacter(GetActorForwardVector()*850+FVector(0,0,60),true,true);
}
void AFenrunnerCharacter::MouseBite() { if(auto* PC=Cast<APlayerController>(GetController())) if(!PC->bShowMouseCursor) UseBite(); }
void AFenrunnerCharacter::UseBite() { TryAbility(BiteAbility); }
void AFenrunnerCharacter::UseDash() { TryAbility(DashAbility); }
void AFenrunnerCharacter::ApplySkin() { ApplySkinIndex(SkinChoice); }
void AFenrunnerCharacter::ApplySkinIndex(int32 Index) {
    const TCHAR* Palettes[]={TEXT("Marsh"),TEXT("Sunset"),TEXT("Slate")};
    if(Index<0 || Index>2) return;
    const TCHAR* Slots[]={TEXT("Body"),TEXT("Belly"),TEXT("Markings"),TEXT("Fins"),TEXT("Eye"),TEXT("Pupil"),TEXT("Claw")};
    for(int Slot=0;Slot<7;++Slot) {
        const FString Path=FString::Printf(TEXT("/Game/Fenrunner/Materials/MI_%s_%s.MI_%s_%s"),Palettes[Index],Slots[Slot],Palettes[Index],Slots[Slot]);
        if(auto* Material=LoadObject<UMaterialInterface>(nullptr,*Path)) GetMesh()->SetMaterial(Slot,Material);
    }
}
void AFenrunnerCharacter::SwapSkin() {
    if(bCustomizationOpen) { PreviewSkin((DraftSkin+1)%3); return; }
    SetLoadout(BiteChoice,UtilityChoice,TraitChoice,(SkinChoice+1)%3);
}
void AFenrunnerCharacter::ResetShowcase() {
    if(bCustomizationOpen) CancelCustomization();
    GuardRemaining=0;
    Stamina=100; Health=100; bExhausted=false; RecoveryDelay=0; ScentRemaining=0; ScentCooldown=0; DodgeRemaining=0; DodgeCooldown=0;
    Cooldowns.Empty(); PendingAbility=nullptr; AttackRemaining=0; bSprint=false; GetCharacterMovement()->StopMovementImmediately();
    if(auto* M=Cast<AFenrunnerShowcase>(GetWorld()->GetAuthGameMode())) { M->ResetExpedition(); SetActorLocation(M->Nest+FVector(0,0,88)); }
    LastAction=TEXT("Expedition and encounter reset");
}
void AFenrunnerCharacter::Forward(float V) { if(Controller && !bCustomizationOpen) AddMovementInput(FRotationMatrix(FRotator(0,Controller->GetControlRotation().Yaw,0)).GetUnitAxis(EAxis::X),V); }
void AFenrunnerCharacter::Right(float V) {
    if(!Controller) return;
    if(bCustomizationOpen) {
        FRotator View=Controller->GetControlRotation();View.Yaw+=V*GetWorld()->GetDeltaSeconds()*60;
        Controller->SetControlRotation(View);return;
    }
    AddMovementInput(FRotationMatrix(FRotator(0,Controller->GetControlRotation().Yaw,0)).GetUnitAxis(EAxis::Y),V);
}
void AFenrunnerCharacter::Turn(float V) { if(auto* P=Cast<APlayerController>(GetController())) if(!P->bShowMouseCursor) AddControllerYawInput(V); }
void AFenrunnerCharacter::Look(float V) { if(auto* P=Cast<APlayerController>(GetController())) if(!P->bShowMouseCursor) AddControllerPitchInput(V); }
void AFenrunnerCharacter::SprintOn() { bSprint=true; }
void AFenrunnerCharacter::SprintOff() { bSprint=false; }
void AFenrunnerCharacter::SetupPlayerInputComponent(UInputComponent* Input) {
    Super::SetupPlayerInputComponent(Input);
    Input->BindAction("Customize",IE_Pressed,this,&AFenrunnerCharacter::ToggleCustomization);
    Input->BindAction("CancelCustomize",IE_Pressed,this,&AFenrunnerCharacter::CancelCustomization);
    Input->BindAction("Scent",IE_Pressed,this,&AFenrunnerCharacter::Scent);
    Input->BindAction("Dodge",IE_Pressed,this,&AFenrunnerCharacter::Dodge);
    Input->BindAction("Interact",IE_Pressed,this,&AFenrunnerCharacter::Interact);
    Input->BindAction("Cursor",IE_Pressed,this,&AFenrunnerCharacter::ToggleCursor);
    Input->BindAxis("Forward",this,&AFenrunnerCharacter::Forward); Input->BindAxis("Right",this,&AFenrunnerCharacter::Right);
    Input->BindAxis("Turn",this,&AFenrunnerCharacter::Turn); Input->BindAxis("Look",this,&AFenrunnerCharacter::Look);
    Input->BindAction("MouseBite",IE_Pressed,this,&AFenrunnerCharacter::MouseBite);
    Input->BindAction("Bite",IE_Pressed,this,&AFenrunnerCharacter::UseBite); Input->BindAction("Dash",IE_Pressed,this,&AFenrunnerCharacter::UseDash);
    Input->BindAction("Skin",IE_Pressed,this,&AFenrunnerCharacter::SwapSkin); Input->BindAction("Reset",IE_Pressed,this,&AFenrunnerCharacter::ResetShowcase);
    Input->BindAction("Sprint",IE_Pressed,this,&AFenrunnerCharacter::SprintOn); Input->BindAction("Sprint",IE_Released,this,&AFenrunnerCharacter::SprintOff);
}

#include "CreatureMechanics.inl"

#include "CreatureCustomization.inl"
