from pathlib import Path
import shutil
root=Path('app/src/main')
src=root/'java/gratis/lazosdeluto'
main=src/'MainActivity.java'
s=main.read_text()
def cut(start,end,new=''):
    global s
    i=s.index(start)
    s=s[:i]+new+s[s.index(end,i):]
def rep(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
cut(' private String esquelasText',' private void openEsquelas')
cut('  root.addView(label(localText("50 diseños','  TextView language=', '''  TextView latest=tile(Anniversaries.tr(this,"Novedades","Latest designs","Novidades")+"  ·  "+(available()-50)+"  ›",16,0xff60466e,0xffefe6ee);
  root.addView(latest,new LinearLayout.LayoutParams(-1,dp(50)));
  latest.setOnClickListener(v->navigateWithAd(()->{style=-1;onlyFav=false;onlyPremium=false;page=0;showGallery();}));
''')
rep('  TextView privacy=label', '''  TextView reminders=tile(Anniversaries.title(this)+"  ›",15,0xff60466e,0xffefe6ee);
  root.addView(reminders,new LinearLayout.LayoutParams(-1,dp(54)));
  reminders.setOnClickListener(v->Anniversaries.manage(this));
  TextView promo=label(Anniversaries.tr(this,"Anuncio · Esquelas en Google Play ↗","Ad · Esquelas on Google Play ↗","Anúncio · Esquelas no Google Play ↗"),12);
  promo.setTextColor(0xff69566d);promo.setGravity(Gravity.CENTER);promo.setMinHeight(dp(48));
  promo.setOnClickListener(v->openEsquelas());
  root.addView(promo,new LinearLayout.LayoutParams(-2,-2){{gravity=Gravity.CENTER_HORIZONTAL;}});
  TextView privacy=label'''.replace('root.addView(promo,new LinearLayout.LayoutParams(-2,-2){{gravity=Gravity.CENTER_HORIZONTAL;}});','LinearLayout.LayoutParams link=new LinearLayout.LayoutParams(-2,-2);link.gravity=Gravity.CENTER_HORIZONTAL;root.addView(promo,link);'))
rep('super.onRequestPermissionsResult(requestCode,permissions,results);','''super.onRequestPermissionsResult(requestCode,permissions,results);
  if(requestCode==Anniversaries.REQUEST){Anniversaries.permission(this,results.length>0 && results[0]==0);return;}''')
rep('ver 50 diseños','ver diseños')
rep('String title=onlyFav?', 'String title=style<0?Anniversaries.tr(this,"Novedades","Latest designs","Novidades"):onlyFav?')
rep('for(int id=1;id<=50;id++){','''int count=available();
  for(int pos=0;pos<count;pos++){
   int id=pos<count-50?count-pos:pos-(count-50)+1;
   if(style<0 && id<=50 || style>0 && id>50)continue;''')
rep('op.inSampleSize=3','op.inSampleSize=id>50?1:3')
rep('names[id-1]','designName(id)')
rep(' private void render(){',''' private int available(){
  long now=System.currentTimeMillis();
  long start=prefs.getLong("collection38",now);
  int weeks=(int)Math.min(6L,Math.max(0L,now-start)/604800000L);
  int count=Math.max(53+weeks,prefs.getInt("available38",0));
  if(!prefs.contains("collection38") || count!=prefs.getInt("available38",0))
   prefs.edit().putLong("collection38",start).putInt("available38",count).apply();
  return count;
 }
 private String designName(int id){
  if(id<=50)return names[id-1];
  String[] es={"Lirios de marfil","Vuelo de paz","Luz en la noche","Lavanda serena","Orquídeas blancas","Mar en calma","Peonías de amor","Ramas de olivo","Nuevo amanecer"};
  String[] en={"Ivory lilies","Flight of peace","Candlelight","Lavender","White orchids","Calm sea","Pink peonies","Olive branches","New dawn"};
  String[] pt={"Lírios de marfim","Voo de paz","Luz da vela","Lavanda","Orquídeas brancas","Mar calmo","Peônias","Ramos de oliveira","Novo amanhecer"};
  return Anniversaries.tr(this,es[id-51],en[id-51],pt[id-51]);
 }
 private void render(){''')
cut(' private void maybeShowSaveInterstitial',' private boolean showEligibleInterstitial')
cut(' private void finishSaveInterstitial',' private void finishNavigationAd')
rep('maybeShowSaveInterstitial();','')
rep('Save interstitial impression','Section interstitial impression')
rep('CATEGORY_AD_COOLDOWN_MS=45000L','CATEGORY_AD_COOLDOWN_MS=90000L')
rep('INTERSTITIAL_EXPIRY_MS=3600000L','INTERSTITIAL_EXPIRY_MS=3300000L')
rep('sessionInterstitials<4','sessionInterstitials<3')
rep('sessionInterstitials>=4','sessionInterstitials>=3')
rep('now-adsSessionStartedAt<30000L','now-adsSessionStartedAt<45000L')
rep('if(!adsUsable() || !interstitialOpportunity()','if(navigationActions<1 || !adsUsable() || !interstitialOpportunity()')
rep('private void finishNavigationAd(Runnable navigate){','''private void finishNavigationAd(Runnable navigate){
  if(!fullScreenActive)return;
  lastFullscreenAt=android.os.SystemClock.elapsedRealtime();''')
rep('private void completeAppOpen(){','''private void completeAppOpen(){
  lastFullscreenAt=android.os.SystemClock.elapsedRealtime();''')
for action in ['showDesign(id)','{page++;render();}','{page--;render();}','showHome()']:
    rep('navigateWithAd(()->'+action+')',action)
rep('back.setOnClickListener(v->navigateWithAd(()->showMessages()))','back.setOnClickListener(v->showMessages())')
i=s.index(' private void showGallery()')
j=s.index('  grid=new LinearLayout',i)
s=s[:i]+s[i:j].replace('v->navigateWithAd(()->{','v->{').replace('showGallery();}));','showGallery();});')+s[j:]
assert 'esquelasCard' not in s and 'maybeShowSaveInterstitial' not in s
main.write_text(s)
shutil.copy('updates/Anniversaries.java',src)
for i in range(9):
    shutil.copy(f'updates/{i}.jpg',root/f'assets/lazos/lazo_{51+i}.jpg')
manifest=root/'AndroidManifest.xml'
m=manifest.read_text().replace('<application ','''<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
 <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>
 <application ''').replace('</application>','''<receiver android:name="gratis.lazosdeluto.Anniversaries" android:exported="false">
  <intent-filter>
   <action android:name="android.intent.action.BOOT_COMPLETED"/>
   <action android:name="android.intent.action.TIME_SET"/>
   <action android:name="android.intent.action.TIMEZONE_CHANGED"/>
   <action android:name="android.intent.action.MY_PACKAGE_REPLACED"/>
  </intent-filter>
 </receiver></application>''')
manifest.write_text(m)
gradle=Path('app/build.gradle')
gradle.write_text(gradle.read_text().replace('versionCode 37','versionCode 38').replace("versionName '2.3.16'","versionName '2.3.17'"))
