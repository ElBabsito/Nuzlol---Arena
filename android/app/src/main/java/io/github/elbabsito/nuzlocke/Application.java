package io.github.elbabsito.nuzlocke;

import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.widget.Toast;

import java.io.PrintWriter;
import java.io.StringWriter;

public class Application extends android.app.Application {

  // Mouchard de plantage : au plantage, l'erreur est notée ; au lancement suivant, elle est
  // copiée dans le presse-papiers (à coller à Claude) puis effacée.
  @Override
  public void onCreate() {
      String v = "?";
      try { android.content.pm.PackageInfo pi = getPackageManager().getPackageInfo(getPackageName(), 0); v = pi.versionName + " (" + pi.versionCode + ")"; } catch (Throwable ignored) { }
      final String ver = v;
      final SharedPreferences sp = getSharedPreferences("nz_crash", Context.MODE_PRIVATE);
      final Thread.UncaughtExceptionHandler prev = Thread.getDefaultUncaughtExceptionHandler();
      Thread.setDefaultUncaughtExceptionHandler(new Thread.UncaughtExceptionHandler() {
          @Override
          public void uncaughtException(Thread th, Throwable ex) {
              try {
                  StringWriter sw = new StringWriter();
                  ex.printStackTrace(new PrintWriter(sw));
                  String head = "Nuzlocke APK " + ver + " | "
                          + Build.MANUFACTURER + " " + Build.MODEL + " | Android " + Build.VERSION.RELEASE
                          + " (SDK " + Build.VERSION.SDK_INT + ") | fil " + th.getName() + "\n";
                  String t = head + sw;
                  if (t.length() > 6000) t = t.substring(0, 6000);
                  sp.edit().putString("trace", t).commit();
              } catch (Throwable ignored) { }
              if (prev != null) prev.uncaughtException(th, ex);
          }
      });
      super.onCreate();
      try {
          String t = sp.getString("trace", null);
          if (t != null) {
              sp.edit().remove("trace").commit();
              ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
              cm.setPrimaryClip(ClipData.newPlainText("Erreur Nuzlocke", t));
              Toast.makeText(this, "Erreur copiée : colle-la à Claude", Toast.LENGTH_LONG).show();
          }
      } catch (Throwable ignored) { }
  }
}
