// Creature actions and editor-only blend-space authoring.
void UFenrunnerContentLibrary::Configure(UBlendSpace1D* Space,UAnimSequence* Idle,UAnimSequence* Walk,UAnimSequence* Run) {
#if WITH_EDITOR
    if(!Space) return;
    while(Space->GetNumberOfBlendSamples()>0) Space->DeleteSample(0);
    FBlendParameter& P=const_cast<FBlendParameter&>(Space->GetBlendParameter(0));
    P.DisplayName=TEXT("Speed (cm/s)"); P.Min=0; P.Max=360; P.GridNum=8;
    Space->TargetWeightInterpolationSpeedPerSec=6;
    Space->AddSample(Idle,FVector(0,0,0)); Space->AddSample(Walk,FVector(160,0,0)); Space->AddSample(Run,FVector(360,0,0));
    Space->ValidateSampleData(); Space->ResampleData(); Space->MarkPackageDirty();
#endif
}
void AFenrunnerCharacter::Scent() {
    if(bCustomizationOpen || Health<=0 || ScentCooldown>0 || Stamina<8) return;
    Stamina-=8; RecoveryDelay=1; ScentRemaining=8; ScentCooldown=10;
    LastAction=TEXT("Scent active: pale gold markers reveal food. Approach one and press E.");
}
void AFenrunnerCharacter::Dodge() {
    if(bCustomizationOpen || Health<=0 || DodgeCooldown>0 || Stamina<22 || AttackRemaining>0) return;
    Stamina-=22; RecoveryDelay=1.2f; DodgeRemaining=.4f; DodgeCooldown=1.4f;
    const FVector Direction=GetLastMovementInputVector().IsNearlyZero() ? GetActorRightVector() : GetLastMovementInputVector().GetSafeNormal2D();
    LaunchCharacter(Direction*650+FVector(0,0,80),true,true);
    LastAction=TEXT("Evade: brief protection, followed by recovery. Watch the warning ring.");
}
void AFenrunnerCharacter::Interact() {
    if(Health>0 && !bCustomizationOpen) if(auto* M=Cast<AFenrunnerShowcase>(GetWorld()->GetAuthGameMode())) M->Interact(this);
}
void AFenrunnerCharacter::ReceiveThreat(float Damage) {
    if(DodgeRemaining>0 || Health<=0) return;
    Health=FMath::Max(0.f,Health-FMath::Max(0.f,Damage)*(TraitChoice==1 ? .85f : 1.f)*(GuardRemaining>0 ? .6f : 1.f));
    LastAction=Health>0 ? TEXT("Territorial strike! Evade the wind-up or leave its reach.") : TEXT("Expedition lost. Press R to recover at the nest.");
}
void AFenrunnerCharacter::ToggleCursor() { if(bCustomizationOpen) return; if(auto* P=Cast<APlayerController>(GetController())) P->bShowMouseCursor=!P->bShowMouseCursor; }
