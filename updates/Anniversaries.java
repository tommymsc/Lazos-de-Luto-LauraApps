package gratis.lazosdeluto;

import android.app.*;
import android.content.*;
import android.os.Build;
import android.widget.Toast;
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
        return tr(c,"Aniversarios de recuerdo","Memorial anniversaries","Aniversários de falecimento");
    }
    static Set<String> dates(Context c){
        return new TreeSet<>(data(c).getStringSet("annual",Collections.emptySet()));
    }
    static String date(Context c,int id){
        return String.format(Locale.US,"%02d/%02d",id%100,id/100);
    }
    static void manage(Activity a){
        String[] keys=dates(a).toArray(new String[0]);
        String[] rows=new String[keys.length+1];
        rows[0]=tr(a,"+ Añadir fecha","+ Add date","+ Adicionar data");
        for(int i=0;i<keys.length;i++)
            rows[i+1]=date(a,Integer.parseInt(keys[i]))+"   ·   "+tr(a,"Eliminar","Remove","Excluir");
        new AlertDialog.Builder(a).setTitle(title(a)).setItems(rows,(dlg,index)->{
            if(index==0){
                Calendar today=Calendar.getInstance();
                new DatePickerDialog(a,(picker,y,m,d)->confirm(a,(m+1)*100+d),
                    today.get(Calendar.YEAR),today.get(Calendar.MONTH),today.get(Calendar.DAY_OF_MONTH)).show();
            }else{
                int id=Integer.parseInt(keys[index-1]);
                new AlertDialog.Builder(a).setTitle(tr(a,"¿Eliminar?","Remove?","Excluir?")+" "+rows[index])
                    .setNegativeButton(android.R.string.cancel,null).setPositiveButton(android.R.string.ok,(dialog,w)->{
                        Set<String> s=dates(a);s.remove(keys[index-1]);data(a).edit().putStringSet("annual",s).apply();
                        a.getSystemService(AlarmManager.class).cancel(alarm(a,id));
                        a.getSystemService(NotificationManager.class).cancel(id);
                        manage(a);
                    }).show();
            }
        }).setNegativeButton(android.R.string.cancel,null).show();
    }
    static void confirm(Activity a,int id){
        String info=tr(a,"Cada año cerca de las 9 de la mañana. Solo guardamos el día y el mes en este dispositivo.",
            "Every year around 9 AM. Only the day and month are stored on this device.",
            "Todo ano por volta das 9h. Guardamos apenas dia e mês neste dispositivo.");
        if(id==229) info+=tr(a," En años no bisiestos se usa el 28 de febrero."," In non-leap years we use February 28."," Em anos não bissextos usamos 28 de fevereiro.");
        new AlertDialog.Builder(a).setTitle(date(a,id)+" (DD/MM)").setMessage(info)
            .setNegativeButton(android.R.string.cancel,null).setPositiveButton(android.R.string.ok,(dlg,w)->{
                if(Build.VERSION.SDK_INT>=33 && a.checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0){
                    data(a).edit().putInt("pendingDate",id).apply();
                    a.requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},REQUEST);
                }else add(a,id);
            }).show();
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
