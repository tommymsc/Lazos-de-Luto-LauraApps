#!/usr/bin/env python3
"""Increase eligible ad opportunities without blocking content or stacking ads."""
from pathlib import Path
p=Path("app/src/main/java/gratis/lazosdeluto/MainActivity.java")
s=p.read_text(encoding="utf-8")
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
change("INTERSTITIAL_ACTIONS=6","INTERSTITIAL_ACTIONS=3")
change("CATEGORY_AD_COOLDOWN_MS=60000L","CATEGORY_AD_COOLDOWN_MS=45000L")
change(" private void navigateWithAd(Runnable navigate){\n  if(fullScreenActive)return;\n  navigate.run();\n  scheduleInterstitial();\n }", """ private int sessionInterstitials=0;
 private void navigateWithAd(Runnable navigate){
  if(fullScreenActive)return;
  navigationActions=Math.min(INTERSTITIAL_ACTIONS,navigationActions+1);
  navigate.run();
  if(navigationActions>=INTERSTITIAL_ACTIONS)maybeShowSaveInterstitial();
  scheduleInterstitial();
 }""")
change("if(fullScreenActive || openingScreen || consentFlowPending || !adsUsable())return;",
       "if(fullScreenActive || openingScreen || consentFlowPending || !adsUsable() || sessionInterstitials>=4)return;")
change("  long now=android.os.SystemClock.elapsedRealtime();\n  if(interstitial!=null && now-interstitialLoadedAt>=INTERSTITIAL_EXPIRY_MS)",
       "  long now=android.os.SystemClock.elapsedRealtime();\n  if(now-adsSessionStartedAt<30000L)return;\n  if(interstitial!=null && now-interstitialLoadedAt>=INTERSTITIAL_EXPIRY_MS)")
change('    auditAd("Save interstitial shown");','    sessionInterstitials++;navigationActions=0;\n    auditAd("Eligible interstitial shown");')
change("return !openingScreen && !consentFlowPending;","return !openingScreen && !consentFlowPending && sessionInterstitials<4;")
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 31")==1 and v.count("versionName '2.3.10'")==1
assert "play-services-ads:25.4.0" in v and "minSdk 23" in v
g.write_text(v.replace("versionCode 31","versionCode 32",1).replace("versionName '2.3.10'","versionName '2.3.11'",1),encoding="utf-8")
print("2.3.11 code32: three navigation actions or successful save, 45s spacing, max four per activity")
