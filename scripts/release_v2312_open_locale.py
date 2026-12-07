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
langs=["","en","pt"]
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

# Explicit language selection, no recreation of Activity or ad lifecycle.
extra=[
["Idioma","Language","Idioma"],
["💜  Mensajes de consuelo     ›","💜  Words of comfort     ›","💜  Mensagens de conforto     ›"],
["💜 Mensajes de consuelo","💜 Words of comfort","💜 Mensagens de conforto"],
["‹  Mensajes de consuelo","‹  Words of comfort","‹  Mensagens de conforto"],
["Distinción y cariño","Elegance and affection","Distinção e carinho"],
["Serenidad y respeto","Serenity and respect","Serenidade e respeito"],
["Flores para recordar","Flowers to remember","Flores para recordar"],
["Fe y esperanza","Faith and hope","Fé e esperança"],
["Diseños contemporáneos","Contemporary designs","Designs contemporâneos"],
["10 lazos · ","10 ribbons · ","10 laços · "],
["✦ Destacados premium  ›","✦ Featured designs  ›","✦ Destaques premium  ›"],
["Destacados premium","Featured designs","Destaques premium"],
["48 mensajes originales para copiar y compartir.","48 original messages to copy and share.","48 mensagens originais para copiar e compartilhar."],
["   ·   12 mensajes  ›","   ·   12 messages  ›","   ·   12 mensagens  ›"],
["Mensaje","Message","Mensagem"],
["Mensaje copiado","Message copied","Mensagem copiada"],
["Compartir mensaje","Share message","Compartilhar mensagem"],
["Todavía no tienes favoritos. Abre una categoría y guarda los que te gusten.","No favorites yet. Open a category and save the designs you like.","Ainda não há favoritos. Abra uma categoria e salve os desenhos que gostar."],
["Página ","Page ","Página "],
[" de "," of "," de "],
[" diseños"," designs"," desenhos"],
["Ver y compartir ›","View and share ›","Ver e compartilhar ›"],
["‹ Anterior","‹ Previous","‹ Anterior"],
["Siguiente ›","Next ›","Próximo ›"],
["♥ Quitar de favoritos","♥ Remove from favorites","♥ Remover dos favoritos"],
["♡ Añadir a favoritos","♡ Add to favorites","♡ Adicionar aos favoritos"],
["Elegantes","Elegant","Elegantes"],["Sobrios","Simple","Sóbrios"],["Florales","Floral","Florais"],["Religiosos","Religious","Religiosos"],["Modernos","Modern","Modernos"],
["Imagen guardada","Image saved","Imagem salva"],["No se pudo guardar","Could not save","Não foi possível salvar"],["No se pudo compartir","Could not share","Não foi possível compartilhar"],["Compartir lazo","Share ribbon","Compartilhar laço"],
["Mi más sentido pésame. Te acompaño de corazón.","My deepest condolences. My heart is with you.","Meus sinceros sentimentos. Estou com você de coração."],
["Recibe un abrazo sincero en este momento difícil.","Sending you a heartfelt hug in this difficult time.","Receba um abraço sincero neste momento difícil."],
["Que el cariño de tu familia te brinde consuelo.","May your family's love bring you comfort.","Que o carinho da sua família lhe traga conforto."],
["Comparto tu tristeza con respeto y afecto.","I share your sorrow with respect and affection.","Compartilho sua tristeza com respeito e carinho."],
["Te acompaño en el dolor y en el recuerdo.","I stand with you in grief and remembrance.","Estou com você na dor e na lembrança."],
["Mis pensamientos están contigo y tu familia.","My thoughts are with you and your family.","Meus pensamentos estão com você e sua família."],
["No hay palabras suficientes, pero sí todo mi cariño.","Words are not enough, but you have all my love.","Não há palavras suficientes, mas você tem todo o meu carinho."],
["Que encuentres serenidad rodeado de quienes te aman.","May you find peace surrounded by those who love you.","Que encontre serenidade junto de quem lhe ama."],
["Aquí estoy para acompañarte cuando lo necesites.","I am here whenever you need me.","Estou aqui sempre que precisar."],
["Con profundo respeto, recibe nuestras condolencias.","With deepest respect, please accept our condolences.","Com profundo respeito, receba nossas condolências."],
["Que la paz llegue poco a poco a tu corazón.","May peace gradually reach your heart.","Que a paz chegue aos poucos ao seu coração."],
["Mi solidaridad y afecto en este tiempo de duelo.","My sympathy and affection in this time of grief.","Minha solidariedade e carinho neste momento de luto."],
["Su amor permanece vivo en cada recuerdo compartido.","Their love lives on in every shared memory.","Seu amor permanece vivo em cada lembrança compartilhada."],
["Hay huellas que el tiempo jamás podrá borrar.","Some footprints can never be erased by time.","Há marcas que o tempo jamais poderá apagar."],
["Su recuerdo nos acompañará cada día.","Their memory will be with us each day.","Sua lembrança nos acompanhará a cada dia."],
["Quedan las sonrisas, las enseñanzas y el amor.","The smiles, lessons and love remain.","Ficam os sorrisos, os ensinamentos e o amor."],
["Una vida querida nunca se olvida.","A beloved life is never forgotten.","Uma vida querida nunca é esquecida."],
["El cariño verdadero permanece más allá de la despedida.","True affection remains beyond farewell.","O carinho verdadeiro permanece além da despedida."],
["Recordar también es una manera de abrazar.","Remembering is another way to embrace.","Recordar também é uma forma de abraçar."],
["Siempre habrá un lugar para su memoria en nuestros corazones.","There will always be a place for their memory in our hearts.","Sempre haverá um lugar para sua memória em nossos corações."],
["Los momentos compartidos seguirán dando luz.","Our shared moments will continue to shine.","Os momentos compartilhados continuarão iluminando."],
["La gratitud por haberle conocido perdura.","Gratitude for having known them endures.","A gratidão por ter conhecido essa pessoa permanece."],
["Su ejemplo seguirá inspirándonos.","Their example will continue to inspire us.","Seu exemplo continuará nos inspirando."],
["El amor deja recuerdos que nos sostienen.","Love leaves memories that sustain us.","O amor deixa lembranças que nos sustentam."],
["Un día a la vez, con paciencia y amor.","One day at a time, with patience and love.","Um dia de cada vez, com paciência e amor."],
["Permítete sentir y sanar a tu propio ritmo.","Allow yourself to feel and heal at your own pace.","Permita-se sentir e se recuperar no seu próprio ritmo."],
["No tienes que recorrer este camino en soledad.","You do not have to walk this path alone.","Você não precisa percorrer este caminho sozinho."],
["Que cada día traiga un instante de calma.","May each day bring a moment of calm.","Que cada dia traga um instante de calma."],
["Hay fuerza también en pedir apoyo.","There is strength in asking for support.","Também há força em pedir apoio."],
["Que la ternura de quienes te rodean te acompañe.","May the kindness of those around you be with you.","Que a ternura de quem está ao seu redor lhe acompanhe."],
["Tu dolor merece tiempo y comprensión.","Your grief deserves time and understanding.","Sua dor merece tempo e compreensão."],
["Respira, descansa y cuídate con cariño.","Breathe, rest and take gentle care of yourself.","Respire, descanse e cuide-se com carinho."],
["Que los buenos recuerdos sean un refugio.","May good memories be a refuge.","Que as boas lembranças sejam um refúgio."],
["La esperanza puede volver en pequeños momentos.","Hope can return in small moments.","A esperança pode voltar em pequenos momentos."],
["Honrar su memoria también es seguir adelante.","Moving forward can also honor their memory.","Honrar sua memória também é seguir em frente."],
["Te deseo paz para atravesar esta ausencia.","I wish you peace as you face this absence.","Desejo-lhe paz para atravessar esta ausência."],
["Hasta siempre, con amor y gratitud.","Farewell, with love and gratitude.","Até sempre, com amor e gratidão."],
["Gracias por todo lo que compartimos.","Thank you for everything we shared.","Obrigado por tudo que compartilhamos."],
["Tu recuerdo seguirá iluminando nuestros días.","Your memory will continue to light our days.","Sua lembrança continuará iluminando nossos dias."],
["Descansa en paz; vivirás en nuestra memoria.","Rest in peace; you will live on in our memory.","Descanse em paz; você viverá em nossa memória."],
["Nos despedimos con cariño y profundo respeto.","We say goodbye with affection and deep respect.","Despedimo-nos com carinho e profundo respeito."],
["Lo vivido contigo permanece para siempre.","What we shared with you remains forever.","O que vivemos com você permanece para sempre."],
["Tu historia seguirá en quienes te amamos.","Your story lives on in those who love you.","Sua história seguirá viva em quem lhe ama."],
["Siempre presente, aunque ya no estés aquí.","Always present, even though you are no longer here.","Sempre presente, mesmo não estando mais aqui."],
["Tu partida deja silencio y un amor inmenso.","Your departure leaves silence and immense love.","Sua partida deixa silêncio e um amor imenso."],
["Que tu descanso sea sereno.","May your rest be peaceful.","Que seu descanso seja sereno."],
["Gracias por cada abrazo y cada enseñanza.","Thank you for every hug and every lesson.","Obrigado por cada abraço e cada ensinamento."],
["Nos queda tu luz, tu legado y tu recuerdo.","Your light, legacy and memory remain with us.","Ficam sua luz, seu legado e sua lembrança."]
]
# Load resources using a localized configuration without restarting the Activity.
s=p.read_text(encoding="utf-8")
start=s.index(" private String localText(String value){")
end=s.index("\n }",start)+3
allrows=[row[:3] for row in rows]+extra
assert len({key(row[0]) for row in allrows})==len(allrows)
s=s[:start]+''' private String selectedLanguage(){
  String saved=prefs.getString("ui_language","");
  if(!saved.isEmpty())return saved;
  String device=java.util.Locale.getDefault().getLanguage();
  return ("en".equals(device)||"pt".equals(device))?device:"es";
 }
 private String localized(int id){
  android.content.res.Configuration config=new android.content.res.Configuration(getResources().getConfiguration());
  config.setLocale(new java.util.Locale(selectedLanguage()));
  return createConfigurationContext(config).getString(id);
 }
 private void selectLanguage(){
  String[] labels={"Español","English","Português"};
  String[] codes={"es","en","pt"};
  int checked=java.util.Arrays.asList(codes).indexOf(selectedLanguage());
  new AlertDialog.Builder(this).setTitle(localText("Idioma"))
   .setSingleChoiceItems(labels,checked,(dialog,which)->{
    prefs.edit().putString("ui_language",codes[which]).apply();
    dialog.dismiss();showHome();
   }).setNegativeButton(localText("Cerrar"),null).show();
 }
 private String localText(String value){
  switch(value){
'''+''.join("   case "+json.dumps(row[0],ensure_ascii=False)+": return localized(R.string."+key(row[0])+");\n" for row in allrows)+'''   default:return value;
  }
 }'''+s[end:]
