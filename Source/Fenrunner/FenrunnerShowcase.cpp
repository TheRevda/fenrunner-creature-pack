#include "FenrunnerShowcase.h"
#include "FenrunnerCharacter.h"
#include "MireclawEnemy.h"
#include "Animation/AnimSequence.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "DrawDebugHelpers.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/SkeletalMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TextRenderActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

AFenrunnerDummy::AFenrunnerDummy() {
    Body=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("TrainingPost")); SetRootComponent(Body);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Shape(TEXT("/Game/Fenrunner/Habitat/SM_TrainingSnag.SM_TrainingSnag"));
    Body->SetStaticMesh(Shape.Object); Body->SetRelativeScale3D(FVector(1.1f,1.1f,1.f)); Body->SetCollisionProfileName(TEXT("BlockAll"));
    Label=CreateDefaultSubobject<UTextRenderComponent>(TEXT("TargetLabel")); Label->SetupAttachment(Body);
    Label->SetRelativeLocation(FVector(0,0,110)); Label->SetRelativeRotation(FRotator(0,180,0));
    Label->SetWorldSize(19); Label->SetHorizontalAlignment(EHTA_Center);
    Label->SetText(FText::FromString(TEXT("PRACTICE SNAG 150 / 150")));
}
void AFenrunnerDummy::Hit(float Damage) {
    Health=FMath::Max(0.f,Health-Damage);
    Label->SetText(FText::FromString(FString::Printf(TEXT("PRACTICE SNAG %.0f / 150"),Health)));
    Label->SetTextRenderColor(Health>0 ? FColor(255,210,125) : FColor(100,240,170));
}

