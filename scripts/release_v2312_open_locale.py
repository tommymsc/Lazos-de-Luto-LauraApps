#!/usr/bin/env python3
"""Apply only after release_v2311_ads.py; preserve existing banner/interstitial code."""
from pathlib import Path
import re, json
p=Path("app/src/main/java/gratis/lazosdeluto/MainActivity.java")
s=p.read_text(encoding="utf-8")
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
# Extend bounded startup window; no late overlay of interactive content.
change("},6500L);","},12000L);")
change("OPEN_RETURN_MIN_MS=30000L","OPEN_RETURN_MIN_MS=5000L")
# Use cached ad immediately on a genuine return, never on return from external sharing.
# Retry missed requests at the next foreground opportunity, with existing retry guard.
change("if(returnEligible && !openingScreen)maybeShowAppOpen(true);",
       "if(returnEligible && !openingScreen && !fullScreenActive)maybeShowAppOpen(true);")
# A consent dialog may pause the activity; on resume recheck the startup gate.
change("if(adsInitialized){\n   if(returnEligible",
       "if(adsInitialized){\n   if(openingScreen)maybeShowAppOpen(false);\n   if(returnEligible")
# Promotion in home only, outside navigationWithAd; do not count as interstitial action.
anchor='  TextView privacy=label("Privacidad y preferencias de anuncios",13);'
change(anchor,'''  TextView promo=tile(localText("Crea una esquela personalizada  ›"),16,0xff60466e,0xffefe6ee);
  root.addView(promo,new LinearLayout.LayoutParams(-1,-2));
  promo.setOnClickListener(v->openEsquelas());
'''+anchor)
change(" private void showHome(){",''' private void openEsquelas(){
  final String pkg="com.lauraapps.esquelas";
  externalLaunch=true;
  try{
   Intent market=new Intent(Intent.ACTION_VIEW,Uri.parse("market://details?id="+pkg));
   startActivity(market);
  }catch(android.content.ActivityNotFoundException e){
   try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse("https://play.google.com/store/apps/details?id="+pkg)));}
   catch(android.content.ActivityNotFoundException ignored){externalLaunch=false;}
  }
 }
 private String localText(String value){
  String lang=getResources().getConfiguration().getLocales().get(0).getLanguage();
  int id=getResources().getIdentifier("ui_"+Integer.toHexString(value.hashCode()),"string",getPackageName());
  return id==0?value:getString(id);
 }
 private void showHome(){''')
