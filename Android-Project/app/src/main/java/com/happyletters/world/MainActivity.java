package com.happyletters.world;
import android.app.Activity;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.view.View;
import java.util.Locale;

public class MainActivity extends Activity {
    private WebView webView;
    private TextToSpeech textToSpeech;
    private boolean speechReady;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(android.graphics.Color.rgb(139,224,255));
        getWindow().setNavigationBarColor(android.graphics.Color.rgb(23,67,106));
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
        webView = new WebView(this);
        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setSupportZoom(false);
        webView.setWebViewClient(new WebViewClient());
        webView.setWebChromeClient(new WebChromeClient());
        webView.addJavascriptInterface(new SpeechInterface(), "HlwSpeech");
        webView.loadUrl("file:///android_asset/index.html");
        setContentView(webView);

        textToSpeech = new TextToSpeech(this, status -> {
            speechReady = status == TextToSpeech.SUCCESS;
            if (speechReady) textToSpeech.setLanguage(Locale.forLanguageTag("ar-SA"));
        });
    }

    public class SpeechInterface {
        @JavascriptInterface
        public void speak(final String text, final String localeTag) {
            if (!speechReady || text == null || text.isEmpty()) return;
            runOnUiThread(() -> {
                textToSpeech.setLanguage(Locale.forLanguageTag(localeTag));
                textToSpeech.speak(text, TextToSpeech.QUEUE_FLUSH, null, "happy-letters");
            });
        }

        @JavascriptInterface
        public void stop() {
            if (textToSpeech != null) runOnUiThread(() -> textToSpeech.stop());
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null) {
            webView.evaluateJavascript(
                "(function(){var g=document.getElementById('game');var a=document.getElementById('activities');"
                + "if(g&&g.classList.contains('active')){closeGame();return true;}"
                + "if(a&&a.classList.contains('active')){showHome();return true;}return false;}())",
                value -> {
                    if (!"true".equals(value)) super.onBackPressed();
                });
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onDestroy() {
        if (textToSpeech != null) {
            textToSpeech.stop();
            textToSpeech.shutdown();
            textToSpeech = null;
        }
        if (webView != null) {
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}