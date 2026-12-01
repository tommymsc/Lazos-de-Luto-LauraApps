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

# Attach after successful native saves on both Android 6-9 (legacy) and 10+.
# One existing successful-save confirmation occurs in each implementation.
import re
for method, next_method in [
 (" private void saveLegacy(", " private void save("),
 (" private void save(", " private void share("),
]:
 begin=s.index(method)
 end=s.index(next_method,begin+len(method))
 block=s[begin:end]
 success=r'Toast\.makeText\(this,"Imagen guardada[^"]*",Toast\.LENGTH_SHORT\)\.show\(\);'
 if not re.search(success,block):
  print("SAVE SUCCESS NOT FOUND",method,repr(block[-3400:]),flush=True)
  raise AssertionError("Cannot anchor a successful save in "+method)
 block,count=re.subn(success,lambda m:m.group(0)+"\n   maybeShowSaveInterstitial();",block)
 assert count==1,(method,count)
 s=s[:begin]+block+s[end:]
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
