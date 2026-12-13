// Loadout rules and versioned local profile. This is a standalone UE system.
bool AFenrunnerCharacter::CanCustomize() const {
    const auto* Mode=Cast<AFenrunnerShowcase>(GetWorld()->GetAuthGameMode());
    if(!Mode || Health<=0 || AttackRemaining>0 || DodgeRemaining>0 || DodgeCooldown>0 || ScentCooldown>0 || GuardRemaining>0 ||
       FVector::Dist2D(GetActorLocation(),Mode->Nest)>210 || GetVelocity().Size2D()>15) return false;
    if(Mode->bTour || Mode->bCombatDemo || Mode->bOrbit) return false;
    if(Mode->Enemy && Mode->Enemy->Health>0 && FVector::Dist2D(GetActorLocation(),Mode->Enemy->GetActorLocation())<650) return false;
    for(const auto& Entry:Cooldowns) if(Entry.Value>0) return false;
    return true;
}
UFenrunnerProfile* AFenrunnerCharacter::MakeProfile() const {
    auto* Profile=NewObject<UFenrunnerProfile>();
    Profile->Bite=BiteChoice; Profile->Utility=UtilityChoice; Profile->Trait=TraitChoice; Profile->Skin=SkinChoice;
    return Profile;
}
bool AFenrunnerCharacter::RestoreProfile(const UFenrunnerProfile* Profile) {
    if(!Profile || Profile->Version!=1 || !BiteChoices.IsValidIndex(Profile->Bite) ||
       !UtilityChoices.IsValidIndex(Profile->Utility) || Profile->Trait<0 || Profile->Trait>1 || Profile->Skin<0 || Profile->Skin>2 ||
       !BiteChoices[Profile->Bite] || !UtilityChoices[Profile->Utility]) return false;
    BiteChoice=Profile->Bite; UtilityChoice=Profile->Utility; TraitChoice=Profile->Trait; SkinChoice=Profile->Skin;
    BiteAbility=BiteChoices[BiteChoice]; DashAbility=UtilityChoices[UtilityChoice]; bSunset=SkinChoice==1;
    ApplySkin(); return true;
}
void AFenrunnerCharacter::LoadCustomization() {
    SkinChoice=bSunset ? 1 : 0;
    // Deterministic validation never reads or overwrites the player's profile.
    if(FParse::Param(FCommandLine::Get(),TEXT("FenrunnerValidate"))) return;
    if(UGameplayStatics::DoesSaveGameExist(TEXT("FenrunnerLoadoutV1"),0)) {
        if(!RestoreProfile(Cast<UFenrunnerProfile>(UGameplayStatics::LoadGameFromSlot(TEXT("FenrunnerLoadoutV1"),0))))
            LastAction=TEXT("Saved loadout was unreadable or incompatible. Using creature defaults.");
    }
}
bool AFenrunnerCharacter::SaveCustomization() const {
    if(FParse::Param(FCommandLine::Get(),TEXT("FenrunnerValidate"))) return true;
    return UGameplayStatics::SaveGameToSlot(MakeProfile(),TEXT("FenrunnerLoadoutV1"),0);
}
bool AFenrunnerCharacter::SetLoadout(int32 Bite,int32 Utility,int32 Trait,int32 Skin,bool bPersist) {
    if(!CanCustomize()) { LastAction=TEXT("Return to the nest, stop moving, and wait for cooldowns before adapting."); return false; }
    auto* Profile=NewObject<UFenrunnerProfile>(); Profile->Bite=Bite;Profile->Utility=Utility;Profile->Trait=Trait;Profile->Skin=Skin;
    if(!RestoreProfile(Profile)) {LastAction=TEXT("Invalid loadout. No changes applied.");return false;}
    LastAction=bPersist && !SaveCustomization() ? TEXT("Loadout equipped, but the profile could not be saved.") : TEXT("Loadout equipped. Skins are cosmetic; health and stamina were not refilled.");
    return true;
}
FString AFenrunnerCharacter::SkinName() const {
    static const TCHAR* Names[]={TEXT("Marsh Reed"),TEXT("Sunset Ochre"),TEXT("Slate Rain")};
    return Names[FMath::Clamp(SkinChoice,0,2)];
}
void AFenrunnerCharacter::ToggleCustomization() {
    if(bCustomizationOpen) {CancelCustomization();return;}
    if(!CanCustomize()) {LastAction=TEXT("C: adapt at the nest while stationary and out of combat. Wait for cooldowns.");return;}
    DraftBite=BiteChoice;DraftUtility=UtilityChoice;DraftTrait=TraitChoice;DraftSkin=SkinChoice;
    bCustomizationOpen=true;bSprint=false;GetCharacterMovement()->StopMovementImmediately();
    if(auto* PC=Cast<APlayerController>(GetController())) {
        bPreviousCursor=PC->bShowMouseCursor;PreviousView=PC->GetControlRotation();
        PC->bShowMouseCursor=true;PC->SetControlRotation(FRotator(-14,GetActorRotation().Yaw+145,0));
    }
    Arm->SocketOffset.Y=-230;
    LastAction=TEXT("Choose a loadout. Preview skins, then Apply & Save or Cancel.");
}
void AFenrunnerCharacter::PreviewSkin(int32 Index) {
    if(!bCustomizationOpen || Index<0 || Index>2) return;
    DraftSkin=Index;ApplySkinIndex(Index);
}
bool AFenrunnerCharacter::ApplyCustomization() {
    if(!bCustomizationOpen) return false;
    if(!SetLoadout(DraftBite,DraftUtility,DraftTrait,DraftSkin)) return false;
    CancelCustomization();return true;
}
void AFenrunnerCharacter::CancelCustomization() {
    if(!bCustomizationOpen) return;
    bCustomizationOpen=false;ApplySkin();Arm->SocketOffset.Y=0;
    if(auto* PC=Cast<APlayerController>(GetController())) {PC->bShowMouseCursor=bPreviousCursor;PC->SetControlRotation(PreviousView);}
}
