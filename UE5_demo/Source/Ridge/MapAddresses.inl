// Search and the default task / recent list share one set of hit rectangles.
Box(1310,28,512,56,Card);
Box(1310,82,512,2,AddressEdit?Cyan:Rule);
for(int Segment=0;Segment<16;++Segment)
{
    const V Arm(10,0),Pivot(1340,53);
    Line(Pivot+Arm.GetRotated(Segment*22.5),Pivot+Arm.GetRotated((Segment+1)*22.5),2,Ice);
}
Line({1347,60},{1356,69},2,Ice);
if(!AddressEdit)
    Text(Filter.IsEmpty()?TEXT("搜索地点或楼号"):Filter,1376,42,24,Filter.IsEmpty()?Grey:White,382);
if(!Filter.IsEmpty())
{
    Line({1786,48},{1802,64},2,Ice);Line({1802,48},{1786,64},2,Ice);
}
const bool HasRecent=Results.ContainsByPredicate([](const FMapRow& Row){return Row.Recent;});
const TCHAR* ListTitle=!Filter.IsEmpty()?TEXT("搜索结果"):!HasRecent?TEXT("任务地点"):
    Results[0].Recent?TEXT("最近地址"):TEXT("任务地点   /   最近地址");
Text(ListTitle,1310,118,27,White,358);
Text(TEXT("双击导航"),1785,122,21,Cyan,104);
Box(1310,166,580,1,Rule);
if(Results.IsEmpty())
{
    Text(Filter.IsEmpty()?TEXT("暂无任务地点"):TEXT("没有找到相关地点"),1350,325,26,Ice,475);
    Text(Filter.IsEmpty()?TEXT("搜索后双击地点，保存在最近地址"):TEXT("请输入地名或楼号"),1350,375,21,Grey,480);
}
for(int J=FirstAddress;J<FirstAddress+Lan::PageRows&&Results.IsValidIndex(J);++J)
{
    const auto& Row=Results[J];
    const int RowY=Lan::ListStart+(J-FirstAddress)*Lan::RowHeight;
    const bool Hot=Lan::In(Mouse,1310,RowY,580,Lan::RowHeight);
    const bool Active=Navigating&&(Row.Door?Row.Door==TargetDoor:Row.Contract==-1&&JobRoute==Generation);
    const Color Accent=Active?Gold:Row.Recent?Grey:Cyan;
    Box(1310,RowY,572,Lan::RowHeight-4,Hot||Cursor==J?High:Card);
    Box(1310,RowY,3,Lan::RowHeight-4,Accent);
    const FString Place=Row.Door?MarkerName(Row.Door):Row.Caption;
    Text(Place,1331,RowY+8,24,Active?Gold:White,529);
    FString DetailLine=Row.Door?Row.Caption:TEXT("任务目标");
    if(Row.Door>0)DetailLine+=FString::Printf(TEXT("    /    %04d"),Row.Door);
    if(Row.Caption.IsEmpty())DetailLine=Row.Door>0?FString::Printf(TEXT("%04d"),Row.Door):
        MapSites::Lookup(Row.Door)?TEXT("地点"):TEXT("撤离点");
    Text(DetailLine,1331,RowY+42,19,Accent,520);
}
if(Results.Num()>Lan::PageRows)
{
    const double Unit=double(Lan::PageRows*Lan::RowHeight)/Results.Num();
    Box(1887,Lan::ListStart,3,Lan::PageRows*Lan::RowHeight,Rule);
    Box(1887,Lan::ListStart+FirstAddress*Unit,3,Unit*Lan::PageRows,Cyan);
}
Button(1310,990,270,62,TEXT("定位到我"));
Button(1620,990,270,62,TEXT("取消导航"));