# Localize only explicit UI literals, never ad logic or identifiers.
rows=[
["Lazos de Luto","Black Ribbon","Laços de Luto","Rubans de deuil","Fiocchi di lutto","Trauerschleifen","Pita Duka","Mga Laso ng Pagluluksa","Yas Kurdelesi"],
["50 diseños para honrar y recordar","50 designs to honor and remember","50 desenhos para homenagear e recordar","50 modèles pour honorer et se souvenir","50 immagini per onorare e ricordare","50 Motive zum Gedenken","50 desain untuk mengenang","50 disenyo para sa paggunita","Anmak için 50 tasarım"],
["Elige una categoría","Choose a category","Escolha uma categoria","Choisissez une catégorie","Scegli una categoria","Kategorie wählen","Pilih kategori","Pumili ng kategorya","Kategori seçin"],
["✦ Elegantes","✦ Elegant","✦ Elegantes","✦ Élégants","✦ Eleganti","✦ Elegant","✦ Elegan","✦ Elegante","✦ Zarif"],
["◈ Sobrios","◈ Simple","◈ Sóbrios","◈ Sobres","◈ Sobri","◈ Schlicht","◈ Sederhana","◈ Payak","◈ Sade"],
["✿ Florales","✿ Floral","✿ Florais","✿ Floraux","✿ Floreali","✿ Blumen","✿ Bunga","✿ Bulaklak","✿ Çiçekli"],
["✝ Religiosos","✝ Religious","✝ Religiosos","✝ Religieux","✝ Religiosi","✝ Religiös","✝ Religius","✝ Relihiyoso","✝ Dini"],
["♡ Modernos","♡ Modern","♡ Modernos","♡ Modernes","♡ Moderni","♡ Modern","♡ Modern","♡ Makabago","♡ Modern"],
["Ver todos los lazos  ›","View all ribbons  ›","Ver todos os laços  ›","Voir tous les rubans  ›","Tutti i fiocchi  ›","Alle Schleifen  ›","Lihat semua pita  ›","Lahat ng laso  ›","Tüm kurdeleler  ›"],
["♥  Mis favoritos  ›","♥  My favorites  ›","♥  Meus favoritos  ›","♥  Mes favoris  ›","♥  I miei preferiti  ›","♥  Meine Favoriten  ›","♥  Favorit saya  ›","♥  Mga paborito  ›","♥  Favorilerim  ›"],
["Mis favoritos","My favorites","Meus favoritos","Mes favoris","I miei preferiti","Meine Favoriten","Favorit saya","Mga paborito","Favorilerim"],
["Todos los lazos","All ribbons","Todos os laços","Tous les rubans","Tutti i fiocchi","Alle Schleifen","Semua pita","Lahat ng laso","Tüm kurdeleler"],
["Privacidad y preferencias de anuncios","Privacy and ad preferences","Privacidade e preferências de anúncios","Confidentialité et préférences publicitaires","Privacy e preferenze annunci","Datenschutz und Werbeoptionen","Privasi dan preferensi iklan","Privacy at mga kagustuhan sa ad","Gizlilik ve reklam tercihleri"],
["Crea una esquela personalizada  ›","Create a memorial notice  ›","Crie um aviso de falecimento  ›","Créer un avis de décès  ›","Crea un annuncio funebre  ›","Traueranzeige erstellen  ›","Buat pengumuman duka  ›","Gumawa ng anunsyo ng pagpanaw  ›","Vefat ilanı oluştur  ›"],
["‹  Volver a las categorías","‹  Back to categories","‹  Voltar às categorias","‹  Retour aux catégories","‹  Torna alle categorie","‹  Zurück zu Kategorien","‹  Kembali ke kategori","‹  Bumalik sa mga kategorya","‹  Kategorilere dön"],
["Toca un diseño para guardarlo o compartirlo","Tap a design to save or share","Toque num desenho para salvar ou compartilhar","Touchez un modèle pour l’enregistrer ou le partager","Tocca un modello per salvarlo o condividerlo","Motiv antippen zum Speichern oder Teilen","Ketuk desain untuk menyimpan atau berbagi","Pindutin para i-save o ibahagi","Kaydetmek veya paylaşmak için dokunun"],
["Todos","All","Todos","Tous","Tutti","Alle","Semua","Lahat","Tümü"],
["♥ Favoritos","♥ Favorites","♥ Favoritos","♥ Favoris","♥ Preferiti","♥ Favoriten","♥ Favorit","♥ Paborito","♥ Favoriler"],
["Cerrar","Close","Fechar","Fermer","Chiudi","Schließen","Tutup","Isara","Kapat"],
["↓ Guardar imagen","↓ Save image","↓ Salvar imagem","↓ Enregistrer l’image","↓ Salva immagine","↓ Bild speichern","↓ Simpan gambar","↓ I-save ang larawan","↓ Görseli kaydet"],
["Compartir por WhatsApp","Share via WhatsApp","Compartilhar no WhatsApp","Partager sur WhatsApp","Condividi su WhatsApp","Über WhatsApp teilen","Bagikan via WhatsApp","Ibahagi sa WhatsApp","WhatsApp ile paylaş"],
["Compartir en otra aplicación","Share in another app","Compartilhar em outro app","Partager dans une autre application","Condividi in un’altra app","In anderer App teilen","Bagikan di aplikasi lain","Ibahagi sa ibang app","Başka uygulamada paylaş"],
["Copiar","Copy","Copiar","Copier","Copia","Kopieren","Salin","Kopyahin","Kopyala"],
["Compartir","Share","Compartilhar","Partager","Condividi","Teilen","Bagikan","Ibahagi","Paylaş"],
["‹  Inicio","‹  Home","‹  Início","‹  Accueil","‹  Home","‹  Start","‹  Beranda","‹  Home","‹  Ana sayfa"],
["Condolencias","Condolences","Condolências","Condoléances","Condoglianze","Beileid","Belasungkawa","Pakikiramay","Başsağlığı"],
["Recuerdos","Memories","Memórias","Souvenirs","Ricordi","Erinnerungen","Kenangan","Mga alaala","Anılar"],
["Fortaleza","Strength","Força","Courage","Forza","Kraft","Kekuatan","Lakas","Güç"],
["Despedidas","Farewells","Despedidas","Adieux","Addii","Abschied","Perpisahan","Paalam","Vedalar"],
["Lazos de Luto\nPreparando tus recuerdos…","Black Ribbon\nPreparing your memories…","Laços de Luto\nPreparando suas memórias…","Rubans de deuil\nPréparation de vos souvenirs…","Fiocchi di lutto\nPreparazione dei ricordi…","Trauerschleifen\nErinnerungen werden vorbereitet…","Pita Duka\nMenyiapkan kenangan…","Mga Laso ng Pagluluksa\nInihahanda ang mga alaala…","Yas Kurdelesi\nAnılar hazırlanıyor…"]
]
# Android API 23 compatibility: use deprecated locale field only below API 24.
s=s.replace("String lang=getResources().getConfiguration().getLocales().get(0).getLanguage();","")
# Use generated resources; Android selects locale automatically.
def key(v):
 h=0
 for ch in v.encode("utf-16-be"):
  pass
 for i in range(0,len(v.encode("utf-16-be")),2):
  h=(31*h+int.from_bytes(v.encode("utf-16-be")[i:i+2],"big"))&0xffffffff
 return "ui_"+format(h,"x")
