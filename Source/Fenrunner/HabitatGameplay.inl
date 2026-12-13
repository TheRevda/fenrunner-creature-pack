// Expedition simulation and HUD, included by FenrunnerShowcase.cpp.
void AFenrunnerShowcase::ResetExpedition() {
    Samples=0; bComplete=false; ThreatWindup=0; ThreatCooldown=2; bTour=false; bOrbit=false; TourStep=0; bCombatDemo=false;
    for(int I=0;I<Food.Num();++I) { Collected[I]=false; if(Food[I]) Food[I]->SetActorHiddenInGame(false); }
    if(Dummy) { Dummy->Health=150; Dummy->Hit(0); }
    if(Enemy) Enemy->ResetEnemy();
}
void AFenrunnerShowcase::StartTour() {
    if(auto* P=Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0))) { P->ResetShowcase(); P->SetActorLocation(FVector(0,0,88)); }
    TourTime=0; TourStep=0; bTour=true; bOrbit=false;
}
void AFenrunnerShowcase::StartCombatDemo() {
    if(!Enemy) return;
    if(auto* P=Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0))) {
        P->ResetShowcase();P->SetActorLocation(Enemy->Home-FVector(450,0,0)+FVector(0,0,8));P->SetActorRotation(FRotator::ZeroRotator);
    }
    bCombatDemo=true;bCombatRest=false;CombatClock=0;
}
FString AFenrunnerShowcase::Objective() const {
    if(bCombatDemo && Enemy) return Enemy->Health>0 ? TEXT("MIRECLAW ENCOUNTER / Evade the pincers, counterattack, recover stamina") : TEXT("ENCOUNTER COMPLETE / Mireclaw defeated. R: reset");
    if(bComplete) return TEXT("EXPEDITION COMPLETE / all three caches returned. R: replay");
    return Samples<3 ? FString::Printf(TEXT("MARSH PROVISIONS / Food caches %d / 3. Q: scent | E: gather nearby"),Samples) : TEXT("RETURN TO THE NEST / Approach the pale ring, then press E to deliver.");
}
void AFenrunnerShowcase::Interact(AFenrunnerCharacter* P) {
    if(!P || P->Health<=0 || bComplete) return;
    if(Samples==3 && FVector::Dist2D(P->GetActorLocation(),Nest)<180) {
        bComplete=true; P->Health=100; P->LastAction=TEXT("Nest provisioned. Health restored. Expedition complete."); return;
    }
    for(int I=0;I<Food.Num();++I) if(!Collected[I] && Food[I] && FVector::Dist2D(P->GetActorLocation(),Food[I]->GetActorLocation())<180) {
        Collected[I]=true; Food[I]->SetActorHiddenInGame(true); ++Samples;
        P->Stamina=FMath::Min(100.f,P->Stamina+12); P->LastAction=TEXT("Food secured. Each cache can be harvested once."); return;
    }
    P->LastAction=TEXT("Nothing to gather here. Q reveals food caches; approach one and press E.");
}
void AFenrunnerShowcase::Tick(float Dt) {
    Super::Tick(Dt);
    auto* P=Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0)); if(!P || !Dummy) return;
    TourTime+=Dt;
    if(bCombatDemo && Enemy && P->GetController()) {
        CombatClock+=Dt;
        const FVector Toward=(Enemy->GetActorLocation()-P->GetActorLocation()).GetSafeNormal2D();
        const float Distance=FVector::Dist2D(P->GetActorLocation(),Enemy->GetActorLocation());
        P->GetController()->SetControlRotation(FRotator(-18,Toward.Rotation().Yaw,0));
        if(CombatClock>2 && Enemy->Health>0 && P->Health>0) {
            if(P->Stamina<35) bCombatRest=true;
            if(P->Stamina>=80) bCombatRest=false;
            if(bCombatRest) P->AddMovementInput(-Toward);
            else {
                if(Distance>295) P->AddMovementInput(Toward);
                if(Enemy->State==EMireclawState::Windup && Enemy->WindupRemaining<.28f) P->Dodge();
                if(Enemy->State==EMireclawState::Recover && Distance<335) {P->SetActorRotation(Toward.Rotation());P->UseBite();}
            }
        }
    }
    if((bTour || bOrbit) && P->GetController()) {
        if(bOrbit) P->GetController()->SetControlRotation(FRotator(-17,FMath::Fmod(TourTime*14,360.f),0));
        else {
            static const FVector Waypoints[]={FVector(-10,0,88),FVector(120,-380,88),FVector(650,240,88),FVector(-300,570,88),FVector(-200,0,88)};
            if(TourTime>1 && P->ScentCooldown<=0 && TourStep<4) P->Scent();
            if(TourTime>2 && TourStep<5) {
                FVector Direction=Waypoints[TourStep]-P->GetActorLocation(); Direction.Z=0;
                P->GetController()->SetControlRotation(FRotator(-20,Direction.Rotation().Yaw,0));
                if(Direction.Size2D()>90) P->AddMovementInput(Direction.GetSafeNormal());
                else { if(TourStep==0) { P->SetActorRotation(FRotator::ZeroRotator); P->UseBite(); } else P->Interact(); ++TourStep; }
            }
            if(ThreatWindup>0 && ThreatWindup<.55f && P->DodgeCooldown<=0) P->Dodge();
        }
    }
    if(P->GuardRemaining>0) DrawDebugCircle(GetWorld(),P->GetActorLocation()-FVector(0,0,74),105,40,FColor(100,210,190),false,-1,0,3,FVector(1,0,0),FVector(0,1,0),false);
    ThreatWindup=Enemy ? Enemy->WindupRemaining : 0;
    if(Enemy && Enemy->State==EMireclawState::Windup) DrawDebugCircle(GetWorld(),Enemy->GetActorLocation()-FVector(0,0,70),355,48,FColor(240,145,55),false,-1,0,3,FVector(1,0,0),FVector(0,1,0),false);
    DrawDebugCircle(GetWorld(),Nest+FVector(0,0,8),115,48,FColor(150,200,180),false,-1,0,2,FVector(1,0,0),FVector(0,1,0),false);
    if(P->ScentRemaining>0) for(int I=0;I<Food.Num();++I) if(!Collected[I]) {
        FVector At=Food[I]->GetActorLocation(); DrawDebugCircle(GetWorld(),At+FVector(0,0,8),70,32,FColor(235,207,128),false,-1,0,2,FVector(1,0,0),FVector(0,1,0),false);
        DrawDebugLine(GetWorld(),At+FVector(0,0,12),At+FVector(0,0,160),FColor(235,207,128),false,-1,0,2);
    }
}
void AFenrunnerHUD::DrawHUD() {
    Super::DrawHUD(); if(!Canvas) return;
    auto* P=Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0)); if(!P) return;
    if(P->bCustomizationOpen) { DrawCustomization(P); return; }
    auto* Mode=Cast<AFenrunnerShowcase>(GetWorld()->GetAuthGameMode());
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    DrawRect(FLinearColor(.018f,.028f,.025f,.92f),0,0,W,96);
    DrawRect(FLinearColor(.22f,.26f,.18f,.95f),W-445,12,130,26);
    DrawText(TEXT("C / LOADOUT"),FLinearColor(.92f,.85f,.65f),W-435,17,GEngine->GetSmallFont());
    AddHitBox(FVector2D(W-445,12),FVector2D(130,26),TEXT("Loadout"),true);
    DrawText(TEXT("FENRUNNER / MARSH PROVISIONS"),FLinearColor(.85f,.78f,.55f),26,14,GEngine->GetMediumFont(),1.1f);
    DrawRect(FLinearColor(.16f,.23f,.19f,.95f),W-155,12,130,26);
    DrawText(TEXT("GUIDED TOUR"),FLinearColor(.9f,.85f,.65f),W-143,17,GEngine->GetSmallFont());
    AddHitBox(FVector2D(W-155,12),FVector2D(130,26),TEXT("Tour"),true);
    DrawRect(FLinearColor(.26f,.16f,.09f,.95f),W-300,12,130,26);
    DrawText(TEXT("AI ENCOUNTER"),FLinearColor(.95f,.8f,.6f),W-290,17,GEngine->GetSmallFont());
    AddHitBox(FVector2D(W-300,12),FVector2D(130,26),TEXT("Combat"),true);
    DrawText(Mode ? Mode->Objective() : TEXT(""),FLinearColor(.65f,.85f,.71f),26,46,GEngine->GetMediumFont(),.85f);
    DrawText(TEXT("WASD move | Tab/mouse look | Shift sprint | J/LMB bite | K utility | Space evade | Q scent | E gather | C loadout | R reset"),FLinearColor(.73f,.76f,.70f),26,74,GEngine->GetSmallFont(),.95f);
    if(Mode && Mode->Enemy && FVector::Dist2D(P->GetActorLocation(),Mode->Enemy->GetActorLocation())<1200) {
        auto* E=Mode->Enemy.Get();
        DrawRect(FLinearColor(.025f,.02f,.015f,.9f),W/2-170,135,340,42);
        DrawText(FString::Printf(TEXT("MIRECLAW / %s / %.0f"),*E->StateName(),E->Health),FLinearColor(.9f,.65f,.35f),W/2-155,140,GEngine->GetSmallFont());
        DrawRect(FLinearColor(.3f,.16f,.1f),W/2-155,162,310,5);DrawRect(FLinearColor(.85f,.42f,.15f),W/2-155,162,310*E->Health/120,5);
    }
    DrawRect(FLinearColor(.018f,.028f,.025f,.94f),20,H-120,W-40,104);
    DrawText(FString::Printf(TEXT("HEALTH %.0f"),P->Health),FLinearColor(.85f,.65f,.53f),36,H-108,GEngine->GetSmallFont());
    DrawRect(FLinearColor(.12f,.15f,.13f),36,H-86,180,7); DrawRect(FLinearColor(.65f,.36f,.25f),36,H-86,180*P->Health/100,7);
    DrawText(FString::Printf(TEXT("STAMINA %.0f%s"),P->Stamina,P->bExhausted ? TEXT(" / EXHAUSTED") : TEXT("")),FLinearColor(.72f,.82f,.62f),245,H-108,GEngine->GetSmallFont());
    DrawRect(FLinearColor(.12f,.15f,.13f),245,H-86,210,7); DrawRect(FLinearColor(.45f,.67f,.42f),245,H-86,210*P->Stamina/100,7);
    DrawText(FString::Printf(TEXT("J %.1f   K %.1f   EVADE %.1f   SCENT %.1f"),P->CooldownFor(P->BiteAbility),P->CooldownFor(P->DashAbility),P->DodgeCooldown,P->ScentCooldown),FLinearColor(.85f,.81f,.65f),490,H-104,GEngine->GetSmallFont());
    DrawText((P->BiteAbility ? P->BiteAbility->DisplayName : TEXT("Unassigned"))+TEXT(" / ")+(P->DashAbility ? P->DashAbility->DisplayName : TEXT("Unassigned"))+(P->GuardRemaining>0 ? TEXT(" / GUARD ACTIVE") : TEXT("")),FLinearColor(.85f,.81f,.65f),490,H-83,GEngine->GetSmallFont());
    auto SkillIcon=[&](UFenrunnerAbility* Ability,float X,const TCHAR* Key) {
        if(!Ability || !Ability->Icon) return;
        DrawTexture(Ability->Icon,X,H-111,46,46,0,0,1,1,FLinearColor::White,BLEND_Opaque);
        const float Fraction=FMath::Clamp(P->CooldownFor(Ability)/Ability->Cooldown,0.f,1.f);
        if(Fraction>0) DrawRect(FLinearColor(0,0,0,.72f),X,H-111,46,46*Fraction);
        DrawText(Key,FLinearColor(.95f,.84f,.58f),X+3,H-110,GEngine->GetSmallFont());
    };
    SkillIcon(P->BiteAbility,W-155,TEXT("J"));SkillIcon(P->DashAbility,W-97,TEXT("K"));
    DrawText(P->LastAction,FLinearColor(.66f,.83f,.73f),36,H-61,GEngine->GetMediumFont(),.8f);
    if(Mode && Mode->ThreatWindup>0) DrawText(TEXT("MIRECLAW PINCER STRIKE / EVADE OR LEAVE ITS REACH"),FLinearColor(1,.62f,.24f),36,H-36,GEngine->GetSmallFont());
    if(Mode && (Mode->bTour || Mode->bOrbit)) DrawText(Mode->bOrbit ? TEXT("MODEL REVIEW / scripted camera, real-time packaged build") : TEXT("GUIDED DEMO / automated inputs, real gameplay systems"),FLinearColor(.83f,.78f,.6f),26,108,GEngine->GetSmallFont());
    if(Mode && Mode->bCombatDemo) DrawText(TEXT("AI ENCOUNTER / automated player inputs, autonomous enemy AI"),FLinearColor(.95f,.75f,.5f),26,108,GEngine->GetSmallFont());
}
void AFenrunnerHUD::NotifyHitBoxClick(FName BoxName) {
    Super::NotifyHitBoxClick(BoxName);
    if(auto* P=Cast<AFenrunnerCharacter>(UGameplayStatics::GetPlayerCharacter(this,0))) {
        if(BoxName==TEXT("Loadout")) {P->ToggleCustomization();return;}
        if(P->bCustomizationOpen) {HandleCustomization(BoxName,P);return;}
    }
    if(BoxName==TEXT("Tour")) if(auto* M=Cast<AFenrunnerShowcase>(GetWorld()->GetAuthGameMode())) M->StartTour();
    if(BoxName==TEXT("Combat")) if(auto* M=Cast<AFenrunnerShowcase>(GetWorld()->GetAuthGameMode())) M->StartCombatDemo();
}
