#!/usr/bin/env python3
"""Lazos 2.3.10 / code 31: interstitial on eligible successful image save.
Applied after release_v239_interstitial.py, preserving existing content and SDK.
"""
from pathlib import Path
p=Path("app/src/main/java/gratis/lazosdeluto/MainActivity.java")
s=p.read_text(encoding="utf-8")

def replace_once(old,new):
 global s
 count=s.count(old)
 assert count==1,(old,count)
 s=s.replace(old,new,1)

# Keep existing preload/retry but decouple from navigation counts. Interstitial
# must never interrupt image saving or trigger on failed save.
replace_once("return !openingScreen && !consentFlowPending && navigationActions>=1;",
             "return !openingScreen && !consentFlowPending;")
start=s.index(" private void navigateWithAd(Runnable navigate){")
end=s.index(" private void finishNavigationAd(",start)
s=s[:start]+""" private void navigateWithAd(Runnable navigate){
  if(fullScreenActive)return;
  navigate.run();
  scheduleInterstitial();
 }
 private void maybeShowSaveInterstitial(){
  if(fullScreenActive || openingScreen || consentFlowPending || !adsUsable())return;
  long now=android.os.SystemClock.elapsedRealtime();
  if(interstitial!=null && now-interstitialLoadedAt>=INTERSTITIAL_EXPIRY_MS){
   interstitial=null;interstitialLoadedAt=0L;
  }
  if(interstitial==null){scheduleInterstitial();return;}
  // Keep a shared full-screen gap with the App Open format.
  if(lastFullscreenAt!=0L && now-lastFullscreenAt<CATEGORY_AD_COOLDOWN_MS)return;
  InterstitialAd ready=interstitial;
  interstitial=null;interstitialLoadedAt=0L;fullScreenActive=true;
  ready.setFullScreenContentCallback(new FullScreenContentCallback(){
   @Override public void onAdShowedFullScreenContent(){
    lastFullscreenAt=android.os.SystemClock.elapsedRealtime();
    auditAd("Save interstitial shown");
   }
   @Override public void onAdImpression(){auditAd("Save interstitial impression");}
   @Override public void onAdDismissedFullScreenContent(){finishSaveInterstitial();}
   @Override public void onAdFailedToShowFullScreenContent(com.google.android.gms.ads.AdError err){
    auditAd("Save interstitial failed "+err.getCode());finishSaveInterstitial();
   }
  });
  try{ready.show(this);}catch(RuntimeException err){finishSaveInterstitial();}
 }
 private void finishSaveInterstitial(){
  fullScreenActive=false;
  userLeaving=false;externalLaunch=false;backgroundAt=0L;
  if(!isFinishing() && !isDestroyed())scheduleInterstitial();
 }
""" + s[end:]

# Original native MediaStore save method has a unique successful-save counter.
# The counter is the only code path where saving has completed successfully.
# No ad is displayed before successful write or after an exception.
# The existing preview dialog is not reopened or modified.
needle="Toast.makeText(this,\"Imagen guardada\",Toast.LENGTH_SHORT).show();"
if s.count(needle)!=1:
 print("DIAGNOSTIC SAVE CODE BEGIN",flush=True)
 for key in [" private void save(", " void save(", "successfulSaves", "MediaStore.Images.Media"]:
  pos=s.find(key)
  if pos>=0: print("MATCH",key,repr(s[max(0,pos-150):pos+2400]),flush=True)
 print("DIAGNOSTIC SAVE CODE END",flush=True)
assert s.count(needle)==1,("save success toast",s.count(needle))
s=s.replace(needle,needle+"\n   maybeShowSaveInterstitial();",1)
# Ensure old navigation-triggered interstitial logic has been removed.
assert "ready.show(this)" in s
assert "navigationActions>=INTERSTITIAL_ACTIONS" not in s
p.write_text(s,encoding="utf-8")

g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 30")==1 and v.count("versionName '2.3.9'")==1
v=v.replace("versionCode 30","versionCode 31",1).replace("versionName '2.3.9'","versionName '2.3.10'",1)
assert "minSdk 23" in v and "targetSdk 36" in v
assert "ca-app-pub-2506564165861733/6482514721" in v
assert "ca-app-pub-2506564165861733/9553696934" in v
g.write_text(v,encoding="utf-8")
print("2.3.10 code31: save-completion interstitial only, no navigation ads")