AFenrunnerShowcase::AFenrunnerShowcase() {
    PrimaryActorTick.bCanEverTick=true; DefaultPawnClass=AFenrunnerCharacter::StaticClass(); HUDClass=AFenrunnerHUD::StaticClass();
    if(FPackageName::DoesPackageExist(TEXT("/Game/Fenrunner/Blueprints/BP_Fenrunner")))
        if(UClass* Blueprint=LoadClass<APawn>(nullptr,TEXT("/Game/Fenrunner/Blueprints/BP_Fenrunner.BP_Fenrunner_C"))) DefaultPawnClass=Blueprint;
}
void AFenrunnerShowcase::BeginPlay() {
    Super::BeginPlay();
    UStaticMesh* Cube=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
    UMaterialInterface* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fenrunner/Materials/M_FenrunnerTint.M_FenrunnerTint"));
    auto Block=[&](FVector Location,FVector Scale,FLinearColor Color) {
        AStaticMeshActor* Actor=GetWorld()->SpawnActor<AStaticMeshActor>(Location,FRotator::ZeroRotator);
        auto* Component=Actor->GetStaticMeshComponent(); Component->SetMobility(EComponentMobility::Movable);
        Component->SetStaticMesh(Cube); Component->SetWorldScale3D(Scale); Component->SetCollisionProfileName(TEXT("BlockAll"));
        if(Base) { auto* Mat=UMaterialInstanceDynamic::Create(Base,Actor); Mat->SetVectorParameterValue(TEXT("Tint"),Color); Component->SetMaterial(0,Mat); }
    };
#include "MarshHabitat.inl"
    const TCHAR* Clips[]={TEXT("Idle"),TEXT("Walk"),TEXT("Run"),TEXT("Bite")};
    const TCHAR* Slots[]={TEXT("Body"),TEXT("Belly"),TEXT("Markings"),TEXT("Fins"),TEXT("Eye"),TEXT("Pupil"),TEXT("Claw")};
    USkeletalMesh* Mesh=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Fenrunner/Meshes/SK_Fenrunner.SK_Fenrunner"));
    for(int Index=0;Index<4;++Index) {
        const FVector P(-600+(Index%2)*650,Index<2 ? -1000 : 1000,4);

        auto* Actor=GetWorld()->SpawnActor<ASkeletalMeshActor>(P-FVector(0,0,5),FRotator(0,Index<2 ? 90 : -90,0));
        auto* Component=Actor->GetSkeletalMeshComponent(); Component->SetSkeletalMesh(Mesh); Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        const FString ClipPath=FString::Printf(TEXT("/Game/Fenrunner/Animations/A_Fenrunner_%s.A_Fenrunner_%s"),Clips[Index],Clips[Index]);
        Component->SetAnimationMode(EAnimationMode::AnimationSingleNode); Component->PlayAnimation(LoadObject<UAnimSequence>(nullptr,*ClipPath),true);
        const TCHAR* Palette=Index%2 ? TEXT("Sunset") : TEXT("Marsh");
        for(int Slot=0;Slot<7;++Slot) {
            const FString Path=FString::Printf(TEXT("/Game/Fenrunner/Materials/MI_%s_%s.MI_%s_%s"),Palette,Slots[Slot],Palette,Slots[Slot]);
            Component->SetMaterial(Slot,LoadObject<UMaterialInterface>(nullptr,*Path));
        }
        auto* Text=GetWorld()->SpawnActor<ATextRenderActor>(P+FVector(0,0,180),FRotator(0,Index<2 ? 90 : -90,0));
        Text->GetTextRender()->SetText(FText::FromString(FString::Printf(TEXT("%s / %s"),Clips[Index],Palette)));
        Text->GetTextRender()->SetWorldSize(28); Text->GetTextRender()->SetHorizontalAlignment(EHTA_Center);
    }
    Enemy=GetWorld()->SpawnActor<AMireclawEnemy>(FVector(620,-500,80),FRotator(0,180,0));
    Dummy=GetWorld()->SpawnActor<AFenrunnerDummy>(FVector(260,0,0),FRotator::ZeroRotator);
    if(Base) { auto* Wood=UMaterialInstanceDynamic::Create(Base,Dummy); Wood->SetVectorParameterValue(TEXT("Tint"),FLinearColor(.22f,.14f,.075f)); Dummy->Body->SetMaterial(0,Wood); }
    bTour=FParse::Param(FCommandLine::Get(),TEXT("FenrunnerTour")); bOrbit=FParse::Param(FCommandLine::Get(),TEXT("FenrunnerOrbit"));
    if(FParse::Param(FCommandLine::Get(),TEXT("FenrunnerCombatDemo"))) StartCombatDemo();
    auto* Fog=GetWorld()->SpawnActor<AExponentialHeightFog>(); Fog->GetComponent()->SetFogDensity(.015f); Fog->GetComponent()->SetFogInscatteringColor(FLinearColor(.30f,.40f,.37f));
    auto* Sky=GetWorld()->SpawnActor<ASkyLight>(); Sky->GetLightComponent()->SetMobility(EComponentMobility::Movable); Sky->GetLightComponent()->SetIntensity(1.3f);
    ADirectionalLight* Key=GetWorld()->SpawnActor<ADirectionalLight>(FVector(0,0,500),FRotator(-45,-35,0));
    Key->GetLightComponent()->SetMobility(EComponentMobility::Movable); Key->GetLightComponent()->SetIntensity(4);
    ADirectionalLight* Fill=GetWorld()->SpawnActor<ADirectionalLight>(FVector(0,0,500),FRotator(-30,140,0));
    Fill->GetLightComponent()->SetMobility(EComponentMobility::Movable); Fill->GetLightComponent()->SetIntensity(1.4f);
    if(APlayerController* PC=UGameplayStatics::GetPlayerController(this,0)) PC->SetControlRotation(FRotator(-24,0,0));
#if !UE_BUILD_SHIPPING
    if(FParse::Param(FCommandLine::Get(),TEXT("FenrunnerValidate"))) {
        FTimerHandle Handle; GetWorldTimerManager().SetTimer(Handle,this,&AFenrunnerShowcase::ValidatePack,1.f,false);
    }
#endif
}

