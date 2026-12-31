// The HUD is drawn on a 1920 x 1080 canvas. Only the focused field needs
// Slate, so platform text services handle IME composition, paste and selection.
void FLanwan::BeginAddressEdit(ARidgePawn& P)
{
    auto* View=P.GetWorld()->GetGameViewport();
    if(!View||!FSlateApplication::IsInitialized()||AddressEdit)return;
    AddressViewport=View;
    AddressLayer=SNew(SScaleBox).Stretch(EStretch::ScaleToFit).Visibility(EVisibility::SelfHitTestInvisible)
    [
        SNew(SBox).WidthOverride(1920).HeightOverride(1080).Visibility(EVisibility::SelfHitTestInvisible)
        [
            SNew(SCanvas).Visibility(EVisibility::SelfHitTestInvisible)
            +SCanvas::Slot().Position(FVector2D(1376,45)).Size(FVector2D(380,38))
            [
                SAssignNew(AddressEdit,SEditableText)
                .Text(FText::FromString(Filter)).Font(FCoreStyle::GetDefaultFontStyle("Regular",17))
                .ColorAndOpacity(FLinearColor::White).SelectAllTextWhenFocused(true)
                .ClearKeyboardFocusOnCommit(true)
                .OnTextCommitted_Lambda([this](const FText&,ETextCommit::Type Reason)
                {if(Reason==ETextCommit::OnEnter)CommitSearch=true;})
            ]
        ]
    ];
    View->AddViewportWidgetContent(AddressLayer.ToSharedRef(),50);
    FSlateApplication::Get().SetKeyboardFocus(AddressEdit,EFocusCause::Mouse);
}
void FLanwan::EndAddressEdit()
{
    if(AddressLayer&&AddressViewport.IsValid())AddressViewport->RemoveViewportWidgetContent(AddressLayer.ToSharedRef());
    AddressEdit.Reset();AddressLayer.Reset();AddressViewport.Reset();
    CommitSearch=false;
}

namespace MapLookup
{
    static FString Fold(FString Value)
    {
        Value.ToLowerInline();
        for(TCHAR& Letter:Value)
            if(Letter>=TEXT('０')&&Letter<=TEXT('９'))Letter=TCHAR(TEXT('0')+(Letter-TEXT('０')));
        Value.ReplaceInline(TEXT("　"),TEXT(" "));
        Value.ReplaceInline(TEXT("楼号"),TEXT(" "));
        Value.ReplaceInline(TEXT("#"),TEXT(" "));
        Value.ReplaceInline(TEXT("号楼"),TEXT("号"));
        return Value.TrimStartAndEnd();
    }
    static int Score(const TArray<FString>& Words,const FString& Name,int Number)
    {
        const FString Label=Fold(Name).Replace(TEXT(" "),TEXT(""));
        const FString Digits=FString::FromInt(Number);
        int Rank=0;
        for(const FString& Word:Words)
        {
            if(Word==Label){Rank+=100;continue;}
            if(Word.IsNumeric()&&Word.Len()<=8&&!Word.Contains(TEXT("."))&&FChar::IsDigit(Word[0]))
            {
                const FString Code=FString::FromInt(FCString::Atoi(*Word));
                if(Number>0&&Digits==Code){Rank+=100;continue;}
                if(Number>0&&Digits.StartsWith(Code)){Rank+=45;continue;}
            }
            if(Label.Contains(Word)){Rank+=Label.EndsWith(Word)?70:55;continue;}
            // Permit omitted district/road suffixes, but never fuzzy-match a number.
            if(Word.Len()<2)return -1;
            int Matched=0;
            for(TCHAR Ch:Label)if(Ch==Word[Matched]&&++Matched==Word.Len())break;
            if(Matched!=Word.Len())return -1;
            for(TCHAR Ch:Word)if(FChar::IsDigit(Ch))return -1;
            Rank+=10;
        }
        return Rank;
    }
}

#include "RewardSearch.inl"

