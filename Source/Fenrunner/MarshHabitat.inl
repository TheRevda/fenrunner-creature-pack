// Original project-owned visual meshes; simple invisible floor collision.
Block(FVector(0,0,-25),FVector(42,36,.4f),FLinearColor(.09f,.12f,.065f));
auto Habitat=[&](const TCHAR* Name,FVector Position,FVector Scale,FLinearColor Color,bool Collision=false) {
    auto* A=GetWorld()->SpawnActor<AStaticMeshActor>(Position,FRotator::ZeroRotator);
    auto* C=A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable);
    const FString Path=FString::Printf(TEXT("/Game/Fenrunner/Habitat/%s.%s"),Name,Name);
    C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*Path)); C->SetWorldScale3D(Scale);
    C->SetCollisionEnabled(Collision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    if(Base) { auto* M=UMaterialInstanceDynamic::Create(Base,A); M->SetVectorParameterValue(TEXT("Tint"),Color); C->SetMaterial(0,M); }
    return A;
};
Habitat(TEXT("SM_MarshTerrain"),FVector(0,0,0),FVector(1),FLinearColor(.16f,.19f,.10f));
Habitat(TEXT("SM_WaterSheet"),FVector(150,1050,-1),FVector(1),FLinearColor(.075f,.14f,.15f));
FRandomStream Random(3917);
for(int I=0;I<110;++I) {
    float A=Random.FRandRange(0,2*PI), R=Random.FRandRange(1000,1750);
    auto* Reed=Habitat(TEXT("SM_ReedCluster"),FVector(FMath::Cos(A)*R,FMath::Sin(A)*R,-5),FVector(Random.FRandRange(.65f,1.4f)),FLinearColor(.14f+Random.FRand()*.08f,.21f,.075f));
    Reed->SetActorRotation(FRotator(0,Random.FRandRange(0,360),0));
}
for(int I=0;I<34;++I) {
    float A=I*2*PI/34;
    auto* Rock=Habitat(TEXT("SM_MarshRock"),FVector(FMath::Cos(A)*1700,FMath::Sin(A)*1430,-18),FVector(Random.FRandRange(.6f,1.65f)),FLinearColor(.19f,.22f,.18f),true);
    Rock->SetActorRotation(FRotator(0,Random.FRandRange(0,360),0));
}
for(int I=0;I<10;++I) {
    float A=I*2*PI/10; Habitat(TEXT("SM_MarshRock"),Nest+FVector(FMath::Cos(A)*110,FMath::Sin(A)*110,-28),FVector(.32f),FLinearColor(.25f,.27f,.19f));
}
for(FVector At:{FVector(120,-380,0),FVector(650,240,0),FVector(-300,570,0)}) {
    Food.Add(Habitat(TEXT("SM_ReedCluster"),At,FVector(.38f),FLinearColor(.44f,.37f,.16f))); Collected.Add(false);
}
