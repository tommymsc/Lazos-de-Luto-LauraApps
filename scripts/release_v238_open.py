#!/usr/bin/env python3
"""2.3.8: bounded first-launch App Open, cached foreground returns, R8 candidate."""
from pathlib import Path
p=Path("app/src/main/java/gratis/lazosdeluto/MainActivity.java")
s=p.read_text(encoding="utf-8")
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
change(" private boolean bannerLoading=false;", """ private boolean bannerLoading=false;
 private boolean consentFlowPending=true, userLeaving=false, externalLaunch=false;
 private long backgroundAt=0L;
 private static final long OPEN_RETURN_MIN_MS=30000L;
 private static final long OPEN_FULLSCREEN_GAP_MS=120000L;
 @Override protected void onUserLeaveHint(){
  super.onUserLeaveHint();
  userLeaving=true;
 }
 @Override public void startActivity(android.content.Intent intent, android.os.Bundle options){
  externalLaunch=true;
  try{super.startActivity(intent,options);}
  catch(RuntimeException error){externalLaunch=false;throw error;}
 }
 @Override protected void onStop(){
  super.onStop();
  backgroundAt=android.os.SystemClock.elapsedRealtime();
 }
""")
change("  adsForeground=true;\n  if(ad!=null)ad.resume();\n  if(adsInitialized)loadAdFormats();", """  adsForeground=true;
  long now=android.os.SystemClock.elapsedRealtime();
  boolean returnEligible=userLeaving && !externalLaunch && backgroundAt!=0L
      && now-backgroundAt>=OPEN_RETURN_MIN_MS;
  userLeaving=false;externalLaunch=false;backgroundAt=0L;
  if(ad!=null)ad.resume();
  if(adsInitialized){
   if(returnEligible && !openingScreen)maybeShowAppOpen(true);
   loadAdFormats();
  }""")
