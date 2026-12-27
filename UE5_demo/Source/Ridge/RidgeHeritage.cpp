#include "RidgeHeritage.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

const TArray<FRidgeHeritage>& FRidgeHeritage::All()
{
    // Archived sets are kept on disk but not registered for gameplay.
    static const TArray<FRidgeHeritage> Catalog=[](){
        TArray<FRidgeHeritage> Items;
#include "Catalog.inl"
        Items.Add({{TEXT("type38"),3,0,5,1.28f,{19,15.4,-12},TEXT("TYPE 38")},
            TEXT("awp"),{88,15.4,-7.25},-4.87f,93,false,TEXT("W_type38"),
            {{7,TEXT("W_nagant_boltup")},{13,TEXT("W_nagant_boltback")},{31,TEXT("W_nagant_insert")},
             {53,TEXT("W_nagant_boltforward")},{58,TEXT("W_nagant_boltdown")}},
            {{9,TEXT("W_nagant_boltup")},{15,TEXT("W_nagant_boltback")},{23,TEXT("W_nagant_boltforward")},{28,TEXT("W_nagant_boltdown")}},false,{}});
        Items.Add({{TEXT("zb26"),5,0,20,.103f,{17,14.3,-15},TEXT("ZB-26")},
            TEXT("mp5navy"),{78,14.2,-8},-4.32f,112,true,TEXT("W_galil_1"),
            {{23,TEXT("W_galil_clipout")},{85,TEXT("W_galil_clipin")},{96,TEXT("W_galil_boltpull")}}, {},false,{}});
        if(FParse::Param(FCommandLine::Get(),TEXT("PreviewFrontier")))
        {
#include "Frontier.inl"
        }
        return Items;
    }();
    return Catalog;
}

