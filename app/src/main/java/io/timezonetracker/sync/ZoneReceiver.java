package io.timezonetracker.sync;
import android.content.*; import androidx.work.*;
public class ZoneReceiver extends BroadcastReceiver {
 public void onReceive(Context c,Intent i){if(Intent.ACTION_TIMEZONE_CHANGED.equals(i.getAction()) && c.getSharedPreferences("sync",0).getBoolean("auto",true)) enqueue(c);}
 static void enqueue(Context c){ WorkManager.getInstance(c).enqueueUniqueWork("zone-sync",ExistingWorkPolicy.APPEND_OR_REPLACE,new OneTimeWorkRequest.Builder(SyncWorker.class).setConstraints(new Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()).build()); }
}
