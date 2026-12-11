#!/usr/bin/env python3
"""2.3.16: restore 2.3.14 interstitial eligibility, preserve 2.3.15 App Open."""
from pathlib import Path
p=Path("app/src/main/java/gratis/lazosdeluto/MainActivity.java")
s=p.read_text(encoding="utf-8")
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
# Preserve App Open warmup condition independently of interstitial eligibility.
change("  return !openingScreen && !consentFlowPending && sessionInterstitials<4\n      && navigationActions>=1;", "  return !openingScreen && !consentFlowPending && sessionInterstitials<4;")
change("  wait=Math.max(wait,15000L-(now-adsSessionStartedAt));\n  if(lastFullscreenAt!=0L)wait=Math.max(wait,CATEGORY_AD_COOLDOWN_MS-15000L-(now-lastFullscreenAt));","  // Restore 2.3.14 preload timing; display eligibility is unchanged.")
# Retain the 2.3.15 App Open warmup call, including its original engagement condition.
# Keep retry deadlines and cached ad expiry; never show a late load.
# The 2.3.14 banner was adaptive but its GONE dock could have zero measured width.
# Use parent width if dock is hidden, and wait for an actual layout if not yet measured.
change("   if(pixels<=0)return;","""   if(pixels<=0){
    dock.addOnLayoutChangeListener(new android.view.View.OnLayoutChangeListener(){
     @Override public void onLayoutChange(android.view.View v,int l,int t,int r,int b,int ol,int ot,int orr,int ob){
      v.removeOnLayoutChangeListener(this);
      if(dock==bannerDock && r>l)requestVisibleBanner();
     }
    });
    return;
   }""")
# Keep the failed initial banner attached only once it loads; preserve SDK refresh ownership.
# Log actual failure reason for inventory vs network vs configuration diagnosis.
change('auditAd("Banner load failed "+error.getCode());','auditAd("Banner load failed code="+error.getCode()+" domain="+error.getDomain()+" message="+error.getMessage());')
# Do not hide the next request opportunity merely because the previous dock was hidden.
# Retry using the current screen and its measured parent, not the old dock.
change("if(!bannerLoaded)mainHandler.postDelayed(()->requestVisibleBanner(),60000L);","if(!bannerLoaded)mainHandler.postDelayed(()->{if(adsUsable()&&!openingScreen)requestVisibleBanner();},60000L);")
assert "INTERSTITIAL_ACTIONS=3" in s and "CATEGORY_AD_COOLDOWN_MS=45000L" in s
assert "if(!consentFlowPending && navigationActions>=1)loadAppOpen();" in s
assert "openingRetryAt=0L;" in s
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 36")==1 and v.count("versionName '2.3.15'")==1
g.write_text(v.replace("versionCode 36","versionCode 37",1).replace("versionName '2.3.15'","versionName '2.3.16'",1),encoding="utf-8")
print("2.3.16 code37: restored early interstitial preload, banner layout recovery; App Open unchanged")
