/* Synthetic tests for Casino prize and coin offer strings. */
#include "x1_table_forms.h"
#include "engine/zgc_data_table.h"
#include "zohar/zmod.h"
#include "zohar/zfs.h"
#include "ztest.h"
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <map>
#include <string>
#include <utility>
#include <vector>
namespace {
struct T { std::vector<std::string> columns; std::vector<std::vector<std::string>> rows; };
using Tables = std::map<std::string,T>;
struct C { std::string table,id,column,value; };
struct Out { std::map<std::string,std::vector<uint8_t>> files; std::vector<std::string> problems; };
void put32(std::vector<uint8_t>&d,size_t p,uint32_t v){for(int i=0;i<4;i++)d[p+size_t(i)]=uint8_t(v>>(i*8));}
std::vector<uint8_t> fixture(){
 std::vector<uint8_t>d(7488,0);
 for(size_t i=0;i<51;i++){size_t p=8+i*0x7c;put32(d,p,uint32_t(100+i));std::string n=i?"Prize "+std::to_string(i):"Prize one",s=i?"Description "+std::to_string(i):"Prize description";memcpy(d.data()+p+4,n.data(),n.size());memcpy(d.data()+p+44,s.data(),s.size());}
 for(size_t i=0;i<4;i++){size_t p=0x18bc+i*0x20;put32(d,p,uint32_t(500+i));std::string s=i?"Offer "+std::to_string(i):"Buy coins";memcpy(d.data()+p+4,s.data(),s.size());}
 return d;
}
bool write_file(const std::string&p,const std::vector<uint8_t>&d){std::error_code e;std::filesystem::create_directories(std::filesystem::path(p).parent_path(),e);FILE*f=fopen(p.c_str(),"wb");if(!f)return false;bool ok=fwrite(d.data(),1,d.size(),f)==d.size();fclose(f);return ok;}
void mount(ZfsSystem*f,const std::vector<uint8_t>&d,const std::string&dir,int pri){const std::string k="data\\tanaka\\CASINO.res",p=dir+"/casino.bin";ZTEST_CHECK(write_file(p,d));const char*keys[]={k.c_str()},*paths[]={p.c_str()};ZTEST_CHECK_EQ(zfs_mount_files(f,keys,paths,1,pri),Z_OK);}
Tables export_all(ZfsSystem*f){Tables t;char e[512]="";int n=x1::table_export(f,[](void*u,const ZGameTable*g){T&t=(*static_cast<Tables*>(u))[g->name];t.columns.assign(g->columns,g->columns+g->column_count);for(int i=0;i<g->row_count;i++)t.rows.emplace_back(g->cells+i*g->column_count,g->cells+(i+1)*g->column_count);},&t,e,sizeof(e));ZTEST_CHECK_EQ(n,2);return t;}
Out import_all(ZfsSystem*f,const std::vector<C>&cells){std::vector<ZGameTableCell>v;for(auto&c:cells)v.push_back({c.table.c_str(),c.id.c_str(),c.column.c_str(),c.value.c_str()});Out o;char e[512]="";ZTEST_CHECK_EQ(x1::table_import(f,v.data(),int(v.size()),[](void*u,const char*k,const void*d,size_t n){auto*b=static_cast<const uint8_t*>(d);static_cast<Out*>(u)->files[k].assign(b,b+n);},[](void*u,int,const char*w){static_cast<Out*>(u)->problems.emplace_back(w);},&o,e,sizeof(e)),Z_OK);return o;}
std::vector<C> cells(const Tables&t){std::vector<C>v;for(auto&a:t)for(auto&r:a.second.rows)for(size_t c=1;c<r.size();c++)v.push_back({a.first,r[0],a.second.columns[c],r[c]});return v;}
const std::string*cell(const Tables&t,const char*table,const char*id,const char*col){auto a=t.find(table);if(a==t.end())return nullptr;size_t c=0;while(c<a->second.columns.size()&&a->second.columns[c]!=col)c++;if(c==a->second.columns.size())return nullptr;for(auto&r:a->second.rows)if(r[0]==id)return &r[c];return nullptr;}
void preserved(const std::vector<uint8_t>&a,const std::vector<uint8_t>&b,const std::vector<std::pair<size_t,size_t>>&ranges){for(size_t i=0;i<std::min(a.size(),b.size());i++){bool allowed=false;for(auto r:ranges)allowed|=i>=r.first&&i<r.second;if(!allowed)ZTEST_CHECK_EQ(a[i],b[i]);}}
}
int main(int argc,char**argv){
 std::string out=argc>1?argv[1]:".";auto data=fixture();ZfsSystem*f=zfs_create(1);ZTEST_CHECK(f!=nullptr);zfs_set_disc(f,ZFS_DISC_ALL);mount(f,data,out+"/seed",0);
 auto t=export_all(f);ZTEST_CHECK_EQ(t.size(),2u);ZTEST_CHECK_EQ(t.at("minigames/casino-prizes.csv").rows.size(),51u);ZTEST_CHECK_EQ(t.at("minigames/casino-offers.csv").rows.size(),4u);
 ZTEST_CHECK_STR(cell(t,"minigames/casino-prizes.csv","prize:0","name")->c_str(),"Prize one");ZTEST_CHECK_STR(cell(t,"minigames/casino-offers.csv","offer:0","description")->c_str(),"Buy coins");
 auto same=import_all(f,cells(t));ZTEST_CHECK(same.files.empty());ZTEST_CHECK(same.problems.empty());
 auto changed=import_all(f,{{"minigames/casino-prizes.csv","prize:0","name","Prize update"},{"minigames/casino-prizes.csv","prize:0","description","New prize description"},{"minigames/casino-offers.csv","offer:0","description","Buy more coins"}});
 ZTEST_CHECK(changed.problems.empty());ZTEST_CHECK_EQ(changed.files.size(),1u);
 preserved(data,changed.files.at("data\\tanaka\\CASINO.res"),{{12,52},{52,132},{0x18c0,0x18dc}});
 mount(f,changed.files.at("data\\tanaka\\CASINO.res"),out+"/edited",10);
 auto round=export_all(f);ZTEST_CHECK_STR(cell(round,"minigames/casino-prizes.csv","prize:0","name")->c_str(),"Prize update");ZTEST_CHECK_STR(cell(round,"minigames/casino-prizes.csv","prize:0","description")->c_str(),"New prize description");ZTEST_CHECK_STR(cell(round,"minigames/casino-offers.csv","offer:0","description")->c_str(),"Buy more coins");
 auto bad=import_all(f,{{"minigames/casino-prizes.csv","prize:0","name",std::string(40,'X')},{"minigames/casino-offers.csv","offer:0","description",std::string(28,'Y')}});
 ZTEST_CHECK(bad.files.empty());ZTEST_CHECK_EQ(bad.problems.size(),2u);zfs_destroy(f);std::puts("X1 casino fixed text: OK");return 0;
}
