#!/usr/bin/env python3
"""Ad lifecycle efficiency; applied after v2.3.14."""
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
  if(navigationActions>=1)loadAppOpen();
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
# App Open: every eligible cold start, including first installation after consent.
change('  auditAd("App Open request");','  final long requestedAt=android.os.SystemClock.elapsedRealtime();\n  auditAd("App Open request");')
change('    auditAd("App Open loaded");','    openingRetryAt=0L;\n    auditAd("App Open loaded latencyMs="+(android.os.SystemClock.elapsedRealtime()-requestedAt));')
change('  if(!consentFlowPending)loadAppOpen();','  if(!consentFlowPending && navigationActions>=1)loadAppOpen();')
change('auditAd("App Open show failed "+error.getCode());','auditAd("App Open show failed code="+error.getCode()+" domain="+error.getDomain());')
# Styled loading screen, bounded deadline; never wait indefinitely for fill.
change('  mainHandler.postDelayed(()->{if(!fullScreenActive)finishOpeningScreen();},12000L);',"""  android.widget.ProgressBar loading=new android.widget.ProgressBar(this);
  loading.setIndeterminate(true);
  loading.setIndeterminateTintList(android.content.res.ColorStateList.valueOf(0xff806b87));
  android.widget.LinearLayout.LayoutParams lp=new android.widget.LinearLayout.LayoutParams(
      (int)(44*getResources().getDisplayMetrics().density),
      (int)(44*getResources().getDisplayMetrics().density));
  lp.topMargin=(int)(20*getResources().getDisplayMetrics().density);
  root.addView(loading,lp);
  mainHandler.postDelayed(()->{if(!fullScreenActive)finishOpeningScreen();},12000L);""")
# Existing cache remains valid for an eligible future transition, never reused after show.
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 35")==1 and v.count("versionName '2.3.14'")==1
g.write_text(v.replace("versionCode 35","versionCode 36",1).replace("versionName '2.3.14'","versionName '2.3.15'",1),encoding="utf-8")
print("2.3.15 code36: engagement-based warmup, expiry eviction, lifecycle diagnostics")