void AFenrunnerShowcase::ValidatePack() {
#if !UE_BUILD_SHIPPING
    int Failures=0;
    auto Check=[&](bool Value,const TCHAR* Name) {
        if(Value) { UE_LOG(LogTemp,Display,TEXT("FENRUNNER_CHECK PASS %s"),Name); }
        else { ++Failures; UE_LOG(LogTemp,Error,TEXT("FENRUNNER_CHECK FAIL %s"),Name); }
    };
    auto* Player=Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0));
    Check(Player && Dummy,TEXT("showcase player and training post exist"));
    int Bones=0;
    if(Player) {
        Check(Player->GetClass()->GetName().StartsWith(TEXT("BP_Fenrunner")),TEXT("playable creature uses generated Blueprint subclass"));
        Check(Player->CreatureMesh && Player->GetMesh()->GetSkeletalMeshAsset()==Player->CreatureMesh,TEXT("imported skeletal mesh applied"));
        if(Player->CreatureMesh) {
            Bones=Player->CreatureMesh->GetRefSkeleton().GetNum();
            Check(Bones>=22,TEXT("deform skeleton imported"));
            Check(Player->CreatureMesh->GetMaterials().Num()==7,TEXT("seven skin material slots imported"));
            const FVector Extent=Player->CreatureMesh->GetBounds().BoxExtent;
            Check(FMath::Max(Extent.X,Extent.Y)>150 && FMath::Max(Extent.X,Extent.Y)<240 && Extent.Z>50 && Extent.Z<90,TEXT("imported creature scale is centimeters"));
            for(UAnimSequence* Clip:{Player->IdleAnimation.Get(),Player->WalkAnimation.Get(),Player->RunAnimation.Get(),Player->BiteAnimation.Get()})
                Check(Clip && Clip->GetSkeleton()==Player->CreatureMesh->GetSkeleton() && Clip->GetPlayLength()>=.45f,TEXT("animation shares creature skeleton and has duration"));
        }
        Check(Player->BiteAbility && Player->DashAbility && Player->BiteAbility!=Player->DashAbility,TEXT("two editable ability data assets assigned"));
        Check(Player->Locomotion && Player->Locomotion->GetBlendSamples().Num()==3 && Player->Locomotion->GetSkeleton()==Player->CreatureMesh->GetSkeleton(),TEXT("cooked locomotion blend space has idle walk run samples on creature skeleton"));
        auto* Before=Player->GetMesh()->GetMaterial(0); Player->SwapSkin();
        Check(Player->bSunset && Player->GetMesh()->GetMaterial(0)!=Before,TEXT("skin swap applies sunset material"));
        Check(Player->GetMesh()->GetMaterial(0) && Player->GetMesh()->GetMaterial(0)->CheckMaterialUsage_Concurrent(MATUSAGE_SkeletalMesh),TEXT("cooked palette material supports skeletal rendering"));
        Player->SwapSkin(); Player->ResetShowcase();
        Player->SetActorLocation(FVector(0,0,88)); Player->SetActorRotation(FRotator::ZeroRotator);
        Player->UseBite();
        Check(Player->Stamina==85 && Dummy->Health==150,TEXT("bite spends configured cost and waits for impact"));
        Player->UseBite(); Check(Player->Stamina==85,TEXT("active attack rejects repeated activation"));
        Player->Tick(.3f);
        Check(Dummy->Health==126,TEXT("delayed bite applies configured damage to target"));
        Player->ResetShowcase();
        Check(Player->Stamina==100 && Dummy->Health==150,TEXT("reset restores target and resource"));
#include "ExpeditionChecks.inl"
#include "EnemyChecks.inl"
#include "CustomizationChecks.inl"
    }
    const FString Report=FString::Printf(TEXT("{\"engine\":\"5.7.4\",\"imported_bones\":%d,\"failures\":%d,\"checks\":\"mesh, skeleton, clips, PBR palettes, locomotion blend space, abilities, scent, evade, exhaustion, gathering, delivery, reset, loadout selection, skin preview and profile serialization\"}\n"),Bones,Failures);
    FFileHelper::SaveStringToFile(Report,*(FPaths::ProjectSavedDir()/TEXT("fenrunner-validation.json")));
    UE_LOG(LogTemp,Display,TEXT("FENRUNNER_RESULT failures=%d bones=%d"),Failures,Bones);
    FPlatformMisc::RequestExitWithStatus(false,Failures ? 1 : 0);
#endif
}

#include "HabitatGameplay.inl"

#include "CustomizationHUD.inl"
