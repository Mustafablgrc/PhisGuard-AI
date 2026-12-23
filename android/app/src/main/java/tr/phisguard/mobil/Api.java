package tr.phisguard.mobil;

import java.net.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

final class Api {
    // ADB reverse ile bilgisayarın yerel API'sine bağlanır.
    static JSONObject istek(String mesaj) throws Exception {
        String yol = mesaj == null ? "durum" : "analiz";
      HttpURLConnection c = (HttpURLConnection) new URL("http://10.69.184.96:8000/" + yol)
                .openConnection(Proxy.NO_PROXY);
        try {
            c.setInstanceFollowRedirects(false);
            c.setUseCaches(false);
            c.setConnectTimeout(3000);
            c.setReadTimeout(5000);
            if (mesaj != null) {
                byte[] veri = new JSONObject().put("mesaj", mesaj).toString().getBytes(StandardCharsets.UTF_8);
                c.setRequestMethod("POST");
                c.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                c.setDoOutput(true);
                c.setFixedLengthStreamingMode(veri.length);
                try (OutputStream out = c.getOutputStream()) { out.write(veri); }
            }
            if (c.getResponseCode() != 200) throw new IOException();
            try (BufferedReader in = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8))) {
                StringBuilder b = new StringBuilder();
                for (String s; (s = in.readLine()) != null;) {
                    b.append(s);
                    if (b.length() > 4096) throw new IOException();
                }
                return new JSONObject(b.toString());
            }
        } finally { c.disconnect(); }
    }
}