import xml.etree.ElementTree as ET
langs=["","en","pt","fr","it","de","in","tl","tr"]
for col,lang in enumerate(langs):
 res=ET.Element("resources")
 for row in rows:
  el=ET.SubElement(res,"string",{"name":key(row[0])})
  el.text='"'+row[col].replace("\\","\\\\").replace('"','\\"').replace("'","\\'").replace("\n","\\n")+'"'
 dest=Path("app/src/main/res/values"+("-"+lang if lang else ""))/ "lazos_localized.xml"
 dest.parent.mkdir(parents=True,exist_ok=True)
 ET.ElementTree(res).write(dest,encoding="utf-8",xml_declaration=True)
# Static R.string references ensure release resource shrinking preserves translations.
lookup=" private String localText(String value){"
start=s.index(lookup)
end=s.index("\n }",start)+3
s=s[:start]+''' private String localText(String value){
  switch(value){
'''+''.join("   case "+json.dumps(row[0],ensure_ascii=False)+": return getString(R.string."+key(row[0])+");\n" for row in rows)+'''   default:return value;
  }
 }'''+s[end:]
# Replace literals in the actual UI only; avoid modifying the generated switch or ad methods.
start=s.index(" private void showHome(){")
end=s.index(" private void enterCategory(int category){")
ui=s[start:end]
for row in rows:
 literal=json.dumps(row[0],ensure_ascii=False)
 ui=ui.replace(literal,"localText("+literal+")")
s=s[:start]+ui+s[end:]
s=s.replace('localText(localText("Crea una esquela personalizada  ›"))','localText("Crea una esquela personalizada  ›")')
s=s.replace('label("Lazos de Luto\\nPreparando tus recuerdos…",22)','label(localText("Lazos de Luto\\nPreparando tus recuerdos…"),22)')
assert "INTERSTITIAL_ACTIONS=3" in s and "CATEGORY_AD_COOLDOWN_MS=45000L" in s
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 32")==1 and v.count("versionName '2.3.11'")==1
g.write_text(v.replace("versionCode 32","versionCode 33",1).replace("versionName '2.3.11'","versionName '2.3.12'",1),encoding="utf-8")
print("2.3.12: bounded App Open, Esquelas link and initial localized UI")
