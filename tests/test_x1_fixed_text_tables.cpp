/* Synthetic tests for the player-facing strings in Episode I's CASINO.res. */
#include "x1_table_forms.h"
#include "engine/zgc_data_table.h"
#include "zohar/zfs.h"
#include "zohar/zmod.h"
#include "ztest.h"
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <map>
#include <string>
#include <vector>
namespace {
constexpr size_t kResourceSize=7488,kPrizeStart=0x8,kPrizeStride=0x7C,kPrizeCount=51;
constexpr size_t kOfferStart=0x18BC,kOfferStride=0x20,kOfferCount=4;
const char kResourcePath[]="data\\tanaka\\CASINO.res";
const char kPrizeTable[]="minigames/casino-prizes.csv";
const char kOfferTable[]="minigames/casino-offers.csv";
struct Table{std::vector<std::string>columns;std::vector<std::vector<std::string>>rows;};
using Tables=std::map<std::string,Table>;
struct Cell{std::string table,id,column,value;};
struct Imported{std::map<std::string,std::vector<uint8_t>>files;std::vector<std::string>problems;};
struct TextWrite{size_t offset,room;std::string value;};
void put32(std::vector<uint8_t>&d,size_t p,uint32_t v){for(int i=0;i<4;i++)d[p+size_t(i)]=uint8_t(v>>(i*8));}
void put_text(std::vector<uint8_t>&d,size_t p,size_t n,const std::string&s){
 std::fill(d.begin()+std::ptrdiff_t(p),d.begin()+std::ptrdiff_t(p+n),0x7E);
 std::copy(s.begin(),s.end(),d.begin()+std::ptrdiff_t(p));d[p+s.size()]=0;
}
std::vector<uint8_t>fixture(){
 std::vector<uint8_t>d(kResourceSize,0);put32(d,0,600);put32(d,4,32);
 for(size_t i=0;i<kPrizeCount;i++){size_t p=kPrizeStart+i*kPrizeStride;put32(d,p,uint32_t(100+i));
  put_text(d,p+4,40,i==0?"Prize one":"Prize "+std::to_string(i));
  put_text(d,p+44,80,i==0?"Prize description":"Description "+std::to_string(i));}
 for(size_t i=0;i<kOfferCount;i++){size_t p=kOfferStart+i*kOfferStride;put32(d,p,uint32_t(500+i));
  put_text(d,p+4,28,i==0?"Buy coins":"Offer "+std::to_string(i));}
 return d;
}
bool write_file(const std::string&p,const std::vector<uint8_t>&d){
 std::error_code e;std::filesystem::create_directories(std::filesystem::path(p).parent_path(),e);if(e)return false;
 FILE*f=std::fopen(p.c_str(),"wb");if(!f)return false;bool ok=std::fwrite(d.data(),1,d.size(),f)==d.size();std::fclose(f);return ok;
}
void mount(ZfsSystem*f,const std::vector<uint8_t>&d,const std::string&dir,int pri){
 std::string p=dir+"/casino.bin";ZTEST_CHECK(write_file(p,d));const char*keys[]={kResourcePath},*paths[]={p.c_str()};
 ZTEST_CHECK_EQ(zfs_mount_files(f,keys,paths,1,pri),Z_OK);
}
int export_tables(ZfsSystem*f,Tables&t,char*e,size_t n){
 return x1::table_export(f,[](void*u,const ZGameTable*g){Table&t=(*static_cast<Tables*>(u))[g->name];
  t.columns.assign(g->columns,g->columns+g->column_count);
  for(int r=0;r<g->row_count;r++)t.rows.emplace_back(g->cells+r*g->column_count,g->cells+(r+1)*g->column_count);},&t,e,n);
}
Tables export_all(ZfsSystem*f){Tables t;char e[512]="";ZTEST_CHECK_EQ(export_tables(f,t,e,sizeof(e)),2);return t;}
Imported import_cells(ZfsSystem*f,const std::vector<Cell>&cells){
 std::vector<ZGameTableCell>in;for(const Cell&c:cells)in.push_back({c.table.c_str(),c.id.c_str(),c.column.c_str(),c.value.c_str()});
 Imported o;char e[512]="";
 ZTEST_CHECK_EQ(x1::table_import(f,in.data(),int(in.size()),
  [](void*u,const char*k,const void*b,size_t n){auto*p=static_cast<const uint8_t*>(b);static_cast<Imported*>(u)->files[k].assign(p,p+n);},
  [](void*u,int,const char*m){static_cast<Imported*>(u)->problems.emplace_back(m);},&o,e,sizeof(e)),Z_OK);
 return o;
}
std::vector<Cell> all_cells(const Tables &tables) {
 std::vector<Cell> cells;
 for (const auto &entry : tables) {
  for (const auto &row : entry.second.rows) {
   for (size_t column = 1; column < row.size(); column++) {
    cells.push_back({entry.first, row[0], entry.second.columns[column], row[column]});
   }
  }
 }
 return cells;
}
const std::string*cell(const Tables&t,const char*name,const char*id,const char*column){
 auto i=t.find(name);if(i==t.end())return nullptr;size_t c=0;
 while(c<i->second.columns.size()&&i->second.columns[c]!=column)c++;
 if(c==i->second.columns.size())return nullptr;
 for(const auto&r:i->second.rows)if(r[0]==id&&c<r.size())return &r[c];return nullptr;
}
void expect_cell(const Tables&t,const char*name,const char*id,const char*column,const char*value){
 const std::string*v=cell(t,name,id,column);ZTEST_CHECK(v!=nullptr);if(v)ZTEST_CHECK_STR(v->c_str(),value);
}
void expect_only_text_writes(const std::vector<uint8_t>&a,const std::vector<uint8_t>&b,const std::vector<TextWrite>&writes){
 ZTEST_CHECK_EQ(a.size(),b.size());if(a.size()!=b.size())return;
 for(const auto&w:writes){ZTEST_CHECK(w.value.size()+1<=w.room);ZTEST_CHECK(w.offset+w.room<=b.size());if(w.offset+w.room>b.size())return;
  for(size_t i=0;i<w.value.size();i++)ZTEST_CHECK_EQ(b[w.offset+i],uint8_t(w.value[i]));
  ZTEST_CHECK_EQ(b[w.offset+w.value.size()],0);}
 for (size_t i = 0; i < a.size(); i++) {
  bool written = false;
  for (const auto &write : writes) {
   written = written || (i >= write.offset && i <= write.offset + write.value.size());
  }
  if (!written) {
   ZTEST_CHECK_EQ(a[i], b[i]);
  }
 }
}
void expect_bad_export(const std::vector<uint8_t>&data,const std::string&dir,const char*message){
 ZfsSystem*f=zfs_create(1);ZTEST_CHECK(f!=nullptr);if(!f)return;zfs_set_disc(f,ZFS_DISC_ALL);mount(f,data,dir,0);
 Tables t;char e[512]="";ZTEST_CHECK_EQ(export_tables(f,t,e,sizeof(e)),Z_ERROR_FORMAT);
 ZTEST_CHECK(std::strstr(e,message)!=nullptr);zfs_destroy(f);
}
}
int main(int argc,char**argv){
 const std::string out=argc>1?argv[1]:".";const auto original=fixture();
 ZfsSystem*f=zfs_create(1);ZTEST_CHECK(f!=nullptr);if(!f)return 1;zfs_set_disc(f,ZFS_DISC_ALL);mount(f,original,out+"/seed",0);
 const Tables t=export_all(f);ZTEST_CHECK_EQ(t.size(),2u);
 ZTEST_CHECK_EQ(t.at(kPrizeTable).columns.size(),3u);ZTEST_CHECK_EQ(t.at(kOfferTable).columns.size(),2u);
 ZTEST_CHECK_EQ(t.at(kPrizeTable).rows.size(),kPrizeCount);ZTEST_CHECK_EQ(t.at(kOfferTable).rows.size(),kOfferCount);
 expect_cell(t,kPrizeTable,"prize:0","name","Prize one");expect_cell(t,kPrizeTable,"prize:50","description","Description 50");
 expect_cell(t,kOfferTable,"offer:0","description","Buy coins");expect_cell(t,kOfferTable,"offer:3","description","Offer 3");
 auto same=import_cells(f,all_cells(t));ZTEST_CHECK(same.files.empty());ZTEST_CHECK(same.problems.empty());
 const std::vector<Cell>edits={
  {kPrizeTable,"prize:0","name","Prize update"},{kPrizeTable,"prize:0","description","Updated prize details"},
  {kPrizeTable,"prize:50","name","Final Prize"},{kPrizeTable,"prize:50","description","Final prize information"},
  {kOfferTable,"offer:0","description","Buy extra coins"},{kOfferTable,"offer:3","description","Purchase one thousand coins"}};
 auto changed=import_cells(f,edits);ZTEST_CHECK(changed.problems.empty());ZTEST_CHECK_EQ(changed.files.size(),1u);
 auto file=changed.files.find(kResourcePath);ZTEST_CHECK(file!=changed.files.end());
 if(file!=changed.files.end()){
  size_t p0=kPrizeStart,p50=kPrizeStart+50*kPrizeStride,o0=kOfferStart,o3=kOfferStart+3*kOfferStride;
  expect_only_text_writes(original,file->second,{{p0+4,40,"Prize update"},{p0+44,80,"Updated prize details"},
   {p50+4,40,"Final Prize"},{p50+44,80,"Final prize information"},
   {o0+4,28,"Buy extra coins"},{o3+4,28,"Purchase one thousand coins"}});
  mount(f,file->second,out+"/edited",10);auto back=export_all(f);
  expect_cell(back,kPrizeTable,"prize:0","name","Prize update");expect_cell(back,kPrizeTable,"prize:0","description","Updated prize details");
  expect_cell(back,kPrizeTable,"prize:50","name","Final Prize");expect_cell(back,kPrizeTable,"prize:50","description","Final prize information");
  expect_cell(back,kOfferTable,"offer:0","description","Buy extra coins");expect_cell(back,kOfferTable,"offer:3","description","Purchase one thousand coins");
  expect_cell(back,kPrizeTable,"prize:1","name","Prize 1");expect_cell(back,kOfferTable,"offer:1","description","Offer 1");}
 auto too_long=import_cells(f,{{kPrizeTable,"prize:0","name",std::string(40,'X')},
  {kOfferTable,"offer:0","description",std::string(28,'Y')}});
 ZTEST_CHECK(too_long.files.empty());ZTEST_CHECK_EQ(too_long.problems.size(),2u);
 auto invalid=import_cells(f,{{kPrizeTable,"prize:51","name","No prize"},{kPrizeTable,"prize:00","name","Noncanonical"},
  {kOfferTable,"offer:4","description","No offer"},{kOfferTable,"offer:0","name","No column"}});
 ZTEST_CHECK(invalid.files.empty());ZTEST_CHECK_EQ(invalid.problems.size(),4u);
 auto short_file=original;short_file.pop_back();expect_bad_export(short_file,out+"/short","7488");
 auto long_file=original;long_file.push_back(0);expect_bad_export(long_file,out+"/long","7488");
 auto unterminated=original;std::fill(unterminated.begin()+std::ptrdiff_t(kPrizeStart+4),
  unterminated.begin()+std::ptrdiff_t(kPrizeStart+44),'X');expect_bad_export(unterminated,out+"/unterminated","unterminated");
 ZfsSystem*sf=zfs_create(1);ZTEST_CHECK(sf!=nullptr);
 if(sf){zfs_set_disc(sf,ZFS_DISC_ALL);mount(sf,short_file,out+"/short-import",0);
  auto refused=import_cells(sf,{{kPrizeTable,"prize:0","name","Should be refused"}});
  ZTEST_CHECK(refused.files.empty());ZTEST_CHECK_EQ(refused.problems.size(),1u);zfs_destroy(sf);}
 zfs_destroy(f);std::puts("X1 Casino fixed text tables: OK");return 0;
}