start=s.index(" private void loadAppOpen(){")
end=s.index(" private void initAds(){",start)
s=s[:start]+""" private void loadAppOpen(){
  if(!adsUsable() || BuildConfig.APP_OPEN_ID.isEmpty() || openingLoading || fullScreenActive)return;
  long now=android.os.SystemClock.elapsedRealtime();
  if(openingAd!=null && now-openingLoadedAt>=OPEN_EXPIRY_MS){openingAd=null;openingLoadedAt=0L;}
  if(openingAd!=null || now<openingRetryAt)return;
  openingLoading=true;
  auditAd("App Open request");
  AppOpenAd.load(this,BuildConfig.APP_OPEN_ID,new AdRequest.Builder().build(),new AppOpenAdLoadCallback(){
   @Override public void onAdLoaded(AppOpenAd loaded){
    openingLoading=false;
    if(!adsAllowed())return;
    openingAd=loaded;openingLoadedAt=android.os.SystemClock.elapsedRealtime();
    auditAd("App Open loaded");
    if(openingScreen)maybeShowAppOpen(false);
    else auditAd("App Open cached for eligible return");
   }
   @Override public void onAdFailedToLoad(LoadAdError error){
    openingLoading=false;openingRetryAt=android.os.SystemClock.elapsedRealtime()+60000L;
    auditAd("App Open load failed code="+error.getCode()+" domain="+error.getDomain());
    if(openingScreen)finishOpeningScreen();
   }
  });
 }
 private void maybeShowAppOpen(boolean foregroundReturn){
  if(!adsUsable() || consentFlowPending || fullScreenActive || openingAd==null)return;
  if(!openingScreen && !foregroundReturn)return;
  long now=android.os.SystemClock.elapsedRealtime();
  if(now-openingLoadedAt>=OPEN_EXPIRY_MS){openingAd=null;openingLoadedAt=0L;loadAppOpen();return;}
  if(lastFullscreenAt!=0L && now-lastFullscreenAt<OPEN_FULLSCREEN_GAP_MS)return;
  AppOpenAd loaded=openingAd;
  openingAd=null;openingLoadedAt=0L;fullScreenActive=true;
  loaded.setFullScreenContentCallback(new FullScreenContentCallback(){
   @Override public void onAdShowedFullScreenContent(){lastFullscreenAt=android.os.SystemClock.elapsedRealtime();auditAd("App Open shown");}
   @Override public void onAdImpression(){auditAd("App Open impression");}
   @Override public void onAdDismissedFullScreenContent(){completeAppOpen();}
   @Override public void onAdFailedToShowFullScreenContent(com.google.android.gms.ads.AdError error){auditAd("App Open show failed "+error.getCode());completeAppOpen();}
  });
  try{loaded.show(MainActivity.this);}catch(RuntimeException error){auditAd("App Open show exception");completeAppOpen();}
 }
 private void completeAppOpen(){
  fullScreenActive=false;
  userLeaving=false;externalLaunch=false;backgroundAt=0L;
  finishOpeningScreen();
  if(adsUsable())loadAdFormats();
 }
"""+s[end:]
start=s.index(" private void initAds(){")
end=s.index(" private void loadAdFormats(){",start)
s=s[:start]+""" private void initAds(){
  ConsentRequestParameters params=new ConsentRequestParameters.Builder().build();
  ConsentInformation info=UserMessagingPlatform.getConsentInformation(this);
  info.requestConsentInfoUpdate(this,params,()->{
   if(isFinishing() || isDestroyed())return;
   UserMessagingPlatform.loadAndShowConsentFormIfRequired(this,err->{
    consentFlowPending=false;
    if(info.canRequestAds()){loadAdFormats();if(openingScreen)maybeShowAppOpen(false);}
    else finishOpeningScreen();
   });
  },err->{
   consentFlowPending=false;
   auditAd("Consent update failed "+err.getErrorCode());
   if(info.canRequestAds()){loadAdFormats();if(openingScreen)maybeShowAppOpen(false);}
   else finishOpeningScreen();
  });
  // Previous consent may authorize early SDK initialization, not a premature display.
  if(info.canRequestAds())loadAdFormats();
 }
"""+s[end:]
change("   MobileAds.initialize(this,status->runOnUiThread(()->{\n    adsInitializing=false;adsInitialized=true;\n    if(adsUsable())loadAdFormats();\n   }));", """   new Thread(()->{
    try{
     MobileAds.initialize(getApplicationContext(),status->runOnUiThread(()->{
      adsInitializing=false;
      if(isFinishing() || isDestroyed())return;
      adsInitialized=true;
      if(adsUsable())loadAdFormats();
     }));
    }catch(RuntimeException error){runOnUiThread(()->{adsInitializing=false;auditAd("SDK initialization failed");finishOpeningScreen();});}
   },"lazos-ads-init").start();""")
change("  if(openingScreen){loadAppOpen();return;}", """  if(openingScreen){loadAppOpen();maybeShowAppOpen(false);return;}
  if(!consentFlowPending)loadAppOpen();""")
# Avoid requesting another format over a pending UMP form; keep banner scheduling intact.
change("  if(bannerDock!=null && !BuildConfig.BANNER_ID.isEmpty())requestVisibleBanner();","  if(consentFlowPending)return;\n  if(bannerDock!=null && !BuildConfig.BANNER_ID.isEmpty())requestVisibleBanner();")
# Use fully qualified name to avoid depending on wildcard imports in the archive.
s=s.replace("  ConsentInformation info=", "  com.google.android.ump.ConsentInformation info=",1)
assert "6500L" in s and "OPEN_EXPIRY_MS=14400000L" in s
assert "if(!openingScreen && !foregroundReturn)return;" in s
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 28")==1 and v.count("versionName '2.3.7'")==1
v=v.replace("versionCode 28","versionCode 29",1).replace("versionName '2.3.7'","versionName '2.3.8'",1)
assert "minSdk 23" in v and "targetSdk 36" in v
g.write_text(v,encoding="utf-8")
rules=Path("app/proguard-rules.pro")
q=rules.read_text(encoding="utf-8")
assert "-dontoptimize" in q and "WorkDatabase_Impl" in q
# Restore optimizer, preserve reflection targets. Release smoke test remains mandatory.
q="\n".join(line for line in q.splitlines() if line.strip()!="-dontoptimize")+"\n"
rules.write_text(q,encoding="utf-8")
print("2.3.8 code29: App Open first session, eligible cached returns, R8 optimization candidate")
