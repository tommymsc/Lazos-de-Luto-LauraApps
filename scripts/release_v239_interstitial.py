#!/usr/bin/env python3
"""2.3.9: preload interstitials and count six meaningful navigation actions."""
from pathlib import Path
p=Path("app/src/main/java/gratis/lazosdeluto/MainActivity.java")
s=p.read_text(encoding="utf-8")
def change(a,b,n=1):
 global s
 assert s.count(a)==n,(a,s.count(a),n)
 s=s.replace(a,b)
start=s.index(" private boolean interstitialOpportunity(){")
end=s.index(" @Override protected void onResume()",start)
# Preserve any declarations between scheduling method and onResume.
stop=s.index("\n }",s.index(" private void scheduleInterstitial(){",start))+len("\n }")
s=s[:start]+""" private int navigationActions=0;
 private static final int INTERSTITIAL_ACTIONS=6;
 private boolean interstitialOpportunity(){
  return !openingScreen && !consentFlowPending && navigationActions>=1;
 }
 private void scheduleInterstitial(){
  mainHandler.removeCallbacks(interstitialWarmup);
  if(!adsUsable() || !interstitialOpportunity() || interstitial!=null || interstitialLoading || fullScreenActive)return;
  long wait=Math.max(0L,nextInterstitialRetryAt-android.os.SystemClock.elapsedRealtime());
  mainHandler.postDelayed(interstitialWarmup,wait);
 }
 private void navigateWithAd(Runnable navigate){
  if(fullScreenActive)return;
  navigationActions=Math.min(INTERSTITIAL_ACTIONS,navigationActions+1);
  long now=android.os.SystemClock.elapsedRealtime();
  auditAd("Interstitial navigation "+navigationActions+"/"+INTERSTITIAL_ACTIONS);
  if(interstitial!=null && now-interstitialLoadedAt>=INTERSTITIAL_EXPIRY_MS){
   interstitial=null;interstitialLoadedAt=0L;
  }
  if(navigationActions>=INTERSTITIAL_ACTIONS && adsUsable() && !consentFlowPending
      && !openingScreen && interstitial!=null
      && (lastFullscreenAt==0L || now-lastFullscreenAt>=CATEGORY_AD_COOLDOWN_MS)){
   InterstitialAd ready=interstitial;interstitial=null;fullScreenActive=true;
   ready.setFullScreenContentCallback(new FullScreenContentCallback(){
    @Override public void onAdShowedFullScreenContent(){
     lastFullscreenAt=android.os.SystemClock.elapsedRealtime();navigationActions=0;
     auditAd("Interstitial shown");
    }
    @Override public void onAdImpression(){auditAd("Interstitial impression");}
    @Override public void onAdDismissedFullScreenContent(){finishNavigationAd(navigate);}
    @Override public void onAdFailedToShowFullScreenContent(com.google.android.gms.ads.AdError error){
     auditAd("Interstitial show failed "+error.getCode());finishNavigationAd(navigate);
    }
   });
   try{ready.show(this);}catch(RuntimeException error){finishNavigationAd(navigate);}
  }else{navigate.run();scheduleInterstitial();}
 }
 private void finishNavigationAd(Runnable navigate){
  fullScreenActive=false;
  userLeaving=false;externalLaunch=false;backgroundAt=0L;
  if(!isFinishing() && !isDestroyed()){navigate.run();scheduleInterstitial();}
 }
"""+s[stop:]
# Replace previous category-only display logic.
start=s.index(" private void enterCategory(int category){")
end=s.index(" private void showOpeningScreen(){",start)
s=s[:start]+""" private void enterCategory(int category){
  previousCategory=category;
  navigateWithAd(()->{style=category;onlyFav=false;onlyPremium=false;page=0;showGallery();});
 }
"""+s[end:]
change("CATEGORY_AD_COOLDOWN_MS=180000L","CATEGORY_AD_COOLDOWN_MS=60000L")
# Count actual screen navigation, not arbitrary touches, sharing, saving or privacy.
for a,b in [
("v->showMessages()","v->navigateWithAd(()->showMessages())"),
("v->showHome()","v->navigateWithAd(()->showHome())"),
("v->showMessageCategory(cats[idx])","v->navigateWithAd(()->showMessageCategory(cats[idx]))"),
("v->showDesign(id)","v->navigateWithAd(()->showDesign(id))"),
("v->{page--;render();}","v->navigateWithAd(()->{page--;render();})"),
("v->{page++;render();}","v->navigateWithAd(()->{page++;render();})"),
("v->{style=0;onlyFav=false;onlyPremium=true;page=0;showGallery();}","v->navigateWithAd(()->{style=0;onlyFav=false;onlyPremium=true;page=0;showGallery();})"),
]:
 n=s.count(a)
 assert n>=1,(a,n)
 s=s.replace(a,b)
for a in ["v->{style=0;onlyFav=false;onlyPremium=false;page=0;showGallery();}","v->{style=0;onlyFav=true;onlyPremium=false;page=0;showGallery();}"]:
 assert s.count(a)>=1,a
 s=s.replace(a,"v->navigateWithAd(()->"+a[3:]+")")
# Rewarm after a successful impression on next navigation; no delayed display.
assert "INTERSTITIAL_ACTIONS=6" in s and "CATEGORY_AD_COOLDOWN_MS=60000L" in s
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 29")==1 and v.count("versionName '2.3.8'")==1
g.write_text(v.replace("versionCode 29","versionCode 30",1).replace("versionName '2.3.8'","versionName '2.3.9'",1),encoding="utf-8")
print("2.3.9 code30: six navigation actions; preload after first navigation; 60s fullscreen spacing")
