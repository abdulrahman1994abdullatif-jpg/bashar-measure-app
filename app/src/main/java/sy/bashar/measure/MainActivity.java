package sy.bashar.measure;

import android.Manifest;
import android.app.Activity;
import android.content.ContentValues;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;

public class MainActivity extends Activity {
    static final String HOST = "https://bashar.app/";
    static final int REQ_FILE = 1;
    WebView web;
    ValueCallback<Uri[]> fileCb;
    Uri cameraUri;
    OutputStream outStream;
    Uri outUri;
    File outFile;
    String outMime;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (Build.VERSION.SDK_INT < 29 && checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, 7);
        }
        web = new WebView(this);
        setContentView(web);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        web.addJavascriptInterface(new Bridge(), "AndroidApp");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                String u = r.getUrl().toString();
                if (u.startsWith(HOST)) {
                    String path = u.substring(HOST.length());
                    int q = path.indexOf('?'); if (q >= 0) path = path.substring(0, q);
                    if (path.length() == 0) path = "index.html";
                    try {
                        InputStream in = getAssets().open("www/" + path);
                        String mime = path.endsWith(".html") ? "text/html" : path.endsWith(".png") ? "image/png" : "application/octet-stream";
                        return new WebResourceResponse(mime, "utf-8", in);
                    } catch (Exception e) { return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, null); }
                }
                return null;
            }
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                String u = r.getUrl().toString();
                if (u.startsWith(HOST)) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (Exception e) {}
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (fileCb != null) fileCb.onReceiveValue(null);
                fileCb = cb;
                boolean image = false;
                for (String t : p.getAcceptTypes()) if (t != null && t.startsWith("image")) image = true;
                Intent pick = new Intent(Intent.ACTION_GET_CONTENT);
                pick.addCategory(Intent.CATEGORY_OPENABLE);
                pick.setType(image ? "image/*" : "*/*");
                if (p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) pick.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                Intent chooser = Intent.createChooser(pick, image ? "التقط صورة أو اختر من المعرض" : "اختر الملف");
                cameraUri = null;
                if (image) {
                    try {
                        ContentValues cv = new ContentValues();
                        cv.put(MediaStore.Images.Media.DISPLAY_NAME, "bashar_" + System.currentTimeMillis() + ".jpg");
                        cv.put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg");
                        if (Build.VERSION.SDK_INT >= 29) cv.put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/BasharMeasure");
                        cameraUri = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv);
                        Intent cam = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
                        cam.putExtra(MediaStore.EXTRA_OUTPUT, cameraUri);
                        cam.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
                        if (p.isCaptureEnabled()) chooser = cam;
                        else chooser.putExtra(Intent.EXTRA_INITIAL_INTENTS, new Intent[]{cam});
                    } catch (Exception e) { cameraUri = null; }
                }
                try { startActivityForResult(chooser, REQ_FILE); }
                catch (Exception e) { fileCb.onReceiveValue(null); fileCb = null; return false; }
                return true;
            }
        });
        if (b != null) web.restoreState(b); else web.loadUrl(HOST + "index.html");
    }

    @Override
    protected void onSaveInstanceState(Bundle o) { super.onSaveInstanceState(o); web.saveState(o); }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req != REQ_FILE || fileCb == null) { super.onActivityResult(req, res, data); return; }
        ArrayList<Uri> out = new ArrayList<Uri>();
        if (res == RESULT_OK) {
            if (data != null && data.getClipData() != null) {
                for (int i = 0; i < data.getClipData().getItemCount(); i++) out.add(data.getClipData().getItemAt(i).getUri());
            } else if (data != null && data.getData() != null) {
                out.add(data.getData());
            } else if (cameraUri != null) {
                out.add(cameraUri);
            }
        } else if (cameraUri != null) {
            try { getContentResolver().delete(cameraUri, null, null); } catch (Exception e) {}
        }
        if (out.size() > 0 && cameraUri != null && !out.contains(cameraUri)) {
            try { getContentResolver().delete(cameraUri, null, null); } catch (Exception e) {}
        }
        fileCb.onReceiveValue(out.size() > 0 ? out.toArray(new Uri[0]) : null);
        fileCb = null;
    }

    @Override
    public void onBackPressed() {
        web.evaluateJavascript("(window.appBack&&window.appBack())?'1':'0'", new ValueCallback<String>() {
            public void onReceiveValue(String v) { if (v == null || !v.contains("1")) finish(); }
        });
    }

    class Bridge {
        @JavascriptInterface
        public boolean begin(String name, String mime) {
            try {
                outMime = mime; outUri = null; outFile = null;
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues cv = new ContentValues();
                    cv.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                    cv.put(MediaStore.MediaColumns.MIME_TYPE, mime);
                    cv.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
                    outUri = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                    outStream = getContentResolver().openOutputStream(outUri);
                } else {
                    File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
                    dir.mkdirs();
                    outFile = new File(dir, name);
                    outStream = new FileOutputStream(outFile);
                }
                return true;
            } catch (Exception e) { return false; }
        }
        @JavascriptInterface
        public boolean chunk(String b64) {
            try { outStream.write(Base64.decode(b64, Base64.DEFAULT)); return true; } catch (Exception e) { return false; }
        }
        @JavascriptInterface
        public boolean end(final boolean share) {
            try {
                outStream.close(); outStream = null;
                runOnUiThread(new Runnable() { public void run() {
                    Toast.makeText(MainActivity.this, "حُفظ الملف في مجلد التنزيلات", Toast.LENGTH_LONG).show();
                    if (share) shareOut();
                }});
                return true;
            } catch (Exception e) { return false; }
        }
        @JavascriptInterface
        public void share() { runOnUiThread(new Runnable() { public void run() { shareOut(); } }); }
    }

    void shareOut() {
        try {
            Uri u = outUri;
            if (u == null && outFile != null) {
                u = MediaStore.Files.getContentUri("external");
                Toast.makeText(this, "الملف في مجلد Download: " + outFile.getName(), Toast.LENGTH_LONG).show();
                return;
            }
            Intent s = new Intent(Intent.ACTION_SEND);
            s.setType(outMime);
            s.putExtra(Intent.EXTRA_STREAM, u);
            s.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivity(Intent.createChooser(s, "إرسال ملف القياسات"));
        } catch (Exception e) {
            Toast.makeText(this, "تعذر فتح المشاركة، الملف في مجلد التنزيلات", Toast.LENGTH_LONG).show();
        }
    }
}
