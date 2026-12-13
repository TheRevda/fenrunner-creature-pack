Player->Scent(); Check(Player->Stamina==92 && Player->ScentRemaining==8,TEXT("scent spends resource and reveals caches"));
Player->Scent(); Check(Player->Stamina==92,TEXT("scent cooldown rejects repeats"));
Player->ResetShowcase(); Player->Dodge();
Check(Player->Stamina==78 && Player->DodgeRemaining>0,TEXT("evade spends stamina and opens protection window"));
Player->ReceiveThreat(28); Check(Player->Health==100,TEXT("evade protects against strike"));
Player->Dodge(); Check(Player->Stamina==78,TEXT("evade cooldown rejects repeats"));
Player->Tick(.5f); Player->ReceiveThreat(28); Check(Player->Health==72,TEXT("strike damages after protection expires"));
Player->ResetShowcase(); Player->SetSprinting(true); Player->GetCharacterMovement()->Velocity=FVector(250,0,0);
Player->Tick(6); Check(Player->Stamina==0 && Player->bExhausted,TEXT("moving sprint drains stamina to exhaustion"));
Player->SetSprinting(false); Player->GetCharacterMovement()->StopMovementImmediately(); Player->Tick(3);
Check(Player->Stamina>25 && !Player->bExhausted,TEXT("rest recovers stamina and clears exhaustion"));
Player->ResetShowcase(); Player->SetActorLocation(FVector(-900,-900,88)); Interact(Player);
Check(Samples==0,TEXT("distant interaction cannot harvest"));
Player->SetActorLocation(Nest+FVector(0,0,88)); Interact(Player); Check(!bComplete,TEXT("empty expedition cannot complete"));
for(int I=0;I<Food.Num();++I) {
    Player->SetActorLocation(Food[I]->GetActorLocation()+FVector(0,0,88)); Interact(Player); Interact(Player);
    Check(Samples==I+1,TEXT("each cache can be harvested once"));
}
Check(Samples==3 && !bComplete,TEXT("food must be delivered to complete"));
Player->SetActorLocation(Nest+FVector(0,0,88)); Interact(Player);
Check(bComplete && Player->Health==100,TEXT("nest delivery completes expedition"));
Player->ResetShowcase(); Check(Samples==0 && !bComplete && !Food[0]->IsHidden(),TEXT("reset restores caches and objective"));
Player->ReceiveThreat(1000); Player->Scent(); Player->Interact();
Check(Player->Health==0 && Player->Stamina==100 && Samples==0,TEXT("defeated creature cannot scent or gather"));
Player->ResetShowcase();
