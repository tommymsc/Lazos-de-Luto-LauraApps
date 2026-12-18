"""Extend the installed collection without changing weekly eligibility or old IDs."""
from pathlib import Path
from shutil import copyfile
root=Path('app/src/main')
main=root/'java/gratis/lazosdeluto/MainActivity.java'
s=main.read_text()
def replace(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
s=s[:s.index('  TextView reminders=tile')]+s[s.index('  TextView promo=label'):]
heading='  root.addView(label(localText("Elige una categoría"),20));'
replace(heading,heading+'''
  LinearLayout.LayoutParams memorial=new LinearLayout.LayoutParams(-1,-2);
  memorial.setMargins(0,dp(6),0,dp(10));
  root.addView(Anniversaries.card(this),memorial);''')
replace('INTERSTITIAL_ACTIONS=3','INTERSTITIAL_ACTIONS=2')
replace('CATEGORY_AD_COOLDOWN_MS=90000L','CATEGORY_AD_COOLDOWN_MS=75000L')
replace('available()-50','available()-50+SIMPLE_COUNT')
replace(' private int available(){',''' private static final int SIMPLE_COUNT=10;
 private int available(){''')
replace('  if(id<=50)return names[id-1];','''  if(id<=50)return names[id-1];
  if(id>=60){
   int index=(id-60)/2;
   String[] es={"Clásico","Corazón","Fino","Corte en V","Ondulado"};
   String[] en={"Classic","Heart","Slim","V-cut","Flowing"};
   String[] pt={"Clássico","Coração","Fino","Corte em V","Ondulado"};
   String tone=id%2==0?Anniversaries.tr(this,"negro","black","preto"):Anniversaries.tr(this,"blanco","white","branco");
   return Anniversaries.tr(this,es[index],en[index],pt[index])+" · "+tone;
  }''')
replace('''  for(int pos=0;pos<count;pos++){
   int id=pos<count-50?count-pos:pos-(count-50)+1;''','''  ArrayList<Integer> order=new ArrayList<>();
  for(int weekly=count;weekly>=54;weekly--)order.add(weekly);
  for(int simple=60;simple<60+SIMPLE_COUNT;simple++)order.add(simple);
  for(int first=53;first>=51;first--)order.add(first);
  for(int original=1;original<=50;original++)order.add(original);
  for(int id:order){''')
replace('img.setScaleType(ImageView.ScaleType.CENTER_CROP);','''img.setScaleType(id>=60?ImageView.ScaleType.FIT_CENTER:ImageView.ScaleType.CENTER_CROP);
    if(id>=60)img.setBackgroundColor(id%2==0?Color.WHITE:Color.BLACK);''')
main.write_text(s)
for i in range(60,70):
    copyfile(f'updates/simple/{i}.jpg',root/f'assets/lazos/lazo_{i}.jpg')
gradle=Path('app/build.gradle')
gradle.write_text(gradle.read_text().replace('versionCode 38','versionCode 39').replace("versionName '2.3.17'","versionName '2.3.18'"))

# Install this test build alongside production, including its file provider.
gradle.write_text(gradle.read_text().replace("debug { buildConfigField", "debug { applicationIdSuffix '.prueba39'; buildConfigField"))
manifest=root/'AndroidManifest.xml'
manifest.write_text(manifest.read_text().replace('lazosdeluto.gratis.fileprovider','${applicationId}.fileprovider'))
main.write_text(main.read_text().replace('"lazosdeluto.gratis.fileprovider"','getPackageName()+".fileprovider"'))
debug=Path('app/src/debug')
debug.mkdir(exist_ok=True)
(debug/'AndroidManifest.xml').write_text('''<manifest xmlns:android="http://schemas.android.com/apk/res/android" xmlns:tools="http://schemas.android.com/tools">
  <application android:label="Lazos Prueba" tools:replace="android:label"/>
</manifest>''')