start=s.index(" private void showHome(){")
end=s.index(" private void enterCategory(int category){")
ui=s[start:end]
for row in extra:
 literal=json.dumps(row[0],ensure_ascii=False)
 ui=ui.replace(literal,"localText("+literal+")")
# Categories stored in source arrays can be translated at display time.
ui=ui.replace("groups[style]","localText(groups[style])")
# selector added to home only, not counted as ad navigation
anchor='  root.addView(label(localText("50 diseños para honrar y recordar"),14));'
assert ui.count(anchor)==1
ui=ui.replace(anchor,anchor+'''
  TextView language=tile("🌐  "+localText("Idioma")+"  ›",14,0xff60466e,0xffefe6ee);
  root.addView(language,new LinearLayout.LayoutParams(-1,-2));
  language.setOnClickListener(v->selectLanguage());
''',1)
s=s[:start]+ui+s[end:]
for col,lang in enumerate(["","en","pt"]):
 res=ET.Element("resources")
 for row in allrows:
  el=ET.SubElement(res,"string",{"name":key(row[0])})
  el.text='"'+row[col].replace("\\","\\\\").replace('"','\\"').replace("'","\\'").replace("\n","\\n")+'"'
 dest=Path("app/src/main/res/values"+("-"+lang if lang else ""))/ "lazos_localized.xml"
 ET.ElementTree(res).write(dest,encoding="utf-8",xml_declaration=True)
