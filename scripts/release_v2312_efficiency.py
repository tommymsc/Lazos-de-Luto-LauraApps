#!/usr/bin/env python3
"""Ad lifecycle efficiency; applied after v2.3.11."""
from pathlib import Path
p=Path("app/src/main/java/gratis/lazosdeluto/MainActivity.java")
s=p.read_text(encoding="utf-8")
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
# Keep one cached interstitial, but load closer to a realistic opportunity.
change("  return !openingScreen && !consentFlowPending && sessionInterstitials<4;", """  return !openingScreen && !consentFlowPending && sessionInterstitials<4
      && navigationActions>=1;""")
change("  if(!adsUsable() || !interstitialOpportunity() || interstitial!=null || interstitialLoading || fullScreenActive)return;", """  if(!adsUsable() || !interstitialOpportunity() || interstitialLoading || fullScreenActive)return;
  long now=android.os.SystemClock.elapsedRealtime();
  if(interstitial!=null && now-interstitialLoadedAt>=INTERSTITIAL_EXPIRY_MS){
   interstitial=null;interstitialLoadedAt=0L;auditAd("Interstitial cache expired");
  }
  if(interstitial!=null)return;""")
change("  long wait=Math.max(0L,nextInterstitialRetryAt-android.os.SystemClock.elapsedRealtime());", """  long wait=Math.max(0L,nextInterstitialRetryAt-now);
  wait=Math.max(wait,15000L-(now-adsSessionStartedAt));
  if(lastFullscreenAt!=0L)wait=Math.max(wait,CATEGORY_AD_COOLDOWN_MS-15000L-(now-lastFullscreenAt));""")
# A completed save is a genuine opportunity, including for users who never navigate.
change("private void maybeShowSaveInterstitial(){showEligibleInterstitial(()->{});}", """private void maybeShowSaveInterstitial(){
  navigationActions=Math.max(1,navigationActions);
  if(!showEligibleInterstitial(()->{}))scheduleInterstitial();
 }""")
# Consume once, do not show a late load. Log lifecycle/latency for diagnostics.
change('  auditAd("Interstitial request");','  final long requestedAt=android.os.SystemClock.elapsedRealtime();\n  auditAd("Interstitial request");')
change('android.util.Log.d("LazosAds","Interstitial cached for a future category transition");','auditAd("Interstitial loaded latencyMs="+(android.os.SystemClock.elapsedRealtime()-requestedAt));')
change('android.util.Log.w("LazosAds","Interstitial load failed, code="+error.getCode()+", retry in ms="+delayMs);','auditAd("Interstitial load failed code="+error.getCode()+" domain="+error.getDomain()+" retryMs="+delayMs);')
change('auditAd("Interstitial failed "+err.getCode());','auditAd("Interstitial show failed code="+err.getCode()+" domain="+err.getDomain());')
change('try{ready.show(this);}catch(RuntimeException err){finishNavigationAd(navigate);}','try{ready.show(this);}catch(RuntimeException err){auditAd("Interstitial show exception "+err.getClass().getSimpleName());finishNavigationAd(navigate);}')
# App Open: skip first launch per Google guidance, allow later genuine starts.
change(' private void loadAppOpen(){',''' private boolean firstAdSession;
 private void loadAppOpen(){''')
change('  if(!adsUsable() || consentFlowPending || fullScreenActive || openingAd==null)return;', '  if(firstAdSession || !adsUsable() || consentFlowPending || fullScreenActive || openingAd==null)return;')
change('  auditAd("App Open request");','  final long requestedAt=android.os.SystemClock.elapsedRealtime();\n  auditAd("App Open request");')
change('    auditAd("App Open loaded");','    openingRetryAt=0L;\n    auditAd("App Open loaded latencyMs="+(android.os.SystemClock.elapsedRealtime()-requestedAt));')
change('    auditAd("App Open load failed code="+error.getCode()+" domain="+error.getDomain());','    auditAd("App Open load failed code="+error.getCode()+" domain="+error.getDomain());')
change('  ConsentRequestParameters params=new ConsentRequestParameters.Builder().build();','''  android.content.SharedPreferences launchPrefs=getSharedPreferences("ads_lifecycle",MODE_PRIVATE);
  firstAdSession=!launchPrefs.getBoolean("seen_launch",false);
  launchPrefs.edit().putBoolean("seen_launch",true).apply();
  if(firstAdSession)finishOpeningScreen();
  ConsentRequestParameters params=new ConsentRequestParameters.Builder().build();''')
# Do not initiate speculative warm App Open requests before any engagement.
change('  if(!consentFlowPending)loadAppOpen();','  if(!consentFlowPending && !firstAdSession && navigationActions>=1)loadAppOpen();')
change('auditAd("App Open show failed "+error.getCode());','auditAd("App Open show failed code="+error.getCode()+" domain="+error.getDomain());')
# Existing cache remains valid for an eligible future transition, never reused after show.
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 32")==1 and v.count("versionName '2.3.11'")==1
g.write_text(v.replace("versionCode 32","versionCode 33",1).replace("versionName '2.3.11'","versionName '2.3.12'",1),encoding="utf-8")
print("2.3.12 code33: engagement-based warmup, expiry eviction, lifecycle diagnostics")
