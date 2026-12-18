package gratis.lazosdeluto;

import android.app.*;
import android.content.*;
import android.os.Build;
import android.widget.*;
import java.util.*;

public final class Anniversaries extends BroadcastReceiver {
    static final String CHANNEL="anniversaries";
    static final int REQUEST=7012;
    static SharedPreferences data(Context c){ return c.getSharedPreferences("favs",0); }
    static String tr(Context c,String es,String en,String pt){
        String lang=data(c).getString("ui_language","");
        if(lang.isEmpty()) lang=Locale.getDefault().getLanguage();
        return "en".equals(lang)?en:"pt".equals(lang)?pt:es;
    }
    static String title(Context c){
        return tr(c,"Aniversarios luctuosos","Memorial anniversaries","Aniversários de falecimento");
    }
    static Set<String> dates(Context c){
        return new TreeSet<>(data(c).getStringSet("annual",Collections.emptySet()));
    }
    static String date(Context c,int id){
        return String.format(Locale.US,"%02d/%02d",id%100,id/100);
    }
    static String explanation(Context c){
        return tr(c,"Recibe un aviso cada año en la fecha de fallecimiento de un familiar o ser querido.",
            "Get a yearly reminder on the anniversary of a loved one’s passing.",
            "Receba um aviso anual na data de falecimento de um familiar ou ente querido.");
    }
    static int dp(Context c,int n){return Math.round(n*c.getResources().getDisplayMetrics().density);}
    static TextView line(Context c,String value,int size,int color,boolean bold){
        TextView t=new TextView(c);
        t.setText(value);t.setTextSize(size);t.setTextColor(color);
        if(bold)t.setTypeface(null,android.graphics.Typeface.BOLD);
        t.setPadding(0,dp(c,4),0,dp(c,4));return t;
    }
    static android.graphics.drawable.GradientDrawable surface(Context c,int color){
        android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();
        bg.setColor(color);bg.setCornerRadius(dp(c,18));return bg;
    }
    static LinearLayout card(Activity a){
        LinearLayout card=new LinearLayout(a);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(a,17),dp(a,12),dp(a,17),dp(a,12));
        card.setBackground(surface(a,0xff503460));
        card.addView(line(a,tr(a,"♡   EN SU MEMORIA","♡   IN MEMORY","♡   EM MEMÓRIA"),12,0xffffdfa6,true));
        card.addView(line(a,title(a),20,0xffffffff,true));
        card.addView(line(a,explanation(a),15,0xfff8eefc,false));
        card.addView(line(a,tr(a,"Elegir día y mes  ›","Choose day and month  ›","Escolher dia e mês  ›"),15,0xffffdfa6,true));
        card.setFocusable(true);card.setOnClickListener(v->manage(a));return card;
    }
    static void manage(Activity a){
        Calendar today=Calendar.getInstance();
        manage(a,today.get(Calendar.MONTH)+1,today.get(Calendar.DAY_OF_MONTH));
    }
    static void manage(Activity a,int m,int d){
        String lang=data(a).getString("ui_language","");
        if(lang.isEmpty())lang=Locale.getDefault().getLanguage();
        Locale locale=new Locale(lang.equals("en")||lang.equals("pt")?lang:"es");
        String[] months=Arrays.copyOf(new java.text.DateFormatSymbols(locale).getMonths(),12);
        ScrollView scroll=new ScrollView(a);
        LinearLayout box=new LinearLayout(a);box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(a,20),dp(a,18),dp(a,20),dp(a,8));scroll.addView(box);
        box.addView(line(a,title(a),21,0xff503460,true));
        box.addView(line(a,explanation(a),14,0xff514555,false));
        LinearLayout pick=new LinearLayout(a);
        NumberPicker day=new NumberPicker(a),month=new NumberPicker(a);
        month.setMinValue(1);month.setMaxValue(12);month.setDisplayedValues(months);month.setValue(m);
        day.setMinValue(1);day.setMaxValue(at(2000,m*100+1).getActualMaximum(Calendar.DAY_OF_MONTH));day.setValue(d);
        day.setContentDescription(tr(a,"Día","Day","Dia"));month.setContentDescription(tr(a,"Mes","Month","Mês"));
        for(NumberPicker wheel:new NumberPicker[]{day,month}){
            wheel.setDescendantFocusability(android.view.ViewGroup.FOCUS_BLOCK_DESCENDANTS);
            pick.addView(wheel,new LinearLayout.LayoutParams(0,dp(a,144),wheel==day?1:2));
        }
        box.addView(pick);
        TextView note=line(a,"",13,0xff59505c,false);box.addView(note);
        Button save=new Button(a);save.setAllCaps(false);save.setTextColor(0xffffffff);
        save.setBackground(surface(a,0xff664474));box.addView(save,new LinearLayout.LayoutParams(-1,-2));
        Runnable refresh=()->{
            int id=month.getValue()*100+day.getValue();
            boolean active=dates(a).contains(""+id);
            save.setEnabled(!active);save.setAlpha(active?0.65f:1f);
            save.setText((active?tr(a,"Ya programado","Already scheduled","Já agendado"):
                tr(a,"Activar aviso","Set reminder","Ativar aviso"))+" · "+day.getValue()+" "+months[month.getValue()-1]);
            String info=tr(a,"Aviso anual cerca de las 9 a. m. La fecha queda solo en tu teléfono.",
                "Yearly around 9 AM. The date stays on your phone.","Anualmente por volta das 9h. A data fica apenas no celular.");
            if(id==229)info+=tr(a," En años no bisiestos se usa el 28 de febrero."," February 28 in non-leap years."," Dia 28 de fevereiro em anos não bissextos.");
            note.setText(info);
        };
        month.setOnValueChangedListener((wheel,old,n)->{
            int value=day.getValue();
            int max=at(2000,n*100+1).getActualMaximum(Calendar.DAY_OF_MONTH);
            day.setMaxValue(max);day.setValue(Math.min(value,max));refresh.run();
        });
        day.setOnValueChangedListener((wheel,old,n)->refresh.run());refresh.run();
        AlertDialog dialog=new AlertDialog.Builder(a).setView(scroll).setNegativeButton(android.R.string.cancel,null).create();
        save.setOnClickListener(v->{
            int id=month.getValue()*100+day.getValue();
            dialog.dismiss();
            if(Build.VERSION.SDK_INT>=33 && a.checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0){
                data(a).edit().putInt("pendingDate",id).apply();
                a.requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},REQUEST);
            }else add(a,id);
        });
        TreeSet<Integer> sorted=new TreeSet<>();
        for(String key:dates(a))sorted.add(Integer.parseInt(key));
        if(!sorted.isEmpty())box.addView(line(a,tr(a,"Mis avisos","My reminders","Meus avisos"),16,0xff503460,true));
        for(int id:sorted){
            String name=(id%100)+" "+months[id/100-1];
            Button remove=new Button(a);remove.setAllCaps(false);
            remove.setText(name+"   ·   "+tr(a,"Eliminar","Remove","Excluir"));box.addView(remove);
            remove.setOnClickListener(v->new AlertDialog.Builder(a).setTitle(tr(a,"Eliminar aviso","Remove reminder","Excluir aviso")+" · "+name)
                .setNegativeButton(android.R.string.cancel,null).setPositiveButton(android.R.string.ok,(dlg,w)->{
                    Set<String> s=dates(a);s.remove(""+id);data(a).edit().putStringSet("annual",s).apply();
                    a.getSystemService(AlarmManager.class).cancel(alarm(a,id));
                    a.getSystemService(NotificationManager.class).cancel(id);
                    dialog.dismiss();manage(a,month.getValue(),day.getValue());
                }).show());
        }
        dialog.show();
    }
    static void permission(Activity a,boolean granted){
        int id=data(a).getInt("pendingDate",0);
        data(a).edit().remove("pendingDate").apply();
        if(granted && id>0)add(a,id);else blocked(a);
    }
    static void blocked(Context c){
        Toast.makeText(c,tr(c,"Activa las notificaciones para añadir el aviso.","Enable notifications to add reminders.","Ative as notificações para adicionar lembretes."),Toast.LENGTH_LONG).show();
    }
    static void add(Activity a,int id){
        NotificationManager nm=a.getSystemService(NotificationManager.class);
        if(Build.VERSION.SDK_INT>=26){
            nm.createNotificationChannel(new NotificationChannel(CHANNEL,title(a),NotificationManager.IMPORTANCE_DEFAULT));
            if(nm.getNotificationChannel(CHANNEL).getImportance()==0){blocked(a);return;}
        }
        if(Build.VERSION.SDK_INT>=24 && !nm.areNotificationsEnabled()){blocked(a);return;}
        Set<String> s=dates(a);s.add(""+id);data(a).edit().putStringSet("annual",s).apply();
        schedule(a,id);
        Toast.makeText(a,tr(a,"Aviso anual activo","Annual reminder on","Lembrete anual ativo")+" · "+date(a,id),Toast.LENGTH_LONG).show();
    }
    static PendingIntent alarm(Context c,int id){
        return PendingIntent.getBroadcast(c,id,new Intent(c,Anniversaries.class).putExtra("day",id),
            PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
    }
    static Calendar at(int year,int id){
        Calendar cal=Calendar.getInstance();cal.clear();cal.set(year,id/100-1,1,9,0);
        cal.set(Calendar.DAY_OF_MONTH,Math.min(id%100,cal.getActualMaximum(Calendar.DAY_OF_MONTH)));
        return cal;
    }
    static void schedule(Context c,int id){
        int year=Calendar.getInstance().get(Calendar.YEAR);
        Calendar next=at(year,id);
        if(next.getTimeInMillis()<=System.currentTimeMillis() || data(c).getInt("sent"+id,0)==year)next=at(year+1,id);
        c.getSystemService(AlarmManager.class).setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,next.getTimeInMillis(),alarm(c,id));
    }
    @Override public void onReceive(Context c,Intent in){
        Set<String> active=dates(c);
        if(in.getAction()!=null){
            for(String key:active)schedule(c,Integer.parseInt(key));
            return;
        }
        int id=in.getIntExtra("day",0);
        if(!active.contains(""+id))return;
        Calendar now=Calendar.getInstance();int year=now.get(Calendar.YEAR);
        if(at(year,id).get(Calendar.DAY_OF_YEAR)==now.get(Calendar.DAY_OF_YEAR) && data(c).getInt("sent"+id,0)!=year){
            data(c).edit().putInt("sent"+id,year).apply();
            Notification.Builder b=Build.VERSION.SDK_INT>=26?new Notification.Builder(c,CHANNEL):new Notification.Builder(c);
            b.setSmallIcon(android.R.drawable.ic_menu_today).setContentTitle(title(c))
             .setContentText(tr(c,"Hoy es una fecha que elegiste recordar.","Today is a day you chose to remember.","Hoje é uma data que você escolheu lembrar."))
             .setVisibility(Notification.VISIBILITY_PRIVATE).setAutoCancel(true)
             .setContentIntent(PendingIntent.getActivity(c,0,new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_IMMUTABLE));
            if(Build.VERSION.SDK_INT<33 || c.checkSelfPermission("android.permission.POST_NOTIFICATIONS")==0)
                c.getSystemService(NotificationManager.class).notify(id,b.build());
        }
        schedule(c,id);
    }
}
