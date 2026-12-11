#include "FenrunnerShowcase.h"
#include "FenrunnerCharacter.h"
#include "Animation/AnimSequence.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/Canvas.h"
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
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Shape(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    Body->SetStaticMesh(Shape.Object); Body->SetRelativeScale3D(FVector(.8f,.8f,1.2f)); Body->SetCollisionProfileName(TEXT("BlockAll"));
    Label=CreateDefaultSubobject<UTextRenderComponent>(TEXT("TargetLabel")); Label->SetupAttachment(Body);
    Label->SetRelativeLocation(FVector(0,0,110)); Label->SetRelativeRotation(FRotator(0,180,0));
    Label->SetWorldSize(19); Label->SetHorizontalAlignment(EHTA_Center);
    Label->SetText(FText::FromString(TEXT("TRAINING POST 150 / 150")));
}
void AFenrunnerDummy::Hit(float Damage) {
    Health=FMath::Max(0.f,Health-Damage);
    Label->SetText(FText::FromString(FString::Printf(TEXT("TRAINING POST %.0f / 150"),Health)));
    Label->SetTextRenderColor(Health>0 ? FColor(255,210,125) : FColor(100,240,170));
}

AFenrunnerShowcase::AFenrunnerShowcase() {
    DefaultPawnClass=AFenrunnerCharacter::StaticClass(); HUDClass=AFenrunnerHUD::StaticClass();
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
    Block(FVector(200,0,-20),FVector(28,24,.4f),FLinearColor(.08f,.12f,.15f));
    for(int Side:{-1,1}) {
        Block(FVector(200,Side*1200,80),FVector(28,.15f,1.6f),FLinearColor(.15f,.25f,.29f));
        Block(FVector(200+Side*1400,0,80),FVector(.15f,24,1.6f),FLinearColor(.15f,.25f,.29f));
    }
    const TCHAR* Clips[]={TEXT("Idle"),TEXT("Walk"),TEXT("Run"),TEXT("Bite")};
    const TCHAR* Slots[]={TEXT("Body"),TEXT("Belly"),TEXT("Markings"),TEXT("Fins"),TEXT("Eye"),TEXT("Pupil"),TEXT("Claw")};
    USkeletalMesh* Mesh=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Fenrunner/Meshes/SK_Fenrunner.SK_Fenrunner"));
    for(int Index=0;Index<4;++Index) {
        const FVector P(-100+(Index%2)*650,Index<2 ? -650 : 650,20);
        Block(P-FVector(0,0,10),FVector(5.5f,3.2f,.2f),FLinearColor(.18f,.28f,.30f));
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
    Dummy=GetWorld()->SpawnActor<AFenrunnerDummy>(FVector(260,0,60),FRotator::ZeroRotator);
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
                Check(Clip && Clip->GetSkeleton()==Player->CreatureMesh->GetSkeleton() && Clip->GetPlayLength()>.5f,TEXT("animation shares creature skeleton and has duration"));
        }
        Check(Player->BiteAbility && Player->DashAbility && Player->BiteAbility!=Player->DashAbility,TEXT("two editable ability data assets assigned"));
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
    }
    const FString Report=FString::Printf(TEXT("{\"engine\":\"5.7.4\",\"imported_bones\":%d,\"failures\":%d,\"checks\":\"mesh, skeleton, clips, palettes, Blueprint defaults, ability activation and impact\"}\n"),Bones,Failures);
    FFileHelper::SaveStringToFile(Report,*(FPaths::ProjectSavedDir()/TEXT("fenrunner-validation.json")));
    UE_LOG(LogTemp,Display,TEXT("FENRUNNER_RESULT failures=%d bones=%d"),Failures,Bones);
    FPlatformMisc::RequestExitWithStatus(false,Failures ? 1 : 0);
#endif
}

void AFenrunnerHUD::DrawHUD() {
    Super::DrawHUD(); if(!Canvas) return;
    auto* Player=Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0)); if(!Player) return;
    DrawRect(FLinearColor(.015f,.025f,.04f,.9f),0,0,Canvas->SizeX,100);
    DrawText(TEXT("FENRUNNER / ORIGINAL CREATURE CONTENT PACK"),FLinearColor(.95f,.76f,.4f),24,16,GEngine->GetMediumFont(),1.15f);
    DrawText(TEXT("WASD move | Mouse look | Shift run | J/LMB bite | K dash bite | P skin | R reset"),FLinearColor::White,24,50,GEngine->GetMediumFont(),.8f);
    DrawText(TEXT("Idle / Walk / Run / Bite gallery | Blueprint-editable creature and ability assets"),FLinearColor(.4f,.85f,.75f),24,74,GEngine->GetMediumFont(),.8f);
    DrawRect(FLinearColor(.015f,.025f,.04f,.92f),20,Canvas->SizeY-110,Canvas->SizeX-40,92);
    DrawText(FString::Printf(TEXT("STAMINA %.0f / 100    J %.1fs    K %.1fs    SKIN %s"),Player->Stamina,Player->CooldownFor(Player->BiteAbility),Player->CooldownFor(Player->DashAbility),Player->bSunset ? TEXT("SUNSET") : TEXT("MARSH")),FLinearColor::White,36,Canvas->SizeY-94,GEngine->GetMediumFont());
    DrawText(Player->LastAction,FLinearColor(.4f,.85f,.75f),36,Canvas->SizeY-58,GEngine->GetMediumFont(),.85f);
}
