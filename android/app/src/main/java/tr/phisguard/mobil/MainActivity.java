package tr.phisguard.mobil;

import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.os.*;
import android.provider.Telephony;
import android.telephony.SmsMessage;
import android.text.InputFilter;
import android.view.*;
import android.widget.*;
import java.util.Locale;
import java.util.concurrent.*;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private static final int MINT=0xff39d6b2, RED=0xffff8196, WHITE=0xffedf4ff,
        LIGHT=0xffb3c5dd, DARK=0xff09111e, PANEL=0xff132236;
    private static final String CHANNEL="uyari";
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private TextView status,result,notice;
    private EditText input;
    private Button toggle;
    private LinearLayout history;
    private boolean listening;
    private NotificationManager manager;

    private int dp(int v){return Math.round(v*getResources().getDisplayMetrics().density);}
    private LinearLayout column(){
        LinearLayout box=new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        return box;
    }
    private void style(View view,int color){
        GradientDrawable shape=new GradientDrawable();
        shape.setColor(color);
        shape.setCornerRadius(dp(15));
        view.setBackground(shape);
        view.setPadding(dp(16),dp(14),dp(16),dp(14));
    }
    private void add(LinearLayout box,View v){
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);
        p.topMargin=dp(10);
        box.addView(v,p);
    }
    private TextView label(LinearLayout box,String text,int sp,int color){
        TextView t=new TextView(this);
        t.setText(text); t.setTextColor(color); t.setTextSize(sp);
        if(sp>=18)t.setTypeface(Typeface.DEFAULT_BOLD);
        add(box,t);
        return t;
    }
    private Button action(LinearLayout box,String title,boolean primary,View.OnClickListener f){
        Button b=new Button(this);
        b.setAllCaps(false); b.setText(title); b.setTextColor(primary?DARK:MINT);
        b.setTypeface(Typeface.DEFAULT_BOLD); b.setMinHeight(dp(48));
        style(b,primary?MINT:0xff153933);
        b.setOnClickListener(f); add(box,b);
        return b;
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        manager=getSystemService(NotificationManager.class);
        manager.createNotificationChannel(new NotificationChannel(CHANNEL,"Şüpheli mesajlar",NotificationManager.IMPORTANCE_HIGH));
        ScrollView scroll=new ScrollView(this);
        scroll.setBackgroundColor(DARK);
        scroll.setOnApplyWindowInsetsListener((v,i)->{
            v.setPadding(0,i.getSystemWindowInsetTop(),0,i.getSystemWindowInsetBottom());
            return i;
        });
        LinearLayout page=column();
        page.setPadding(dp(20),dp(16),dp(20),dp(32));
        scroll.addView(page); setContentView(scroll);
        TextView brand=label(page,"  PhisGuard AI",25,WHITE);
        brand.setCompoundDrawablesWithIntrinsicBounds(R.drawable.shield,0,0,0);
        status=label(page,"API kontrol ediliyor…",14,MINT);
        status.setOnClickListener(v->send(null,""));
        label(page,"Mesaj analizi",22,WHITE);
        label(page,"Metin bağlı bilgisayardaki modele gönderilir. Test için örnek mesaj kullan.",14,LIGHT);
        input=new EditText(this);
        input.setHint("Mesajını buraya yaz"); input.setHintTextColor(LIGHT);
        input.setTextColor(WHITE); input.setMinLines(2); input.setMaxLines(5);
        input.setGravity(Gravity.TOP); input.setSaveEnabled(false);
        input.setFilters(new InputFilter[]{new InputFilter.LengthFilter(4096)});
        style(input,PANEL); add(page,input);
        action(page,"Analiz et",true,v->send(input.getText().toString().trim(),"Manuel"));
        result=label(page,"Analiz sonucu burada görünecek.",16,WHITE);
        style(result,PANEL);
        label(page,"Karar skoru olasılık değildir. Model hata yapabilir.",13,LIGHT);
        label(page,"Sunum modu",19,WHITE);
        action(page,"Ders örneğini dene",false,v->demo("Mustafa bugün saat 17.00 de derse gelecek misin?"));
        action(page,"Banka örneğini dene",false,v->demo("Banka hesabınız askıya alınmıştır. Hesabınızı tekrar aktif etmek için hemen bilgilerinizi doğrulayınız. https://example.com"));
        label(page,"Test SMS’leri",19,WHITE);
        label(page,"Dinlemeyi açarsan uygulama ekrandayken yalnızca 5551234 numarasından gelen PG ile başlayan test metinleri bilgisayara gönderilir. Geçmiş SMS’lere erişilmez.",14,LIGHT);
        toggle=action(page,"Test SMS’i dinle",false,v->listen());
        action(page,"Şüpheli mesaj bildirimlerine izin ver",false,v->{
            if(Build.VERSION.SDK_INT>=33 && !allowed(Manifest.permission.POST_NOTIFICATIONS))
                requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},2);
            else notificationState();
        });
        notice=label(page,"",14,LIGHT); notificationState();
        label(page,"Oturum geçmişi",19,WHITE);
        history=column(); add(page,history);
        send(null,"");
    }
    private void demo(String s){ input.setText(s); send(s,"Demo"); }
    private boolean allowed(String p){ return checkSelfPermission(p)==PackageManager.PERMISSION_GRANTED; }
    private void notificationState(){
        notice.setText(manager.areNotificationsEnabled()?"Uygulama bildirimleri açık":"Bildirimler kapalı");
    }
    private void listen(){
        if(listening){stopListening();return;}
        if(!allowed(Manifest.permission.RECEIVE_SMS)){
            requestPermissions(new String[]{Manifest.permission.RECEIVE_SMS},1);return;
        }
        IntentFilter f=new IntentFilter(Telephony.Sms.Intents.SMS_RECEIVED_ACTION);
        if(Build.VERSION.SDK_INT>=33)
            registerReceiver(receiver,f,Manifest.permission.BROADCAST_SMS,null,Context.RECEIVER_EXPORTED);
        else registerReceiver(receiver,f,Manifest.permission.BROADCAST_SMS,null);
        listening=true;
        toggle.setText("Dinleme açık · Durdur");
    }
    private void stopListening(){
        if(listening){unregisterReceiver(receiver);listening=false;toggle.setText("Test SMS’i dinle");}
    }
    private final BroadcastReceiver receiver=new BroadcastReceiver(){
        @Override public void onReceive(Context ctx,Intent i){
            if(!listening || !Telephony.Sms.Intents.SMS_RECEIVED_ACTION.equals(i.getAction()))return;
            StringBuilder text=new StringBuilder();
            for(SmsMessage m:Telephony.Sms.Intents.getMessagesFromIntent(i)){
                if(m==null || !"5551234".equals(m.getOriginatingAddress()) || m.getMessageBody()==null)return;
                text.append(m.getMessageBody());
            }
            if(text.toString().startsWith("PG "))send(text.substring(3).trim(),"Test SMS");
        }
    };
    @Override public void onRequestPermissionsResult(int code,String[] p,int[] r){
        super.onRequestPermissionsResult(code,p,r);
        if(code==1){
            if(allowed(Manifest.permission.RECEIVE_SMS) && !listening)listen();
            else if(!listening)result.setText("SMS izni verilmedi. Demo düğmelerini kullanabilirsin.");
        }
        notificationState();
    }
    private void send(String text,String source){
        if(text!=null){
            if(text.isEmpty()||text.length()>4096){input.setError("1–4096 karakter gir");return;}
            result.setTextColor(LIGHT);result.setText("Analiz ediliyor…");
        }
        worker.execute(()->{
            try{
                JSONObject json=Api.istek(text);
                if(text==null){
                    if(!"hazir".equals(json.getString("durum"))) throw new IllegalStateException();
                    runOnUiThread(()->connected());return;
                }
                int cls=json.getInt("tahmin");
                double score=json.getDouble("karar_skoru");
                if((cls!=0 && cls!=1)||!Double.isFinite(score))throw new IllegalStateException();
                runOnUiThread(()->showResult(source,cls==1,score));
            }catch(Exception e){
                runOnUiThread(()->{
                    status.setTextColor(RED);status.setText("API yanıt vermedi · Tekrar denemek için dokun");
                    if(text!=null)result.setText("Analiz alınamadı. API ve ADB bağlantısını kontrol et.");
                });
            }
        });
    }
    private void connected(){status.setTextColor(MINT);status.setText("●  Yerel API hazır · Yeniden kontrol et");}
    private void showResult(String source,boolean risk,double score){
        if(isDestroyed())return;
        connected();
        String line=String.format(Locale.ROOT,"%s  ·  %s  ·  %+.4f",source,risk?"Şüpheli":"Normal",score);
        result.setText(line);result.setTextColor(risk?RED:MINT);
        TextView row=label(history,line,15,risk?RED:MINT);
        history.removeView(row); history.addView(row,0);
        if(history.getChildCount()>20)history.removeViewAt(20);
        if(risk && manager.areNotificationsEnabled()){
            Notification n=new Notification.Builder(this,CHANNEL).setSmallIcon(R.drawable.shield)
                .setContentTitle("PhisGuard AI · "+source)
                .setContentText("Model mesajı şüpheli buldu. Göndereni doğrula.")
                .setVisibility(Notification.VISIBILITY_PRIVATE).build();
            try{manager.notify(11,n);}catch(SecurityException ignored){notificationState();}
        }
    }
    @Override protected void onStop(){stopListening();super.onStop();}
    @Override protected void onDestroy(){worker.shutdownNow();super.onDestroy();}
}