p.write_text(s,encoding="utf-8")
v=g.read_text(encoding="utf-8")
g.write_text(v.replace("versionCode 33","versionCode 34",1).replace("versionName '2.3.12'","versionName '2.3.13'",1),encoding="utf-8")
print("2.3.13: Spanish, English and Portuguese language selector and localized messages")


# 2.3.14: move the existing cross-promotion to a prominent position.
s=p.read_text(encoding="utf-8")
start=s.index(" private void showHome(){")
end=s.index(" private void attachAd(){",start)
home=s[start:end]
a=home.index("  TextView promo=tile(")
z=home.index("  promo.setOnClickListener(v->openEsquelas());",a)+len("  promo.setOnClickListener(v->openEsquelas());")
home=home[:a]+home[z:]
anchor='  root.addView(label(localText("50 diseños para honrar y recordar"),14));'
assert home.count(anchor)==1
home=home.replace(anchor,anchor+'''
  LinearLayout esquelasCard=new LinearLayout(this);
  esquelasCard.setOrientation(1);
  esquelasCard.setPadding(dp(14),dp(12),dp(14),dp(12));
  esquelasCard.setBackground(rounded(0xffefe6ee,16));
  LinearLayout.LayoutParams esquelasParams=new LinearLayout.LayoutParams(-1,-2);
  esquelasParams.setMargins(0,dp(8),0,dp(8));
  root.addView(esquelasCard,esquelasParams);
  TextView esquelasLabel=label(esquelasText(0),18);
  esquelasLabel.setTypeface(null,1);
  esquelasLabel.setTextColor(0xff493454);
  esquelasCard.addView(esquelasLabel);
  esquelasCard.addView(label(esquelasText(1),13));
  Button esquelasButton=new Button(this);
  esquelasButton.setText(esquelasText(2));
  esquelasCard.addView(esquelasButton,new LinearLayout.LayoutParams(-1,-2));
  esquelasButton.setOnClickListener(v->openEsquelas());
''',1)
s=s[:start]+home+s[end:]
anchor=" private void openEsquelas(){"
assert s.count(anchor)==1
s=s.replace(anchor,''' private String esquelasText(int index){
  String lang=selectedLanguage();
  String[] es={"Esquelas y Avisos de Luto","Crea avisos personalizados con fotos y dedicatorias en nuestra otra app.","Ver Esquelas en Google Play"};
  String[] en={"Memorial & Funeral Notices","Create personalized notices with photos and dedications in our other app.","View memorial notices on Google Play"};
  String[] pt={"Avisos de Falecimento","Crie avisos personalizados com fotos e dedicatórias em nosso outro app.","Ver avisos no Google Play"};
  return ("en".equals(lang)?en:"pt".equals(lang)?pt:es)[index];
 }
'''+anchor,1)
assert s.count("esquelasButton.setOnClickListener(v->openEsquelas());")==1
assert "INTERSTITIAL_ACTIONS=3" in s and "CATEGORY_AD_COOLDOWN_MS=45000L" in s
p.write_text(s,encoding="utf-8")
v=g.read_text(encoding="utf-8")
assert v.count("versionCode 34")==1 and v.count("versionName '2.3.13'")==1
g.write_text(v.replace("versionCode 34","versionCode 35",1).replace("versionName '2.3.13'","versionName '2.3.14'",1),encoding="utf-8")
print("2.3.14: prominent localized Esquelas card; advertising code unchanged")