void FLanwan::ReadAddresses()
{
    RecentDoors.Reset();
    FString Saved;
    GConfig->GetString(TEXT("Lanwan.Map"),*Id,Saved,GGameUserSettingsIni);
    TArray<FString> Values;
    Saved.ParseIntoArray(Values,TEXT(","));
    for(const FString& Value:Values)
    {
        const int Code=FCString::Atoi(*Value);
        if((Code>0&&Doors.IsValidIndex(Code)&&VisibleDoor(Code))||World.Exits.Contains(Code)||MapSites::Lookup(Code))
            RecentDoors.AddUnique(Code);
    }
}
void FLanwan::Search()
{
    ItemSearch=false;RewardPins.Reset();
    Cursor=FirstAddress=0;LastAddressClick=-1;
    Results.Reset();
    if(Filter.IsEmpty())
    {
        TArray<int> Jobs;
        for(const auto& Pair:World.Contracts)if(Pair.Key<0)Jobs.Add(Pair.Key);
        Jobs.Sort([](int First,int Second){return First>Second;});
        for(int Index:Jobs)
        {
            const auto& Entry=World.Contracts.FindChecked(Index);
            const int Stop=Entry.Stage==1?Entry.Last:Entry.First;
            if(Entry.Fight)Results.Add(FMapRow{0,Index,Instruction(Entry),false});
            else if(Stop>0&&Doors.IsValidIndex(Stop))
                Results.Add(FMapRow{Stop,Index,Title121(Entry.Source,Entry.Story),false});
        }
        if(World.Tracking>=0&&World.Tracking<10)
        {
            const auto& Lesson=Lessons121::Cards[World.Tracking];
            Results.Add(FMapRow{Lesson.Door,0,Lesson.Name,false});
        }
        if(const auto* Account=World.People.Find(Id);Account&&Account->Due&&Doors.IsValidIndex(Account->Destination))
            Results.Add(FMapRow{Account->Destination,0,TEXT("配送订单"),false});
        for(int Code:RecentDoors)
            if((Code<=0||(Doors.IsValidIndex(Code)&&VisibleDoor(Code)))&&
               !Results.ContainsByPredicate([&](const FMapRow& Row){return Row.Door==Code;}))
                Results.Add(FMapRow{Code,0,TEXT("最近地址"),true});
        return;
    }
    TArray<FString> Words;
    FString Query=MapLookup::Fold(Filter);
    if(Query.StartsWith(TEXT("lw"))&&Query.Mid(2).IsNumeric())Query.RightChopInline(2);
    Query.ParseIntoArrayWS(Words);
    if(Words.IsEmpty())return;
    struct FHit {int Code,Rank;};
    TArray<FHit> Matches;
    auto Match=[&](int Code)
    {
        FString Candidate=MarkerName(Code);
        if(const auto* WordsAtSite=SiteKeywords.Find(Code))Candidate+=TEXT(" ")+*WordsAtSite;
        const int Rank=MapLookup::Score(Words,Candidate,Code);
        if(Rank>=0)Matches.Add(FHit{Code,Rank});
    };
    for(int J=1;J<Doors.Num();++J)if(VisibleDoor(J))Match(J);
    for(int Code:World.Exits)Match(Code);
    for(int J=0;J<MapSites::Count;++J)Match(MapSites::BaseKey-J);
    Matches.StableSort([](const FHit& First,const FHit& Second){return First.Rank>Second.Rank;});
    for(const auto& Hit:Matches)Results.Add(FMapRow{Hit.Code,0,FString(),false});
}

void FLanwan::SelectAddress(ARidgePawn& P,int RowIndex)
{
    if(!Results.IsValidIndex(RowIndex))return;
    const FMapRow Row=Results[RowIndex];
    LastAddressClick=-1;
    EndAddressEdit();
    if(ItemSearch){FollowReward(RowIndex);return;}
    if(Row.Contract<0)
    {
        if(!World.Contracts.Contains(Row.Contract)){Search();return;}
        TrackPersonal(Row.Contract);
        Store(P);
        if(Navigating){Center=Goal;MapRadius=11000.;}
        return;
    }
    Center=FVector2D(Marker(Row.Door));MapRadius=11000.;
    Navigate(Center,Row.Door);
    if(!Filter.IsEmpty()||Row.Recent)
    {
        RecentDoors.Remove(Row.Door);RecentDoors.Insert(Row.Door,0);
        const FString Saved=FString::JoinBy(RecentDoors,TEXT(","),[](int Code){return FString::FromInt(Code);});
        GConfig->SetString(TEXT("Lanwan.Map"),*Id,*Saved,GGameUserSettingsIni);
        GConfig->Flush(false,GGameUserSettingsIni);
        Filter.Reset();Search();
        const int SelectedRow=Results.IndexOfByPredicate([&](const FMapRow& Item){return Item.Door==Row.Door;});
        Cursor=FMath::Max(0,SelectedRow);
        FirstAddress=FMath::Max(0,Cursor-Lan::PageRows+1);
    }
}
void FLanwan::ClickAddress(ARidgePawn& P,int RowIndex,double Seconds)
{
    if(!Results.IsValidIndex(RowIndex)){LastAddressClick=-1;return;}
    if(ItemSearch){SelectAddress(P,RowIndex);return;}
    Cursor=RowIndex;
    if(LastAddressClick==RowIndex&&Seconds-AddressClickTime<=.42)
    {
        SelectAddress(P,RowIndex);
        return;
    }
    LastAddressClick=RowIndex;AddressClickTime=Seconds;
}
