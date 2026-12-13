// Original illustrated skill selector; coordinates and hit regions share one scale.
void AFenrunnerHUD::DrawCustomization(AFenrunnerCharacter* P) {
    const float S=FMath::Min(Canvas->SizeX/1280.f,Canvas->SizeY/720.f);
    const FLinearColor Gold(.86f,.75f,.48f),Text(.83f,.88f,.81f),Muted(.57f,.67f,.61f);
    auto Rect=[&](FLinearColor C,float X,float Y,float W,float H){DrawRect(C,X*S,Y*S,W*S,H*S);};
    auto Label=[&](const FString& T,float X,float Y,float Scale=1.f,FLinearColor C=FLinearColor(.83f,.88f,.81f)) {
        DrawText(T,C,X*S,Y*S,GEngine->GetSmallFont(),Scale*S);
    };
    auto Hit=[&](FName Id,float X,float Y,float W,float H) {AddHitBox(FVector2D(X*S,Y*S),FVector2D(W*S,H*S),Id,true,10);};
    auto Choice=[&](bool Utility,int32 Index)->UFenrunnerAbility* {
        const auto& Options=Utility ? P->UtilityChoices : P->BiteChoices;
        return Options.IsValidIndex(Index) ? Options[Index].Get() : nullptr;
    };
    auto Skill=[&](FName Id,UFenrunnerAbility* A,float X,float Y,bool Selected) {
        Rect(Selected ? Gold : FLinearColor(.15f,.24f,.20f),X-3,Y-3,118,118);
        if(A && A->Icon) DrawTexture(A->Icon,X*S,Y*S,112*S,112*S,0,0,1,1,FLinearColor::White,BLEND_Opaque);
        else {Rect(FLinearColor(.04f,.08f,.06f),X,Y,112,112);Label(TEXT("Unavailable"),X+12,Y+45);}
        if(Selected) {Rect(Gold,X+90,Y+3,18,18);Label(TEXT("+"),X+95,Y+2,1.1f,FLinearColor(.03f,.07f,.05f));}
        Label(A ? A->DisplayName : TEXT("Unavailable"),X,Y+122,.97f,Selected ? Gold : Muted);
        Hit(Id,X-3,Y-3,118,143);
    };
    auto Detail=[&](UFenrunnerAbility* A,float Y) {
        if(!A) return;
        Label(A->DisplayName,320,Y,1.3f,Gold);
        Label(FString::Printf(TEXT("%.0f STAMINA   /   %.1fs COOLDOWN"),A->StaminaCost,A->Cooldown),320,Y+29,.95f);
        Label(A->bGuard ? FString::Printf(TEXT("DEFENSE / %.1fs duration"),A->GuardDuration) : FString::Printf(TEXT("%.0f DAMAGE / %.2fs wind-up"),A->Damage,A->ImpactDelay),320,Y+51,1.f);
        TArray<FString> Words;A->Description.ParseIntoArray(Words,TEXT(" "),true);
        FString Line;float Row=Y+80;
        for(const auto& Word:Words) {
            if(Line.Len()+Word.Len()>43) {Label(Line,320,Row,.9f,Muted);Row+=17;Line.Empty();}
            if(!Line.IsEmpty()) Line+=TEXT(" ");Line+=Word;
        }
        if(!Line.IsEmpty()) Label(Line,320,Row,.9f,Muted);
    };
    Rect(FLinearColor(.018f,.035f,.03f,.97f),20,20,664,684);
    Label(TEXT("FENRUNNER / NEST ADAPTATIONS"),42,38,1.35f,Gold);
    Label(TEXT("Choose your instincts. Shape your survival."),42,68,1.f,Muted);
    Rect(FLinearColor(.22f,.32f,.25f),42,96,620,1);
    Label(TEXT("J / BITE"),42,111,1.05f,Gold);
    Skill(TEXT("Bite0"),Choice(false,0),42,140,P->DraftBite==0);
    Skill(TEXT("Bite1"),Choice(false,1),184,140,P->DraftBite==1);
    Detail(Choice(false,P->DraftBite),140);
    Label(TEXT("K / UTILITY"),42,301,1.05f,Gold);
    Skill(TEXT("Utility0"),Choice(true,0),42,330,P->DraftUtility==0);
    Skill(TEXT("Utility1"),Choice(true,1),184,330,P->DraftUtility==1);
    Detail(Choice(true,P->DraftUtility),330);
    auto Tab=[&](FName Id,const FString& Title,const FString& Description,float X,float Y,float W,bool Selected) {
        Rect(Selected ? FLinearColor(.13f,.20f,.15f) : FLinearColor(.035f,.065f,.05f),X,Y,W,42);
        if(Selected) Rect(Gold,X,Y,3,42);
        Label(Title,X+12,Y+5,1.02f,Selected ? Gold : Text);
        Label(Description,X+12,Y+24,.85f,Muted);Hit(Id,X,Y,W,42);
    };
    Label(TEXT("PASSIVE TRAIT"),42,487,.95f,Gold);
    Tab(TEXT("Trait0"),TEXT("Trailrunner"),TEXT("Recovery 20/s | Sprint 19/s"),42,510,302,P->DraftTrait==0);
    Tab(TEXT("Trait1"),TEXT("Ironhide"),TEXT("15% defense | Recovery 16/s | Sprint 22/s"),360,510,302,P->DraftTrait==1);
    Label(TEXT("COSMETIC SKIN / CLICK TO PREVIEW"),42,569,.95f,Gold);
    Tab(TEXT("Skin0"),TEXT("Marsh Reed"),TEXT("Moss / pale reeds"),42,592,196,P->DraftSkin==0);
    Tab(TEXT("Skin1"),TEXT("Sunset Ochre"),TEXT("Warm amber markings"),254,592,196,P->DraftSkin==1);
    Tab(TEXT("Skin2"),TEXT("Slate Rain"),TEXT("Blue-gray / gold eyes"),466,592,196,P->DraftSkin==2);
    Rect(FLinearColor(.29f,.34f,.20f),42,651,302,36);Label(TEXT("APPLY & SAVE"),125,659,1.1f,Gold);Hit(TEXT("ApplyLoadout"),42,651,302,36);
    Rect(FLinearColor(.08f,.13f,.10f),360,651,302,36);Label(TEXT("CANCEL / ESC"),450,659,1.1f);Hit(TEXT("CancelLoadout"),360,651,302,36);
    Rect(FLinearColor(.02f,.04f,.035f,.85f),720,590,520,76);
    Label(TEXT("LIVE CREATURE / A & D TO ORBIT"),740,604,1.05f,Gold);
    Label(TEXT("Cosmetic skins. No resource refill. The world keeps moving."),740,630,.9f);
}
bool AFenrunnerHUD::HandleCustomization(FName Name,AFenrunnerCharacter* P) {
    if(Name==TEXT("Bite0")) P->DraftBite=0;
    else if(Name==TEXT("Bite1")) P->DraftBite=1;
    else if(Name==TEXT("Utility0")) P->DraftUtility=0;
    else if(Name==TEXT("Utility1")) P->DraftUtility=1;
    else if(Name==TEXT("Trait0")) P->DraftTrait=0;
    else if(Name==TEXT("Trait1")) P->DraftTrait=1;
    else if(Name==TEXT("Skin0")) P->PreviewSkin(0);
    else if(Name==TEXT("Skin1")) P->PreviewSkin(1);
    else if(Name==TEXT("Skin2")) P->PreviewSkin(2);
    else if(Name==TEXT("ApplyLoadout")) P->ApplyCustomization();
    else if(Name==TEXT("CancelLoadout")) P->CancelCustomization();
    else return false;
    return true;
}
