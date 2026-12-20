package com.emre.sahdustu

import android.annotation.SuppressLint
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.VibrationAttributes
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.media.AudioAttributes
import androidx.core.app.NotificationCompat
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.activity.SystemBarStyle
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.webkit.WebViewAssetLoader
import com.google.android.gms.ads.AdError
import com.google.android.gms.ads.AdListener
import com.google.android.gms.ads.AdRequest
import com.google.android.gms.ads.AdSize
import com.google.android.gms.ads.AdView
import com.google.android.gms.ads.FullScreenContentCallback
import com.google.android.gms.ads.LoadAdError
import com.google.android.gms.ads.MobileAds
import com.google.android.gms.ads.rewarded.RewardedAd
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback
import com.google.android.ump.ConsentInformation
import com.google.android.ump.ConsentRequestParameters
import com.google.android.ump.UserMessagingPlatform
import org.json.JSONArray
import org.json.JSONObject
import java.util.Locale
import com.android.billingclient.api.AcknowledgePurchaseParams
import com.android.billingclient.api.BillingClient
import com.android.billingclient.api.BillingClientStateListener
import com.android.billingclient.api.BillingFlowParams
import com.android.billingclient.api.BillingResult
import com.android.billingclient.api.PendingPurchasesParams
import com.android.billingclient.api.ProductDetails
import com.android.billingclient.api.Purchase
import com.android.billingclient.api.QueryProductDetailsParams
import com.android.billingclient.api.QueryPurchasesParams

class MainActivity : AppCompatActivity() {

    companion object {
        const val BILDIRIM_HEDEF = "bildirimHedef"
        /* Firebase > Authentication > Google > Web SDK yapilandirmasi: Web istemci kimligi (gizli degil) */
        const val GOOGLE_WEB_ISTEMCI = "13497939563-dlb90sb0ptpeb6eevsmjiibu33u28k2l.apps.googleusercontent.com"
    }

    private lateinit var webView: WebView
    /* GEZINME CUBUGU (3 Ekim 2026): menulerde Geri/Ana ekran tuslari gorunur, tahta
       ekraninda gizli (tam ekran). Cubuk gorundugunde WebView kapsayicinin icinde
       cubugun yuksekligi kadar yukari itilir; altta kalan bosluk temaya gore boyanir. */
    private lateinit var kok: android.widget.FrameLayout
    private var gezinmeGoster = false  // acilis animasyonu tam ekran; JS menude acar
    private var gezinmeRenk = 0xFF06070B.toInt()
    private var gezinmeAcik = false   // acik renkli zemin: tuslar koyu cizilsin
    private var tts: TextToSpeech? = null
    private var ttsHazir = false
    private var trDilVar = true        // cihazda Turkce TTS verisi kurulu mu
    private var webViewYok = false     // onDestroy sonrasi JS cagrilarini engelle

    // ---- REKLAM ----
    // ESKIDEN elle degistirilen bir bayrakti (REKLAM_TEST = true) ve iki yonlu
    // risk tasiyordu: yayina cikarken false yapmayi unutursan gercek reklam hic
    // gosterilmez; test ederken false birakirsan kendi cihazinda gercek reklama
    // tiklayip AdMob hesabini geceersiz trafikten kapattirabilirsin.
    // Artik DERLEME TURUNE bagli, elle mudahale gerekmiyor:
    //   debug (Android Studio'dan Run)  -> Google test reklami
    //   release (imzali yayin surumu)   -> gercek reklam birimi
    private val REKLAM_TEST = BuildConfig.DEBUG
    private val REKLAM_BIRIMI: String
        get() = if (REKLAM_TEST) "ca-app-pub-3940256099942544/5224354917"
        else "ca-app-pub-6150501660747489/3941985052"
    private var odulluReklam: RewardedAd? = null

    /* BANNER (15 Kasim 2026): yalniz menu/liste ekranlarinda, altta. Ne zaman gorunecegine
       oyun kodu karar verir (AndroidKopru.bannerGoster); tahtada ve Premium'da hic yok.
       Debug derlemede Google TEST banneri, yayin surumunde gercek birim. */
    private val BANNER_GERCEK = "ca-app-pub-6150501660747489/9202749668"   // AdMob: Chess64 Android Banner (15 Kasim 2026)
    private val BANNER_BIRIMI: String
        get() = if (REKLAM_TEST || BANNER_GERCEK.isEmpty()) "ca-app-pub-3940256099942544/9214589741" else BANNER_GERCEK
    private var bannerKap: android.widget.FrameLayout? = null
    private var bannerView: AdView? = null
    @Volatile private var bannerIstek = false
    /* 28 Kasim 2026: reklam gercekten yuklenmeden yer ayrilmiyor (yuklenmeyince menunun altinda bos kutu kaliyordu) */
    @Volatile private var bannerYuklendi = false

    private fun bannerUygula() {
        runOnUiThread {
            if (webViewYok) return@runOnUiThread
            val goster = bannerIstek && !premiumVar && reklamSdkHazir
            if (goster && bannerView == null) bannerKur()
            val gorunur = goster && bannerYuklendi
            bannerKap?.visibility = if (gorunur) android.view.View.VISIBLE else android.view.View.GONE
            if (goster) bannerView?.resume() else bannerView?.pause()
            val h = if (gorunur) (bannerView?.adSize?.height ?: 0) else 0
            webView.evaluateJavascript("window.bannerYukseklik&&bannerYukseklik($h)", null)
        }
    }

    private fun bannerKur() {
        try {
            val kap = android.widget.FrameLayout(this)
            kap.setBackgroundColor(0xFF0B0C10.toInt())
            kok.addView(kap, android.widget.FrameLayout.LayoutParams(
                android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
                android.widget.FrameLayout.LayoutParams.WRAP_CONTENT, android.view.Gravity.BOTTOM))
            val av = AdView(this)
            av.adUnitId = BANNER_BIRIMI
            val dm = resources.displayMetrics
            val genislikDp = ((if (kok.width > 0) kok.width - kok.paddingLeft - kok.paddingRight else dm.widthPixels) / dm.density).toInt()
            av.setAdSize(AdSize.getCurrentOrientationAnchoredAdaptiveBannerAdSize(this, genislikDp))
            kap.addView(av, android.widget.FrameLayout.LayoutParams(
                android.widget.FrameLayout.LayoutParams.WRAP_CONTENT,
                android.widget.FrameLayout.LayoutParams.WRAP_CONTENT, android.view.Gravity.CENTER_HORIZONTAL))
            av.adListener = object : AdListener() {
                override fun onAdFailedToLoad(e: LoadAdError) { hataKaydet("Banner yuklenemedi: " + e.code + " " + e.message) }
                override fun onAdLoaded() { if (!bannerYuklendi) { bannerYuklendi = true; bannerUygula() } }
            }
            av.loadAd(AdRequest.Builder().build())
            bannerKap = kap; bannerView = av
        } catch (t: Throwable) { hataKaydet("Banner kurulamadi: " + (t.message ?: t.toString())) }
    }
    /* KARE REKLAM (9 Aralik 2026): mac izleme ekraninda tahtanin altindaki bosluga 300x250 orta dikdortgen.
       Yeri oyun kodu verir (CSS piksel = dp); banner birimiyle yuklenir. */
    private var kareView: AdView? = null
    @Volatile private var kareYuklendi = false
    private var kareIstek = false
    private var kareX = 0f
    private var kareY = 0f
    private fun kareUygula() {
        runOnUiThread {
            if (webViewYok) return@runOnUiThread
            val goster = kareIstek && !premiumVar && reklamSdkHazir
            if (goster && kareView == null) {
                try {
                    val av = AdView(this)
                    av.adUnitId = BANNER_BIRIMI
                    av.setAdSize(AdSize.MEDIUM_RECTANGLE)
                    av.adListener = object : AdListener() {
                        override fun onAdFailedToLoad(e: LoadAdError) { hataKaydet("Kare reklam yuklenemedi: " + e.code + " " + e.message) }
                        override fun onAdLoaded() { if (!kareYuklendi) { kareYuklendi = true; kareUygula() } }
                    }
                    kok.addView(av, android.widget.FrameLayout.LayoutParams(
                        android.widget.FrameLayout.LayoutParams.WRAP_CONTENT,
                        android.widget.FrameLayout.LayoutParams.WRAP_CONTENT))
                    av.loadAd(AdRequest.Builder().build())
                    kareView = av
                } catch (t: Throwable) { hataKaydet("Kare reklam kurulamadi: " + (t.message ?: t.toString())) }
            }
            val av = kareView ?: return@runOnUiThread
            val d = resources.displayMetrics.density
            val lp = av.layoutParams as android.widget.FrameLayout.LayoutParams
            lp.gravity = android.view.Gravity.TOP or android.view.Gravity.START
            lp.leftMargin = (webView.left - kok.paddingLeft + kareX * d).toInt()
            lp.topMargin = (webView.top + kareY * d).toInt()
            av.layoutParams = lp
            val gorunur = goster && kareYuklendi
            av.visibility = if (gorunur) android.view.View.VISIBLE else android.view.View.GONE
            if (goster) av.resume() else av.pause()
            if (gorunur) av.bringToFront()
        }
    }
    private var reklamDeneme = 0
    private var reklamSonHata = "-"
    private var reklamSdkHazir = false

    // ---- DOSYA SECICI (avatar fotografi) ----
    private var dosyaSecimCallback: ValueCallback<Array<Uri>>? = null

    // Zamanlayici: webView.postDelayed KULLANMA — webView 'lateinit' ve reklam
    // yuklemesi ondan once tetiklenebiliyor (cokme riski).
    private val anaKuyruk = android.os.Handler(android.os.Looper.getMainLooper())

    // ===================== SESLI OYNAMA (konusma tanima) =====================
    // WebView'de webkitSpeechRecognition YOK (Chromium bug 487255, hala acik).
    // Bu yuzden tanima yerli SpeechRecognizer ile yapilir ve JS'e koprulenir.
    private var tanici: SpeechRecognizer? = null
    private var dinliyor = false
    private var sesSonHata = "-"
    private var sesIzinBekliyor = false
    private var sonRmsGonderim = 0L
    private var sesOturum = 0                 // kacinci dinleme oturumu
    private var sonDil = "tr-TR"
    private var taniciYenilensin = false      // bir sonraki dinlemede sifirdan kur
    /* KESINTISIZ OTURUM (eller serbest). Eski yontem her ~5 sn'de oturumu kapatip
       yeniden aciyordu (telefonda olculdu: dakikada 11 oturum, aralarda ~0.7 sn
       sagir bosluk, cogu cihazda her acilista bip). Android 13+ "segmented
       session" ile tek oturum dakikalarca acik kalir, her sozce ayri sonuc verir. */
    private var surekliOturum = false
    private var surekliSure = 180000L
    private var taniciCihazda = false   // mevcut tanici cihaz ustu mu
    /* Eller serbest dongusu ANDROID tarafinda: oturum sessizlikle bitince JS'e
       gitmeden ~50 ms'de yeniden acilir (JS uzerinden ~0.7 sn bosluk oluyordu).
       surekliAktif: dongu acik; iptal() / TTS konusmasi / sure dolumu kapatir. */
    private var surekliAktif = false
    private var surekliBekleyen = false
    /* DINLEME ISTEGI (4 Ekim 2026): JS dinle()/dinleSurekli() ile acar, iptal()/onPause kapatir.
       ESKI HATA: iptal() taniciyi kapatinca Android ERROR_CLIENT donduruyor, onError bunu "bozuk ornek"
       sanip 420 ms sonra KENDILIGINDEN yeniden aciyordu; onReadyForSpeech tekrar sayacini sifirladigi
       icin dongu hic bitmiyordu: mikrofon kapali, oyundan cikilmis olsa bile ~0.8 sn'de bir acilis bipi.
       Ertelenmis tum yeniden baslatmalar once bu bayraga bakar. */
    private var dinlemeIstegi = false
    private var surekliBaslangic = 0L
    /* Google tanima servisi her oturum acilisinda "open", bos oturum sonunda
       "failure" bipi calar (USAGE_NOTIFICATION_EVENT; logcat'te goruldu). Eller
       serbestte bu ~10 sn'de bir bip demek. Dongu acikken bildirim kanali susturulur,
       dongu bitince / arka plana gecince geri acilir. Cokme olursa bir sonraki
       acilista acilir (tercihte iz tutulur). */
    private var bildirimSusturuldu = false
    private val bildirimAcIsi = Runnable { bildirimSesiAc() }

    private fun bildirimSesiKapat() {
        anaKuyruk.removeCallbacks(bildirimAcIsi)
        if (bildirimSusturuldu) return
        try {
            val am = getSystemService(AUDIO_SERVICE) as android.media.AudioManager
            if (am.isStreamMute(android.media.AudioManager.STREAM_NOTIFICATION)) return
            am.adjustStreamVolume(android.media.AudioManager.STREAM_NOTIFICATION,
                                  android.media.AudioManager.ADJUST_MUTE, 0)
            bildirimSusturuldu = true
            getSharedPreferences("ses", MODE_PRIVATE).edit().putBoolean("bildirimSustu", true).apply()
        } catch (t: Throwable) { /* izin yok (Rahatsiz Etmeyin vb.): bip kalir */ }
    }
    private fun bildirimSesiAc() {
        anaKuyruk.removeCallbacks(bildirimAcIsi)
        if (!bildirimSusturuldu &&
            !getSharedPreferences("ses", MODE_PRIVATE).getBoolean("bildirimSustu", false)) return
        try {
            val am = getSystemService(AUDIO_SERVICE) as android.media.AudioManager
            am.adjustStreamVolume(android.media.AudioManager.STREAM_NOTIFICATION,
                                  android.media.AudioManager.ADJUST_UNMUTE, 0)
        } catch (t: Throwable) {}
        bildirimSusturuldu = false
        getSharedPreferences("ses", MODE_PRIVATE).edit().putBoolean("bildirimSustu", false).apply()
    }
    /** Son "failure" bipi de susturulsun diye kisa gecikmeyle ac. */
    private fun bildirimSesiBirazSonraAc() {
        anaKuyruk.removeCallbacks(bildirimAcIsi)
        anaKuyruk.postDelayed(bildirimAcIsi, 700L)
    }
    private var cihazdaKullanilamaz = false  // cihaz ustu dil hatasi verdi: cevrimici yola don
    private var sonBaslatma = 0L
    private var hazirBekcisi: Runnable? = null
    private var otoTekrar = 0                 // ERROR_CLIENT sonrasi tek seferlik otomatik tekrar
    private var sesCevrimdisiTercih = false   // JS'ten ayarlanir: offline tanima dene
    private val SES_IZIN_KODU = 2101
    private val KAMERA_IZIN_KODU = 2102
    private var kameraIstek: android.webkit.PermissionRequest? = null
    private var kameraIstenen: Array<String> = arrayOf()
    private var reklamYuklemeSuruyor = false
    /* Reklam yeniden denemesi AYRI bir Runnable ile kuyruga atilir.
       ESKI HATA: reklamiTazele() anaKuyruk.removeCallbacksAndMessages(null)
       ile kuyruktaki HER SEYI siliyordu — sesli oynamanin zaman asimi bekcisi
       ve tekrar denemesi de dahil. Artik yalnizca bu Runnable silinir. */
    private val reklamTekrarIsi = Runnable { reklamYukle() }

    /* ESKI DAVRANIS VE HATASI:
       Yukleme 3 kez denenip PES EDIYORDU (4+8+12 sn icinde biter). AdMob'un
       "Unable to obtain a JavascriptEngine" (kod 0) hatasi cogu zaman GECICIDIR:
       SDK kendi WebView'ini olusturamaz, birkac saniye sonra olusturabilir.
       Uc deneme de acilisin ilk 25 saniyesine sikistigi icin hepsi ayni gecici
       duruma denk geliyor, sonra reklam BIR DAHA HIC denenmiyordu. Kullanici
       kilide bastiginda 'odulluReklam' null oldugu icin aninda hata aliyordu.
       YENI: 6 deneme, ustel bekleme (3s'ten 60s'ye), uygulama one gelince
       sayac sifirlanir, ayrica kilide basildiginda taze bir deneme yapilir. */
    private fun reklamYukle() {
        if (reklamYuklemeSuruyor || odulluReklam != null) return
        reklamYuklemeSuruyor = true
        RewardedAd.load(this, REKLAM_BIRIMI, AdRequest.Builder().build(),
            object : RewardedAdLoadCallback() {
                override fun onAdLoaded(ad: RewardedAd) {
                    odulluReklam = ad; reklamDeneme = 0
                    reklamYuklemeSuruyor = false
                    reklamSonHata = "-"
                }
                override fun onAdFailedToLoad(e: LoadAdError) {
                    odulluReklam = null
                    reklamYuklemeSuruyor = false
                    reklamSonHata = "kod " + e.code + ": " + e.message
                    if (reklamDeneme < 6) {
                        reklamDeneme++
                        // 3s, 6s, 12s, 24s, 48s, 60s
                        val bekle = minOf(60_000L, 3_000L * (1 shl (reklamDeneme - 1)))
                        anaKuyruk.removeCallbacks(reklamTekrarIsi)
                        anaKuyruk.postDelayed(reklamTekrarIsi, bekle)
                    }
                    hataKaydet("Reklam yuklenemedi: " + e.code + " " + e.message)
                }
            })
    }

    private var sdkBaslatildi = false
    private var baslatmaDurumu = "(henuz baslatilmadi)"
    /* Reklam SDK'sini baslatir. Yalnizca bir kez calisir. */
    private fun reklamSdkBaslat() {
        if (sdkBaslatildi) return
        // Onay (UMP) sonucu gelmeden veya reklam izni yokken SDK baslatilmaz.
        if (!this::onayBilgisi.isInitialized || !onayBilgisi.canRequestAds()) return
        sdkBaslatildi = true
        try {
            MobileAds.initialize(this) { durum ->
                reklamSdkHazir = true
                bannerUygula()
                kareUygula()
                /* KRITIK TANI: initialize'in "bitti" demesi, reklam motorunun
                   HAZIR oldugu anlamina GELMEZ. Gercek durum adaptor haritasinda.
                   Play Services tarafindaki dinamik modul yuklenemediyse adaptor
                   NOT_READY kalir ve aciklamasi sebebi yazar. */
                try {
                    val sb = StringBuilder()
                    for ((ad, d) in durum.adapterStatusMap) {
                        sb.append(ad.substringAfterLast('.')).append(": ")
                            .append(d.initializationState.name)
                        if (d.description.isNotEmpty()) sb.append(" — ").append(d.description)
                        sb.append("\n")
                    }
                    baslatmaDurumu = sb.toString().trim().ifEmpty { "(adaptor yok)" }
                } catch (t: Throwable) { baslatmaDurumu = "okunamadi: " + (t.message ?: "?") }
                anaKuyruk.removeCallbacks(reklamTekrarIsi)
                anaKuyruk.postDelayed(reklamTekrarIsi, 1000L)
            }
        } catch (t: Throwable) {
            sdkBaslatildi = false
            hataKaydet("Reklam SDK baslatilamadi: " + (t.message ?: t.toString()))
        }
    }

    // ---- REKLAM ONAYI (UMP) ----
    /* Google, AEA/Ingiltere/Isvicre kullanicilari icin sertifikali bir onay
       penceresi istiyor. AdMob panelinde "Privacy & messaging" altinda GDPR
       mesaji olusturulmadiysa form hic gosterilmez ve reklamlar normal calisir. */
    private lateinit var onayBilgisi: ConsentInformation
    private var onayIstendi = false
    private fun reklamOnayiAl() {
        if (onayIstendi) return
        onayIstendi = true
        try {
            onayBilgisi = UserMessagingPlatform.getConsentInformation(this)
            val parametreler = ConsentRequestParameters.Builder().build()
            onayBilgisi.requestConsentInfoUpdate(this, parametreler, {
                UserMessagingPlatform.loadAndShowConsentFormIfRequired(this) { hata ->
                    if (hata != null) hataKaydet("Onay formu: " + hata.errorCode + " " + hata.message)
                    reklamSdkBaslat()
                }
            }, { hata ->
                hataKaydet("Onay bilgisi alinamadi: " + hata.errorCode + " " + hata.message)
                reklamSdkBaslat()   // onceki oturumdan izin varsa yine calisir
            })
            // Onceki oturumda onay alindiysa beklemeden basla
            reklamSdkBaslat()
        } catch (t: Throwable) {
            hataKaydet("UMP istisnasi: " + (t.message ?: t.toString()))
        }
    }

    /* Kullanici kilide bastiginda cagrilir: sayaci sifirlayip HEMEN dener. */
    private fun reklamiTazele() {
        reklamDeneme = 0
        anaKuyruk.removeCallbacks(reklamTekrarIsi)
        if (!reklamSdkHazir) { reklamSdkBaslat(); return }
        reklamYukle()
    }

    // Hatalari gelistirici paneline (localStorage c64_hatalar) yazar
    private fun hataKaydet(mesaj: String) {
        val m = mesaj.replace("'", " ").replace("\"", " ").replace("\n", " ")
        // GUVENLIK: webView 'lateinit'. TTS baslatma geri cagrisi WebView
        // olusturulmadan once tetiklenirse burasi COKERDI. Ayrica onDestroy
        // sonrasi cagri da cokme uretir. Iki durum da korunuyor.
        if (webViewYok || !this::webView.isInitialized) return
        runOnUiThread {
            if (webViewYok || !this::webView.isInitialized) return@runOnUiThread
            try {
                webView.evaluateJavascript(
                    "try{var l=JSON.parse(localStorage.getItem('c64_hatalar')||'[]');" +
                            "l.unshift('" + m + "');" +
                            "localStorage.setItem('c64_hatalar',JSON.stringify(l.slice(0,5)));}catch(x){}", null)
            } catch (t: Throwable) {}
        }
    }

    // ---- TTS SES SECIMI (cinsiyete gore AYRI) ----
    // ONCEKI HATA: tek bir ses secilip hem kadin hem erkek icin kullaniliyor,
    // sadece perde degistiriliyordu. Bu yuzden "erkek" secilince de kadin
    // konusuyordu (sadece tonu farkliydi) ve perde oynamasi sesi bozuyordu.
    // Android ses adlari cinsiyet tasir: "tr-tr-x-ama#female_1-local" gibi.
    private var sesKadin: android.speech.tts.Voice? = null
    private var sesErkek: android.speech.tts.Voice? = null
    private var sesTara = false
    private var sesFarkiPerdeyle = false   // cihazda tek ses varsa perdeyle ayir
    private var sonKullanilan = "(henuz konusulmadi)"
    private var sesRapor = ""

    // Kullanicinin elle sabitledigi sesler (gelistirici panelinden secilir)
    private var elleKadin: String? = null
    private var elleErkek: String? = null

    /* GOOGLE TURKCE SES KODLARI — OLCULMUS ESLEME
       Cihaz raporundan gelen kodlar: ama, cfs, efu, mfm, tmc
       Ortadaki harf cinsiyeti veriyor:  ...f... = kadin,  ...m... = erkek
         cfs -> kadin   mfm -> kadin(!)  efu -> kadin
         ama -> erkek   tmc -> erkek
       ESKI HATA: kod SON harfine bakiliyordu ("m ile biterse erkek"), bu yuzden
       'mfm' erkek sanildi ama gercekte kadin sesi. Kullanici erkek secince
       yine kadin duyuyordu. Artik ACIK TABLO kullaniliyor. */
    private val TR_ERKEK = setOf("ama", "tmc")
    private val TR_KADIN = setOf("cfs", "efu", "mfm")

    private fun sesleriTara() {
        if (sesTara) return
        try {
            val hepsi = tts?.voices?.filter { it.locale.language == "tr" } ?: emptyList()
            // BOS TARAMAYI ONBELLEGE ALMA: TTS hazir olsa bile voices listesi
            // ilk anlarda bos gelebiliyor. Eskiden bu bos sonuc kalici olarak
            // saklaniyor ve ses secimi BIR DAHA ASLA calismiyordu.
            if (hepsi.isEmpty()) return
            sesTara = true
            // Google TR ses kodlari: "tr-tr-x-cfs-local" gibi. Isimde
            // "female/male" YOKTUR ama 4 harfli kodun SON harfi cinsiyeti verir:
            //   ...s / ...f  -> kadin      ...m / ...d -> erkek
            fun kod(v: android.speech.tts.Voice): String {
                val m = Regex("-x-([a-z]{3,4})").find(v.name.lowercase())
                return m?.groupValues?.getOrNull(1) ?: ""
            }
            fun kadinMi(v: android.speech.tts.Voice): Boolean {
                val n = v.name.lowercase()
                if (n.contains("female") || n.contains("#f") || n.contains("-f-")) return true
                val k = kod(v)
                if (k in TR_KADIN) return true          // olculmus tablo once
                if (k in TR_ERKEK) return false
                return k.length == 3 && k[1] == 'f'     // genel kural: orta harf f
            }
            fun erkekMi(v: android.speech.tts.Voice): Boolean {
                val n = v.name.lowercase()
                if (n.contains("male") && !n.contains("female")) return true
                if (n.contains("#m") || n.contains("-m-")) return true
                val k = kod(v)
                if (k in TR_ERKEK) return true
                if (k in TR_KADIN) return false
                return k.length == 3 && k[1] == 'm'     // genel kural: orta harf m
            }
            // Gomulu (offline) sesler once: guvenilir ve gecikmesiz
            val gomulu = hepsi.filter { !it.isNetworkConnectionRequired }
            val agli   = hepsi.filter { it.isNetworkConnectionRequired }

            sesKadin = gomulu.filter { kadinMi(it) }.maxByOrNull { it.quality }
                    ?: agli.filter { kadinMi(it) }.maxByOrNull { it.quality }
            sesErkek = gomulu.filter { erkekMi(it) }.maxByOrNull { it.quality }
                    ?: agli.filter { erkekMi(it) }.maxByOrNull { it.quality }

            // SORUN: Turkce TTS seslerinin cogunda cinsiyet etiketi YOKTUR
            // (ornek: "tr-tr-x-ama-local"). O zaman iki secim de ayni sese
            // dusuyor ve degistirmek hicbir sey yapmiyordu.
            // COZUM: etiketsiz sesleri kaliteye gore sirala, iki secime
            // FARKLI sesler ata. Boylece secim her zaman duyulur bir fark yaratir.
            val sirali = (gomulu + agli).sortedByDescending { it.quality }
            if (sesKadin == null || sesErkek == null) {
                val kullanilan = mutableSetOf<String>()
                sesKadin?.let { kullanilan.add(it.name) }
                sesErkek?.let { kullanilan.add(it.name) }
                val bosta = sirali.filter { it.name !in kullanilan }
                if (sesKadin == null) { sesKadin = bosta.firstOrNull() ?: sirali.firstOrNull() }
                if (sesErkek == null) {
                    sesErkek = bosta.firstOrNull { it.name != sesKadin?.name }
                              ?: sirali.firstOrNull { it.name != sesKadin?.name }
                              ?: sirali.firstOrNull()
                }
            }
            // Iki secim ayni sese dustuyse: erkege LISTEDEKI BASKA bir sesi ver
            if (sesKadin != null && sesErkek != null && sesKadin?.name == sesErkek?.name) {
                val alternatif = sirali.firstOrNull { it.name != sesKadin?.name }
                if (alternatif != null) sesErkek = alternatif
                else sesFarkiPerdeyle = true   // gercekten tek ses var: perdeyle ayir
            }

            val sb = StringBuilder()
            sb.append("Turkce ses sayisi: ").append(hepsi.size).append("\n")
            hepsi.take(12).forEach {
                sb.append("  ").append(it.name)
                    .append(" q=").append(it.quality)
                    .append(if (kadinMi(it)) " [K]" else if (erkekMi(it)) " [E]" else " [?]")
                    .append(if (it.isNetworkConnectionRequired) " [ag]" else " [gomulu]")
                    .append("\n")
            }
            sb.append("SECILEN kadin: ").append(sesKadin?.name ?: "-").append("\n")
            sb.append("SECILEN erkek: ").append(sesErkek?.name ?: "-").append("\n")
            sb.append("Ayni ses mi: ").append(
                if (sesKadin?.name == sesErkek?.name) "EVET (perdeyle ayrilacak)" else "HAYIR")
            sesRapor = sb.toString()
        } catch (t: Throwable) {
            sesRapor = "Ses taramasi basarisiz: " + (t.message ?: "?")
        }
    }
    private fun turkceSes(kadin: Boolean): android.speech.tts.Voice? {
        sesleriTara()
        // Kullanici gelistirici panelinden bir ses sabitlediyse O kazanir
        val elle = if (kadin) elleKadin else elleErkek
        if (elle != null) {
            val bulunan = tts?.voices?.firstOrNull { it.name == elle }
            if (bulunan != null) return bulunan
        }
        return if (kadin) sesKadin else sesErkek
    }

    private var enKadin: android.speech.tts.Voice? = null
    private var enErkek: android.speech.tts.Voice? = null
    private var enTara = false
    /* INGILIZCE SES CINSIYETI — ACIK TABLO (Turkce'deki ders: bkz. TR_ERKEK).
       Google ses adlarinda "male/female" GECMEZ ("en-us-x-iom-local"); eski kod bu
       kelimeleri aradigi icin hicbir ses eslesmiyor, kadin ve erkek ICIN AYNI ses
       seciliyordu (kullanici: "Ingilizce erkek seste sorun var"). */
    private val EN_ERKEK = setOf("iol", "iom", "tpd", "gbb", "gbd", "rjs", "aub", "aud", "end")
    private val EN_KADIN = setOf("sfg", "iob", "iog", "tpc", "tpf", "gba", "gbc", "gbg",
                                 "afh", "aua", "auc", "ahp", "cxx", "ene")
    private var enAyniSes = false   // telefonda ayri erkek ses yok: perdeyle ayirt edilir

    private fun ingilizceSes(kadin: Boolean): android.speech.tts.Voice? {
        if (!enTara) {
            try {
                val hepsi = tts?.voices?.filter { it.locale.language == "en" } ?: emptyList()
                if (hepsi.isEmpty()) return null       // bos taramayi onbellege alma
                enTara = true
                fun kod(v: android.speech.tts.Voice) =
                    Regex("-x-([a-z]{3})").find(v.name.lowercase())?.groupValues?.getOrNull(1) ?: ""
                fun kadinMi(v: android.speech.tts.Voice): Boolean {
                    val n = v.name.lowercase()
                    return n.contains("female") || n.contains("#f") || kod(v) in EN_KADIN
                }
                fun erkekMi(v: android.speech.tts.Voice): Boolean {
                    val n = v.name.lowercase()
                    return (n.contains("male") && !n.contains("female")) || n.contains("#m") || kod(v) in EN_ERKEK
                }
                // Siralama: once ABD, sonra Ingiltere, sonra digerleri; once gomulu (cevrimdisi)
                fun puan(v: android.speech.tts.Voice): Int {
                    val ulke = v.locale.country.uppercase()
                    val u = when (ulke) { "US" -> 3; "GB" -> 2; else -> 1 }
                    return u * 1000 + (if (v.isNetworkConnectionRequired) 0 else 500) + v.quality
                }
                enKadin = hepsi.filter { kadinMi(it) }.maxByOrNull { puan(it) }
                enErkek = hepsi.filter { erkekMi(it) }.maxByOrNull { puan(it) }
                val enIyi = hepsi.maxByOrNull { puan(it) }
                if (enKadin == null) enKadin = enIyi
                if (enErkek == null) { enErkek = enKadin; enAyniSes = true }
            } catch (t: Throwable) {}
        }
        return if (kadin) enKadin else enErkek
    }

    private fun reklamSonucJs(etiket: String, durum: String) {
        val e = etiket.replace("'", "")
        if (webViewYok || !this::webView.isInitialized) return
        runOnUiThread {
            if (webViewYok) return@runOnUiThread
            webView.evaluateJavascript(
                "if(window.reklamSonucu)window.reklamSonucu('$e','$durum');", null)
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        bildirimSesiAc()   // onceki oturum susturulmus halde coktuyse geri ac

        // Ekrani acik tut. Sistem navigasyon cubugu (alt tuslar) GORUNUR kalsin ki
        // kullanici oyundan cikabilsin; sadece ust durum cubugunu gizle, icerik altina kaymasin.
        // Ekrani acik tutma artik yalniz oyun ekraninda (AndroidEkran.acikTut, JS cagirir).
        // Eskiden tum uygulamada aciktu: menulerde de ekran hic kararmiyordu.
        /* TAM EKRAN — Android 16 (API 36) UYUMU
           Eski systemUiVisibility bayraklari kullanimdan kalkti ve targetSdk 35+
           uygulamalarda ETKISIZ: Android 16'da kenardan-kenara duzen ZORUNLU,
           uygulama sistem cubuklarinin ALTINA cizer. Eski kodla oyun arayuzu
           durum cubugunun ve gezinme cubugunun altinda kalirdi.
           Modern karsiligi WindowInsetsController ile "sürükleyici" tam ekran.
           Web katmani zaten hazir: viewport-fit=cover + CSS safe-area-inset. */
        /* 1.7 (28 Ekim 2026): Play uyarisi "uctan uca icin desteği sonlandirilmis API" — setDecorFitsSystemWindows,
           window.navigationBarColor ve temadaki cubuk renkleri yerine androidx enableEdgeToEdge(). */
        kenardanKenaraUygula()
        /* Kamera deligi (kesik) tarafina da ciz: yatay modda o yanda siyah serit
           kaliyordu. Arayuz CSS env(safe-area-inset-*) ile delikten uzak tutulur.
           Android 11+ ALWAYS (SHORT_EDGES Android 15'te desteği sonlandirildi). */
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.P) {
            window.attributes = window.attributes.apply {
                layoutInDisplayCutoutMode =
                    if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.R)
                        WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
                    else @Suppress("DEPRECATION") WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            }
        }
        WindowInsetsControllerCompat(window, window.decorView).apply {
            hide(WindowInsetsCompat.Type.systemBars())
            systemBarsBehavior =
                WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }

        // Android'in kendi TextToSpeech motoru (WebView TTS calismadigi icin)
        tts = TextToSpeech(this) { status ->
            if (status == TextToSpeech.SUCCESS) {
                // setLanguage SONUCU KONTROL EDILIR. Eskiden edilmiyordu: Turkce
                // ses verisi kurulu degilse motor sessizce basarisiz oluyor ya da
                // Turkce metni yabanci bir sesle anlamsiz okuyordu.
                val sonuc = tts?.setLanguage(Locale("tr", "TR")) ?: TextToSpeech.ERROR
                trDilVar = (sonuc != TextToSpeech.LANG_MISSING_DATA &&
                            sonuc != TextToSpeech.LANG_NOT_SUPPORTED)
                if (!trDilVar) {
                    // Turkce yoksa cihaz varsayilanina don; JS tarafi durumu okuyabilsin
                    try { tts?.language = Locale.getDefault() } catch (t: Throwable) {}
                    hataKaydet("TTS: Turkce ses verisi kurulu degil (kod $sonuc)")
                }
                tts?.setOnUtteranceProgressListener(object : android.speech.tts.UtteranceProgressListener() {
                    override fun onStart(id: String?) {}
                    override fun onError(id: String?) { konusmaBitti(id ?: "") }
                    override fun onDone(id: String?) { konusmaBitti(id ?: "") }
                    // stop()/QUEUE_FLUSH sirasinda onDone-onError gelmeyebilir;
                    // zincir kilitlenmesin diye onStop da bildirilir. Kimlik
                    // gonderildigi icin kesilen eski konusma yenisini bozmaz.
                    override fun onStop(id: String?, interrupted: Boolean) { konusmaBitti(id ?: "") }
                })
                ttsHazir = true
            } else {
                ttsHazir = false
                hataKaydet("TTS baslatilamadi (status $status)")
            }
        }

        // Yalniz debug derlemede: chrome://inspect ile cihazda olcum/hata ayiklama.
        if (BuildConfig.DEBUG) WebView.setWebContentsDebuggingEnabled(true)
        webView = WebView(this)
        kok = android.widget.FrameLayout(this)
        kok.setBackgroundColor(gezinmeRenk)
        kok.addView(webView, android.widget.FrameLayout.LayoutParams(
            android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
            android.widget.FrameLayout.LayoutParams.MATCH_PARENT))
        setContentView(kok)
        // Gizli cubuk 0 inset verir; kaydirinca gecici cikan cubuk da inset dagitmaz
        // (ustune biner), yani bu bosluk yalniz cubuk kalici gorunurken olusur.
        ViewCompat.setOnApplyWindowInsetsListener(kok) { v, ins ->
            val n = ins.getInsets(WindowInsetsCompat.Type.navigationBars())
            v.setPadding(n.left, 0, n.right, n.bottom)
            /* 23 Kasım 2026: gezinme çubuğu payı kapsayıcıda verildi; WebView'e de iletilince CSS
               env(safe-area-inset-bottom) aynı payı ikinci kez ekliyordu (incelemede altta boş şerit). */
            WindowInsetsCompat.Builder(ins)
                .setInsets(WindowInsetsCompat.Type.navigationBars(), androidx.core.graphics.Insets.NONE)
                .build()
        }
        gezinmeUygula()
        isiDinle()

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            allowFileAccess = false
            cacheMode = WebSettings.LOAD_DEFAULT
            mediaPlaybackRequiresUserGesture = false
            useWideViewPort = true
            textZoom = 100   // sistemin yazi boyutu ayari oyun arayuzunu bozmasin
            loadWithOverviewMode = true
        }

        // Reklam SDK'sini baslat ve ilk reklami onceden yukle
        // SDK ana is parcaciginda baslatilir (Looper'siz arka plan
        // is parcacigi "JavaScript engine" hatasini tetikleyebiliyor).
        // Ilk reklam yuklemesi SDK gercekten hazir olunca yapilir.
        /* REKLAM SDK'SI ARTIK BURADA BASLATILMIYOR — sayfa yuklendikten sonra.
           HIPOTEZ: "Unable to obtain a JavascriptEngine" (kod 0) hatasi, Ads
           SDK'sinin KENDI WebView'ini olusturamamasidir. Bu uygulama acilista
           1,1 MB HTML + 7 MB Stockfish wasm yukluyor; WebView isleyicisi o anda
           doygun. SDK ayni anda ikinci bir WebView kurmaya calisinca basarisiz
           oluyor ve uc denemenin ucu de bu pencereye denk geliyordu.
           Baslatma onPageFinished + 2 sn'ye tasindi. Bkz. reklamSdkBaslat(). */

        // Reklam & Premium koprusu: JS tarafindaki premiumKapi buraya baglanir
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun reklamGoster(etiket: String) {
                runOnUiThread {
                    // TAMAMI try/catch icinde: burada firlatilan hicbir hata JS'e ulasmaz,
                    // yakalamazsak JS tarafi sonsuza kadar bekler ve pencere acik kalir.
                    try {
                        val ad = odulluReklam
                        if (ad == null) {
                            // Reklam hazir degil: kullaniciyi bekletme, hakki ver.
                            // Ayrica sayaci sifirlayip TAZE bir yukleme baslat ki
                            // bir sonraki denemede reklam hazir olsun.
                            reklamSonucJs(etiket, "hata")
                            reklamiTazele()
                            return@runOnUiThread
                        }
                        var odulVerildi = false
                        ad.fullScreenContentCallback = object : FullScreenContentCallback() {
                            override fun onAdDismissedFullScreenContent() {
                                odulluReklam = null; reklamYukle()
                                reklamSonucJs(etiket, if (odulVerildi) "ok" else "iptal")
                            }
                            override fun onAdFailedToShowFullScreenContent(e: AdError) {
                                odulluReklam = null; reklamYukle()
                                hataKaydet("Reklam gosterilemedi: " + e.code + " " + e.message)
                                reklamSonucJs(etiket, "hata")
                            }
                        }
                        ad.show(this@MainActivity) { odulVerildi = true }
                    } catch (t: Throwable) {
                        odulluReklam = null
                        hataKaydet("Reklam istisnasi: " + (t.message ?: t.toString()))
                        reklamSonucJs(etiket, "hata")
                        try { reklamYukle() } catch (x: Throwable) {}
                    }
                }
            }
            /* Reklam gizlilik secenekleri: AEA kullanicilari onaylarini
               sonradan degistirebilmeli (Google sarti). JS profil ekraninda
               bu dugmeyi yalnizca gerekliyse gosterir. */
            @JavascriptInterface
            fun gizlilikSecenekleriGerekli(): Boolean = try {
                this@MainActivity::onayBilgisi.isInitialized &&
                    onayBilgisi.privacyOptionsRequirementStatus ==
                    ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED
            } catch (t: Throwable) { false }
            @JavascriptInterface
            fun gizlilikSecenekleriAc() {
                runOnUiThread {
                    try {
                        UserMessagingPlatform.showPrivacyOptionsForm(this@MainActivity) { hata ->
                            if (hata != null) hataKaydet("Gizlilik formu: " + hata.message)
                        }
                    } catch (t: Throwable) { hataKaydet("Gizlilik formu istisnasi: " + (t.message ?: "?")) }
                }
            }
            @JavascriptInterface
            fun bannerGoster(goster: Boolean) { bannerIstek = goster; bannerUygula() }
            @JavascriptInterface
            fun kareReklam(goster: Boolean, x: Float, y: Float) { kareIstek = goster; kareX = x; kareY = y; kareUygula() }
            @JavascriptInterface
            fun premiumMu(): String = if (premiumVar) "1" else "0"
            /* Google Play'den gelen yerel fiyat ("₺XX,XX"); urun henuz yuklenmediyse bos */
            @JavascriptInterface
            fun premiumFiyat(): String = premiumUrun?.oneTimePurchaseOfferDetails?.formattedPrice ?: ""
            @JavascriptInterface
            fun satinAlBaslat() {
                runOnUiThread { satinAlmaBaslat() }
            }
        }, "AndroidKopru")

        // JS'ten Android TTS'e kopru: window.AndroidTTS.konus(...)
        webView.addJavascriptInterface(object {
            // Eski 3 parametreli cagri hala desteklenir (geriye donuk uyum)
            @JavascriptInterface
            fun konus(metin: String, dil: String, kadin: Boolean) {
                konus(metin, dil, kadin, "")
            }
            @JavascriptInterface
            fun konus(metin: String, dil: String, kadin: Boolean, id: String) {
                // ESKI HATA: motor hazir degilse sessizce return ediliyordu ve
                // JS'e HIC "bitti" haberi gitmiyordu -> otomatik anlatim zinciri
                // sonsuza kadar bekliyordu. Artik her durumda haber verilir.
                if (!ttsHazir) { konusmaBitti(id); return }
                runOnUiThread {
                    if (surekliAktif || (surekliOturum && dinliyor)) {
                        dinliyor = false
                        surekliOturum = false
                        surekliAktif = false
                        surekliBekleyen = false
                        taniciYenilensin = true
                        try { tanici?.cancel() } catch (t: Throwable) {}
                        jsSes("if(window.sesDurum)window.sesDurum('duraklatildi');")
                    }
                    val tr = !dil.startsWith("en")
                    if (tr) {
                        // Cinsiyete gore GERCEKTEN farkli ses sec
                        val ses = turkceSes(kadin)
                        sonKullanilan = (if (kadin) "KADIN -> " else "ERKEK -> ") +
                                        (ses?.name ?: "(varsayilan)")
                        if (ses != null) tts?.voice = ses
                        else tts?.language = Locale("tr", "TR")
                        // Farkli sesler bulunduysa perde OYNATILMAZ (dogal kalir).
                        // Cihazda tek ses varsa mecburen perdeyle ayirt edilir.
                        tts?.setPitch(if (sesFarkiPerdeyle && !kadin) 0.86f else 1.0f)
                        tts?.setSpeechRate(0.95f)
                    } else {
                        val enSes = ingilizceSes(kadin)
                        if (enSes != null) tts?.voice = enSes
                        else tts?.language = Locale.ENGLISH
                        // Ayri erkek ses yoksa erkegi perdeyle ayir (Turkce ile ayni yaklasim)
                        tts?.setPitch(if (enAyniSes && !kadin) 0.86f else 1.0f)
                        tts?.setSpeechRate(0.98f)
                    }
                    // speak() DONUS DEGERI KONTROL EDILIR: hata donerse
                    // onDone/onError hic gelmez ve zincir kilitlenirdi.
                    // utteranceId = JS'in gonderdigi nesil numarasi; boylece
                    // kesilen eski konusmanin haberi yenisiyle karistirilmaz.
                    val utId = if (id.isEmpty()) "chess64" else id
                    val r = tts?.speak(metin, TextToSpeech.QUEUE_FLUSH, null, utId)
                        ?: TextToSpeech.ERROR
                    if (r != TextToSpeech.SUCCESS) {
                        hataKaydet("TTS speak basarisiz (kod $r)")
                        konusmaBitti(id)
                    }
                }
            }
            @JavascriptInterface
            fun sustur() {
                runOnUiThread { try { tts?.stop() } catch (t: Throwable) {} }
            }
            @JavascriptInterface
            fun hazirMi(): Boolean = ttsHazir
            // JS tarafi Turkce ses verisinin varligini sorabilsin
            @JavascriptInterface
            fun turkceVarMi(): Boolean = trDilVar
            /* 9 Aralik 2026: anlatici sessiz kalinca kullanici cihazin metin okuma ayarina gidebilsin */
            @JavascriptInterface
            fun ayarAc() {
                runOnUiThread {
                    val adaylar = listOf(Intent("com.android.settings.TTS_SETTINGS"),
                        Intent(TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA),
                        Intent(android.provider.Settings.ACTION_SETTINGS))
                    for (i in adaylar) {
                        try { i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(i); break } catch (t: Throwable) {}
                    }
                }
            }
            @JavascriptInterface
            fun sesRaporu(): String { sesleriTara(); return sesRapor + "\nSON KULLANILAN: " + sonKullanilan }

            /* ---- SES SECICI KOPRULERI ----
               Android cinsiyeti bildirmedigi icin tahmin yerine KULLANICI secer:
               liste + onizleme + sabitleme. */
            @JavascriptInterface
            fun sesListesi(): String {
                sesleriTara()
                val hepsi = tts?.voices?.filter { it.locale.language == "tr" }
                    ?.sortedBy { it.name } ?: emptyList()
                val sb = StringBuilder("[")
                var ilk = true
                for (v in hepsi) {
                    if (!ilk) sb.append(",")
                    ilk = false
                    val ad = v.name.replace("\"", "")
                    val rol = when (v.name) {
                        elleErkek -> "erkek*"
                        elleKadin -> "kadin*"
                        sesErkek?.name -> "erkek"
                        sesKadin?.name -> "kadin"
                        else -> ""
                    }
                    sb.append("{\"ad\":\"").append(ad).append("\",")
                        .append("\"ag\":").append(v.isNetworkConnectionRequired).append(",")
                        .append("\"rol\":\"").append(rol).append("\"}")
                }
                sb.append("]")
                return sb.toString()
            }

            /* Tani: Ingilizce sesler ve hangisinin kadin/erkek secildigi */
            @JavascriptInterface
            fun enSesler(): String {
                ingilizceSes(true)
                val sb = StringBuilder("kadin=" + (enKadin?.name ?: "-") + " erkek=" + (enErkek?.name ?: "-") +
                        " ayni=" + enAyniSes + "\n")
                tts?.voices?.filter { it.locale.language == "en" }?.sortedBy { it.name }?.forEach {
                    sb.append(it.name).append(if (it.isNetworkConnectionRequired) " (ag)" else "").append("\n")
                }
                return sb.toString()
            }

            /* Belirli bir sesi ANINDA dene (secimi degistirmez) */
            @JavascriptInterface
            fun sesDene(ad: String, metin: String) {
                if (!ttsHazir) return
                runOnUiThread {
                    try {
                        val v = tts?.voices?.firstOrNull { it.name == ad } ?: return@runOnUiThread
                        tts?.voice = v
                        tts?.setPitch(1.0f)
                        tts?.setSpeechRate(0.95f)
                        sonKullanilan = "DENEME -> " + ad
                        tts?.speak(metin, TextToSpeech.QUEUE_FLUSH, null, "deneme")
                    } catch (t: Throwable) { hataKaydet("Ses denemesi: " + (t.message ?: "?")) }
                }
            }

            /* Bir sesi kadin/erkek olarak SABITLE (tahmini ezer) */
            @JavascriptInterface
            fun sesSabitle(ad: String, kadin: Boolean) {
                if (kadin) elleKadin = ad else elleErkek = ad
                sesTara = false          // rapor tazelensin
                sesRapor = ""
                sesleriTara()
            }

            /* Elle sabitlemeleri temizle */
            @JavascriptInterface
            fun sesSabitTemizle() { elleKadin = null; elleErkek = null }
        }, "AndroidTTS")

        // Tani koprusu: gelistirici panelinden reklam durumunu okur
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun durum(): String {
                val sb = StringBuilder()
                sb.append("SDK baslatildi: ").append(if (reklamSdkHazir) "EVET" else "HAYIR").append("\n")
                sb.append("Reklam hazir: ").append(if (odulluReklam != null) "EVET" else "HAYIR").append("\n")
                sb.append("Deneme sayisi: ").append(reklamDeneme).append("\n")
                sb.append("Son hata: ").append(reklamSonHata).append("\n")
                sb.append("Test modu: ").append(if (REKLAM_TEST) "ACIK" else "KAPALI").append("\n")
                sb.append("SDK baslatma cagrildi: ").append(if (sdkBaslatildi) "EVET" else "HAYIR").append("\n")
                try {
                    sb.append("Ads SDK: ").append(MobileAds.getVersion().toString()).append("\n")
                } catch (t: Throwable) { sb.append("Ads SDK: okunamadi\n") }
                sb.append("--- ADAPTOR DURUMU ---\n").append(baslatmaDurumu).append("\n")
                try {
                    val pi = packageManager.getPackageInfo("com.google.android.gms", 0)
                    sb.append("Play Services: ").append(pi.versionName).append("\n")
                } catch (t: Throwable) { sb.append("Play Services: YOK/okunamadi\n") }
                try {
                    val wv = android.webkit.WebView.getCurrentWebViewPackage()
                    sb.append("WebView saglayici: ")
                        .append(wv?.packageName ?: "YOK")
                        .append(" ").append(wv?.versionName ?: "").append("\n")
                } catch (t: Throwable) { sb.append("WebView saglayici: okunamadi\n") }
                try {
                    val cm = getSystemService(android.content.Context.CONNECTIVITY_SERVICE)
                            as android.net.ConnectivityManager
                    val ag = cm.activeNetwork
                    sb.append("Internet: ").append(if (ag != null) "VAR" else "YOK").append("\n")
                } catch (t: Throwable) { sb.append("Internet: bilinmiyor\n") }
                try {
                    val pi = packageManager.getPackageInfo("com.google.android.webview", 0)
                    sb.append("WebView surumu: ").append(pi.versionName)
                } catch (t: Throwable) {
                    try {
                        val pi2 = packageManager.getPackageInfo("com.android.webview", 0)
                        sb.append("WebView surumu: ").append(pi2.versionName)
                    } catch (x: Throwable) { sb.append("WebView surumu: okunamadi") }
                }
                return sb.toString()
            }
            @JavascriptInterface
            fun yenidenDene() {
                reklamDeneme = 0
                reklamSonHata = "-"
                runOnUiThread { try { reklamYukle() } catch (t: Throwable) {
                    reklamSonHata = "yukleme istisnasi: " + (t.message ?: "?") } }
            }
        }, "AndroidTani")

        // Guvenlik koprusu: oyun ekraninda ekran goruntusu/kayit engelle (FLAG_SECURE)
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun ekranGizle(gizle: Boolean) {
                runOnUiThread {
                    if (gizle) {
                        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
                    } else {
                        window.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
                    }
                }
            }
        }, "AndroidGuvenlik")

        /* Paylasim koprusu (9 Aralik 2026): incelemedeki hamle karti / rozet karti PNG olarak
           telefonun paylas menusune gider. Gorsel onbellege yazilir, FileProvider ile verilir. */
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun gorsel(base64: String, metin: String) {
                try {
                    val veri = android.util.Base64.decode(base64.substringAfter(","), android.util.Base64.DEFAULT)
                    val klasor = java.io.File(cacheDir, "paylas").apply { mkdirs() }
                    klasor.listFiles()?.forEach { it.delete() }
                    val dosya = java.io.File(klasor, "chess64-" + System.currentTimeMillis() + ".png")
                    dosya.writeBytes(veri)
                    val uri = androidx.core.content.FileProvider.getUriForFile(this@MainActivity, "$packageName.paylas", dosya)
                    val niyet = Intent(Intent.ACTION_SEND).apply {
                        type = "image/png"
                        putExtra(Intent.EXTRA_STREAM, uri)
                        if (metin.isNotEmpty()) putExtra(Intent.EXTRA_TEXT, metin)
                        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    }
                    runOnUiThread { startActivity(Intent.createChooser(niyet, null)) }
                } catch (e: Exception) {
                    runOnUiThread { Toast.makeText(this@MainActivity, "Paylaşılamadı", Toast.LENGTH_SHORT).show() }
                }
            }
            /* Mac videosu (17 Aralik 2026): sayfa videoyu (mp4/webm) base64 parcalar halinde yollar,
               parcalar onbellekteki gecici dosyaya eklenir; sonra paylas menusu acilir. */
            @JavascriptInterface
            fun videoParca(base64: String, ilk: Boolean) {
                try {
                    val klasor = java.io.File(cacheDir, "paylas").apply { mkdirs() }
                    val gecici = java.io.File(klasor, "video.tmp")
                    if (ilk) { klasor.listFiles()?.forEach { it.delete() } }
                    java.io.FileOutputStream(gecici, !ilk).use { it.write(android.util.Base64.decode(base64, android.util.Base64.DEFAULT)) }
                } catch (e: Exception) { }
            }
            @JavascriptInterface
            fun videoPaylas(uzanti: String, metin: String) {
                try {
                    val klasor = java.io.File(cacheDir, "paylas")
                    val gecici = java.io.File(klasor, "video.tmp")
                    val uz = if (uzanti == "webm") "webm" else "mp4"
                    val dosya = java.io.File(klasor, "chess64-" + System.currentTimeMillis() + "." + uz)
                    if (!gecici.renameTo(dosya)) throw Exception("tasima")
                    val uri = androidx.core.content.FileProvider.getUriForFile(this@MainActivity, "$packageName.paylas", dosya)
                    val niyet = Intent(Intent.ACTION_SEND).apply {
                        type = "video/" + uz
                        putExtra(Intent.EXTRA_STREAM, uri)
                        if (metin.isNotEmpty()) putExtra(Intent.EXTRA_TEXT, metin)
                        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    }
                    runOnUiThread { startActivity(Intent.createChooser(niyet, null)) }
                } catch (e: Exception) {
                    runOnUiThread { Toast.makeText(this@MainActivity, "Paylaşılamadı", Toast.LENGTH_SHORT).show() }
                }
            }
        }, "AndroidPaylas")

        /* Ekran yonu koprusu. Menuler hep dikey; oyun ekraninda oyuncunun sectigi yon
           (yatay/dikey) kilitlenir, telefonun kendi dondurmesi yok sayilir. Yatayda 180
           derece cevirmeye izin var (telefon ters tutulunca ekran bas asagi kalmasin). */
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun yon(tip: String) {
                runOnUiThread {
                    requestedOrientation = if (tip == "yatay")
                        android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                    else android.content.pm.ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
                }
            }
            /* Menulerde goster, tahtada gizle. renk: altta cubugun arkasinda kalan
               seridin rengi (#rrggbb); acik=true ise tuslar koyu cizilir. */
            @JavascriptInterface
            fun gezinme(goster: Boolean, renk: String, acik: Boolean) {
                runOnUiThread {
                    gezinmeGoster = goster
                    try { gezinmeRenk = android.graphics.Color.parseColor(renk) } catch (t: Throwable) {}
                    gezinmeAcik = acik
                    gezinmeUygula()
                }
            }
            /* YENILEME HIZI (4 Ekim 2026): grafik Yuksek iken ekranin en hizli modunu iste
               (120 Hz ekranda 120, 90'da 90). Kapaliyken sistem varsayilanina birak. */
            @JavascriptInterface
            fun yenileme(maks: Boolean) {
                runOnUiThread { yenilemeUygula(maks) }
            }
            @JavascriptInterface
            fun maksHz(): Float = enYuksekMod()?.refreshRate ?: 60f
            @JavascriptInterface
            fun isi(): Int = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q)
                (getSystemService(POWER_SERVICE) as android.os.PowerManager).currentThermalStatus else 0
            @JavascriptInterface
            fun acikTut(acik: Boolean) {
                runOnUiThread {
                    if (acik) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                    else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                }
            }
        }, "AndroidEkran")

        /* TİTREŞİM (30 Ekim 2026): WebView'in navigator.vibrate'i "türsüz" titreşim gönderiyor; Xiaomi/HyperOS bunu
           "Dokunsal geri bildirim" ayarına bağlıyor, o kapalıyken oyun hiç titremiyordu. Medya türü de denendi: sistem
           "tamamlandı" dedi ama Xiaomi'de hissedilmedi. ALARM türü (Sükun ve Rabbine Dön'deki gibi) her zaman hissediliyor.
           Oyundaki Titreşim anahtarı kapalıysa buraya hiç gelinmez. desen: "[ms, ara, ms, ...]" */
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun titret(desen: String) {
                try {
                    val sureler = desen.trim().removePrefix("[").removeSuffix("]").split(',')
                        .mapNotNull { it.trim().toDoubleOrNull()?.toLong() }.map { it.coerceIn(0L, 5000L) }
                    if (sureler.isEmpty() || sureler.all { it == 0L }) return
                    val titresim: Vibrator = if (Build.VERSION.SDK_INT >= 31)
                        (getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as VibratorManager).defaultVibrator
                    else @Suppress("DEPRECATION") (getSystemService(Context.VIBRATOR_SERVICE) as Vibrator)
                    if (!titresim.hasVibrator()) return
                    // Dalga biçimi: [bekle, titret, ara, titret, ...] — ilk eleman 0 bekleme
                    val zaman = LongArray(sureler.size + 1)
                    for (i in sureler.indices) zaman[i + 1] = sureler[i]
                    val etki = VibrationEffect.createWaveform(zaman, -1)
                    if (Build.VERSION.SDK_INT >= 33) {
                        titresim.vibrate(etki, VibrationAttributes.createForUsage(VibrationAttributes.USAGE_ALARM))
                    } else {
                        @Suppress("DEPRECATION")
                        titresim.vibrate(etki, AudioAttributes.Builder()
                            .setUsage(AudioAttributes.USAGE_ALARM)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build())
                    }
                } catch (t: Throwable) {}
            }
        }, "AndroidTitresim")

        /* GUNCELLEME (20 Aralik 2026): Play'e yeni surum var mi diye sorar; sonuc JS guncellemeSonuc(1|0|-1, kod).
           "Guncelle" dugmesi uygulamanin Play sayfasini acar. */
        webView.addJavascriptInterface(object {
            private fun bildir(d: Int, kod: Int) {
                runOnUiThread { webView.evaluateJavascript("window.guncellemeSonuc&&guncellemeSonuc($d,$kod)", null) }
            }
            @JavascriptInterface
            fun denetle() {
                try {
                    com.google.android.play.core.appupdate.AppUpdateManagerFactory.create(applicationContext).appUpdateInfo
                        .addOnSuccessListener { b ->
                            val d = b.updateAvailability()
                            val v = d == com.google.android.play.core.install.model.UpdateAvailability.UPDATE_AVAILABLE ||
                                d == com.google.android.play.core.install.model.UpdateAvailability.DEVELOPER_TRIGGERED_UPDATE_IN_PROGRESS
                            bildir(if (v) 1 else 0, b.availableVersionCode())
                        }
                        .addOnFailureListener { bildir(-1, 0) }
                } catch (t: Throwable) { bildir(-1, 0) }
            }
            @JavascriptInterface
            fun ac() {
                runOnUiThread {
                    val kimlik = "com.emre.sahdustu"
                    try {
                        startActivity(android.content.Intent(android.content.Intent.ACTION_VIEW,
                            android.net.Uri.parse("market://details?id=$kimlik")).setPackage("com.android.vending"))
                    } catch (t: Throwable) {
                        try {
                            startActivity(android.content.Intent(android.content.Intent.ACTION_VIEW,
                                android.net.Uri.parse("https://play.google.com/store/apps/details?id=$kimlik")))
                        } catch (t2: Throwable) {}
                    }
                }
            }
        }, "AndroidGuncelle")

        // Bildirim koprusu: JS'ten "sira sende" bildirimi goster
        olusturBildirimKanali()
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun goster(baslik: String, govde: String) {
                runOnUiThread { gosterBildirim(baslik, govde) }
            }
            /** Davet reddi gibi davet bildirimleri: oyun isteği sesiyle (ses_davet) */
            @JavascriptInterface
            fun gosterDavet(baslik: String, govde: String) {
                runOnUiThread { gosterBildirim(baslik, govde, DAVET_KANAL) }
            }
            /** Uzak bildirim (Ekim 2026): FCM adresini oyuna ver; oyun Firestore'a yazar.
             *  Izin acilista zaten soruluyor (Android 13+); burada yalniz adres alinir. */
            @JavascriptInterface
            fun uzakIzinIste() { runOnUiThread { uzakJetonGonder() } }
            @JavascriptInterface
            fun uzakJeton() { runOnUiThread { uzakJetonGonder() } }
            /** Bildirim durumu (Ekim 2026): {"izin":bool,"marka":"xiaomi","otoBaslatma":bool}.
             *  otoBaslatma: bu marka "Otomatik baslatma" kapaliyken kapali uygulamaya bildirim engelleyebilir
             *  (ayarin kendisi okunamaz; Xiaomi/Oppo/Vivo/Huawei acik API vermiyor). */
            @JavascriptInterface
            fun durum(): String {
                val izin = try {
                    val nm = androidx.core.app.NotificationManagerCompat.from(this@MainActivity)
                    val kanal = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O)
                        (getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).getNotificationChannel(DAVET_KANAL) else null
                    nm.areNotificationsEnabled() && (kanal == null || kanal.importance != NotificationManager.IMPORTANCE_NONE)
                } catch (t: Throwable) { true }
                val marka = Build.MANUFACTURER.lowercase(Locale.ROOT)
                return "{\"izin\":$izin,\"marka\":\"${marka.replace("\"", "")}\",\"otoBaslatma\":${otoBaslatmaMarkasi(marka)}}"
            }
            /** tur: "bildirim" (uygulamanin bildirim ayarlari) | "otobaslat" (uretici otomatik baslatma sayfasi) */
            @JavascriptInterface
            fun ayarAc(tur: String) { runOnUiThread { bildirimAyariAc(tur) } }
            /** Gunluk hatirlatma (Kasim 2026): o gun oynandiysa 13:00 bildirimi gosterilmez. */
            @JavascriptInterface
            fun oyunOynandi() { Hatirlatici.oynandi(this@MainActivity) }
            @JavascriptInterface
            fun hatirlatmaAyar(acik: Boolean) { Hatirlatici.ayarla(this@MainActivity, acik) }
            @JavascriptInterface
            fun hatirlatmaAcik(): Boolean = Hatirlatici.acikMi(this@MainActivity)
            /** Tarayiciya QR ile giris: Google kod tarayicisi (kamera izni gerekmez); sonuc window.qrTarandi */
            @JavascriptInterface
            fun qrTara() {
                runOnUiThread {
                    val sec = com.google.mlkit.vision.barcode.common.Barcode.FORMAT_QR_CODE
                    val ayar = com.google.mlkit.vision.codescanner.GmsBarcodeScannerOptions.Builder().setBarcodeFormats(sec).build()
                    com.google.mlkit.vision.codescanner.GmsBarcodeScanning.getClient(this@MainActivity, ayar).startScan()
                        .addOnSuccessListener { k ->
                            val m = (k.rawValue ?: "").replace("\\", "").replace("'", "").replace("\n", "")
                            webView.evaluateJavascript("if(window.qrTarandi)window.qrTarandi('$m');", null)
                        }
                }
            }
            /** Yalniz test kopyasinda: hatirlatmayi 13:00'i beklemeden gosterir */
            @JavascriptInterface
            fun hatirlatmaDene() {
                if ((applicationInfo.flags and android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0) Hatirlatici.goster(this@MainActivity)
            }
        }, "AndroidBildirim")

        // ===================== GOOGLE ILE YEREL GIRIS (15 Aralik 2026) =====================
        /* Telefondaki Google hesabi Android'in kendi seciciyle (Credential Manager) secilir; daha once
           girilmis hesapta otomatik secim yapilir. Donen kimlik jetonu JS'e verilir, JS Firebase'e
           signInWithCredential ile girer. Hata/iptalde JS eski yonlendirmeli girise duser.
           Sonuc: window.googleKimlikSonuc({ok, token, hata, otomatik}) */
        webView.addJavascriptInterface(object {
            @JavascriptInterface
            fun hazir(): Boolean = GOOGLE_WEB_ISTEMCI.isNotEmpty()

            @JavascriptInterface
            fun iste(otomatik: Boolean) {
                runOnUiThread { googleKimlikIste(otomatik) }
            }
        }, "AndroidGoogle")

        // ===================== SESLI OYNAMA KOPRUSU =====================
        webView.addJavascriptInterface(object {

            /** Cihazda konusma tanima servisi var mi. API 30+ icin manifest'te
             *  <queries><intent action=android.speech.RecognitionService> SART,
             *  yoksa bu her zaman false doner. */
            @JavascriptInterface
            fun destekVarMi(): Boolean = try {
                SpeechRecognizer.isRecognitionAvailable(this@MainActivity)
            } catch (t: Throwable) { false }

            @JavascriptInterface
            fun izinVarMi(): Boolean =
                checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) ==
                    android.content.pm.PackageManager.PERMISSION_GRANTED

            /** Calisma anindaki mikrofon iznini ister. Sonuc window.sesIzin(bool) ile doner. */
            @JavascriptInterface
            fun izinIste() {
                if (izinVarMi()) { jsSes("if(window.sesIzin)window.sesIzin(true,false);"); return }
                runOnUiThread {
                    sesIzinBekliyor = true
                    try {
                        requestPermissions(
                            arrayOf(android.Manifest.permission.RECORD_AUDIO), SES_IZIN_KODU)
                    } catch (t: Throwable) {
                        sesIzinBekliyor = false
                        jsSes("if(window.sesIzin)window.sesIzin(false,false);")
                    }
                }
            }

            /** Izin kalici reddedildiyse kullaniciyi uygulama ayarlarina goturur. */
            @JavascriptInterface
            fun ayarlariAc() {
                runOnUiThread {
                    try {
                        startActivity(Intent(
                            android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                            Uri.fromParts("package", packageName, null)))
                    } catch (t: Throwable) {}
                }
            }

            @JavascriptInterface
            fun cevrimdisiTercih(acik: Boolean) { sesCevrimdisiTercih = acik }

            /** Dinlemeyi baslatir. dilKodu ornek: "tr-TR". */
            @JavascriptInterface
            fun dinle(dilKodu: String) { runOnUiThread { dinlemeIstegi = true; dinlemeBaslat(dilKodu) } }

            /** Eller serbest: sureMs boyunca tek oturumda dinler (Android 13+). */
            @JavascriptInterface
            fun dinleSurekli(dilKodu: String, sureMs: Int) {
                runOnUiThread {
                    // Dongu zaten aciksa JS'in her sonuc sonrasi istegini yok say.
                    if (surekliAktif && (dinliyor || surekliBekleyen || hazirBekcisi != null)) return@runOnUiThread
                    dinlemeIstegi = true
                    surekliAktif = true
                    surekliBaslangic = android.os.SystemClock.uptimeMillis()
                    bildirimSesiKapat()
                    dinlemeBaslat(dilKodu, true, sureMs.toLong())
                }
            }

            @JavascriptInterface
            fun surekliDestek(): Boolean = Build.VERSION.SDK_INT >= 33

            /** Tani: cihaz ustu tanima var mi, hangi diller kurulu/destekli. Sonuc window.sesTani(json). */
            @JavascriptInterface
            fun cihazdaTani(dilKodu: String) {
                runOnUiThread {
                    val o = JSONObject()
                    o.put("sdk", Build.VERSION.SDK_INT)
                    if (Build.VERSION.SDK_INT >= 31) {
                        o.put("cihazUstu", try { SpeechRecognizer.isOnDeviceRecognitionAvailable(this@MainActivity) } catch (t: Throwable) { false })
                    }
                    if (Build.VERSION.SDK_INT >= 33) {
                        try {
                            val r = SpeechRecognizer.createOnDeviceSpeechRecognizer(this@MainActivity)
                            val niyet = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                                .putExtra(RecognizerIntent.EXTRA_LANGUAGE, dilKodu)
                            r.checkRecognitionSupport(niyet, mainExecutor, object : android.speech.RecognitionSupportCallback {
                                override fun onSupportResult(d: android.speech.RecognitionSupport) {
                                    o.put("kurulu", JSONArray(d.installedOnDeviceLanguages))
                                    o.put("indirilebilir", JSONArray(d.supportedOnDeviceLanguages).length())
                                    o.put("bekleyen", JSONArray(d.pendingOnDeviceLanguages))
                                    o.put("cevrimici", JSONArray(d.onlineLanguages).length())
                                    jsSes("if(window.sesTani)window.sesTani(" + JSONObject.quote(o.toString()) + ");")
                                    try { r.destroy() } catch (t: Throwable) {}
                                }
                                override fun onError(hata: Int) {
                                    o.put("destekHata", hata)
                                    jsSes("if(window.sesTani)window.sesTani(" + JSONObject.quote(o.toString()) + ");")
                                    try { r.destroy() } catch (t: Throwable) {}
                                }
                            })
                            return@runOnUiThread
                        } catch (t: Throwable) { o.put("istisna", t.toString()) }
                    }
                    jsSes("if(window.sesTani)window.sesTani(" + JSONObject.quote(o.toString()) + ");")
                }
            }

            /** Kullanici konusmayi bitirdi (bas-birak): sonucu isle. */
            @JavascriptInterface
            fun dur() { runOnUiThread { try { tanici?.stopListening() } catch (t: Throwable) {} } }

            /** Tamamen iptal: sonuc uretilmez. */
            @JavascriptInterface
            fun iptal() {
                runOnUiThread {
                    dinlemeIstegi = false
                    dinliyor = false
                    surekliOturum = false
                    surekliAktif = false
                    surekliBekleyen = false
                    bildirimSesiBirazSonraAc()
                    bekciIptal()
                    taniciYenilensin = true
                    try { tanici?.cancel() } catch (t: Throwable) {}
                    jsSes("if(window.sesDurum)window.sesDurum('bitti');")
                }
            }

            @JavascriptInterface
            fun dinliyorMu(): Boolean =
                dinliyor || (surekliAktif && (surekliBekleyen || hazirBekcisi != null))  // acilis arasi da sayilir

            /** TTS su anda konusuyor mu — mikrofonu kendi sesimizle doldurmamak icin. */
            @JavascriptInterface
            fun ttsKonusuyorMu(): Boolean = try { tts?.isSpeaking == true } catch (t: Throwable) { false }

            @JavascriptInterface
            fun rapor(): String {
                val sb = StringBuilder()
                sb.append("TANIMA SERVISI: ").append(
                    try { SpeechRecognizer.isRecognitionAvailable(this@MainActivity) }
                    catch (t: Throwable) { "hata: " + t.message })
                sb.append("\nMIKROFON IZNI: ").append(if (izinVarMi()) "var" else "yok")
                sb.append("\nDINLIYOR: ").append(dinliyor)
                sb.append("\nCEVRIMDISI TERCIH: ").append(sesCevrimdisiTercih)
                sb.append("\nOTURUM SAYISI: ").append(sesOturum)
                sb.append("\nSON HATA: ").append(sesSonHata)
                sb.append("\nSDK: ").append(Build.VERSION.SDK_INT)
                return sb.toString()
            }
        }, "AndroidSes")

        // Asset'leri https://appassets.androidplatform.net uzerinden sun.
        // BU SART: Web Worker (Stockfish) file:// uzerinde calismaz; https benzeri origin gerekir.
        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(
                view: WebView,
                request: WebResourceRequest
            ): WebResourceResponse? {
                return assetLoader.shouldInterceptRequest(request.url)
            }
            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                // Oyun sayfasi yuklendi: WebView isleyicisi rahatladi, simdi
                // reklam SDK'sini baslatmak icin uygun an.
                anaKuyruk.postDelayed({ reklamOnayiAl() }, 2000L)
            }
            /* 10 Aralik 2026: arka plandayken Android sayfa islemini (bellek icin) oldurebiliyor; isleyici yoksa
               uygulama tamamen cokup bastan aciliyordu. Artik etkinlik yeniden kurulur, sayfa yeniden yuklenir;
               JS acilista yarim kalan cevrimici oyuna geri doner. */
            override fun onRenderProcessGone(view: WebView?, detail: android.webkit.RenderProcessGoneDetail?): Boolean {
                webViewYok = true
                try { (view?.parent as? android.view.ViewGroup)?.removeView(view) } catch (t: Throwable) {}
                try { view?.destroy() } catch (t: Throwable) {}
                try { recreate() } catch (t: Throwable) {}
                return true
            }
        }

        // Dosya secici koprusu: <input type="file"> tiklaninca galeriyi ac (avatar fotografi)
        webView.webChromeClient = object : WebChromeClient() {
            /* KAMERA (9 Aralik 2026): cevrimici macta goruntulu gorusme (getUserMedia). Yalniz kendi sayfamizdan
               gelen kamera/mikrofon istegi; Android izni yoksa once sorulur, sonra WebView'e verilir. */
            override fun onPermissionRequest(request: android.webkit.PermissionRequest) {
                runOnUiThread {
                    val istenen = request.resources.filter {
                        it == android.webkit.PermissionRequest.RESOURCE_VIDEO_CAPTURE ||
                        it == android.webkit.PermissionRequest.RESOURCE_AUDIO_CAPTURE
                    }.toTypedArray()
                    if (istenen.isEmpty()) { request.deny(); return@runOnUiThread }
                    val gereken = mutableListOf<String>()
                    if (istenen.contains(android.webkit.PermissionRequest.RESOURCE_VIDEO_CAPTURE) &&
                        checkSelfPermission(android.Manifest.permission.CAMERA) != android.content.pm.PackageManager.PERMISSION_GRANTED)
                        gereken.add(android.Manifest.permission.CAMERA)
                    if (istenen.contains(android.webkit.PermissionRequest.RESOURCE_AUDIO_CAPTURE) &&
                        checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) != android.content.pm.PackageManager.PERMISSION_GRANTED)
                        gereken.add(android.Manifest.permission.RECORD_AUDIO)
                    if (gereken.isEmpty()) { request.grant(istenen); return@runOnUiThread }
                    kameraIstek?.deny()
                    kameraIstek = request; kameraIstenen = istenen
                    requestPermissions(gereken.toTypedArray(), KAMERA_IZIN_KODU)
                }
            }
            override fun onPermissionRequestCanceled(request: android.webkit.PermissionRequest?) {
                if (request === kameraIstek) { kameraIstek = null }
            }
            override fun onShowFileChooser(
                view: WebView?,
                filePathCallback: ValueCallback<Array<Uri>>?,
                params: FileChooserParams?
            ): Boolean {
                dosyaSecimCallback?.onReceiveValue(null)
                dosyaSecimCallback = filePathCallback
                val secimIntent = params?.createIntent()
                if (secimIntent == null) {
                    dosyaSecimCallback = null
                    return false
                }
                return try {
                    startActivityForResult(secimIntent, 3001)
                    true
                } catch (e: Exception) {
                    dosyaSecimCallback = null
                    false
                }
            }
        }

        webView.setBackgroundColor(0xFF06070B.toInt())

        /* GERI TUSU — Android 16 (API 36) UYUMU
           targetSdk 36 ile Android 16'da ongorulu geri hareketi varsayilan;
           sistem eski onBackPressed() override'ini cagirmayabilir ve geri tusu
           uygulamayi kapatabilir (Android 14'te test edildi, 16'da edilmedi).
           OnBackPressedDispatcher her surumde calisan resmi yoldur. */
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (webViewYok) return
                webView.evaluateJavascript(
                    "(function(){ try{ return window.geriTusu ? window.geriTusu() : false; }catch(e){ return false; } })();"
                ) { sonuc ->
                    if (sonuc == null || sonuc == "false" || sonuc == "null") {
                        // JS islemedi: normal geri (cikis). Kendimizi gecici kapatip
                        // sistemin varsayilan davranisini calistiririz.
                        isEnabled = false
                        onBackPressedDispatcher.onBackPressed()
                        isEnabled = true
                    }
                }
            }
        })

        /* Bildirimden acildiysa hedef adrese yazilir: sayfa acilis perdesini ve giris ekranini atlayip oraya gider */
        val hedef = bildirimHedefi(intent)
        webView.loadUrl("https://appassets.androidplatform.net/assets/index.html" + (if (hedef != null) "?hedef=$hedef" else ""))
        faturaBaslat()

        // Android 13+ bildirim izni iste
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS)
                != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 2001)
            }
        }
    }

    // Dosya secici sonucu: secilen fotografi WebView'e teslim et
    @Deprecated("Deprecated in Java")
    /* Uygulama arka plandayken bildirime dokunuldu: ayni sayfa hedefe gider (oyun sirasindaysa dokunmaz) */
    override fun onNewIntent(yeni: Intent) {
        super.onNewIntent(yeni)
        setIntent(yeni)
        val hedef = bildirimHedefi(yeni) ?: return
        if (!webViewYok) webView.evaluateJavascript("window.bildirimHedefeGit&&bildirimHedefeGit('$hedef')", null)
    }

    private fun bildirimHedefi(i: Intent?): String? {
        val h = i?.getStringExtra(BILDIRIM_HEDEF) ?: return null
        i.removeExtra(BILDIRIM_HEDEF)   // ekran yeniden kurulursa tekrar yonlendirmesin
        return h.takeIf { it in setOf("oyna", "bulmaca", "cevrimici") }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == 3001) {
            dosyaSecimCallback?.onReceiveValue(
                WebChromeClient.FileChooserParams.parseResult(resultCode, data))
            dosyaSecimCallback = null
        }
    }

    // ===================== SESLI OYNAMA: UYGULAMA =====================

    /** WebView yok edildikten sonra evaluateJavascript cokme uretir; tek kapi. */
    private fun jsSes(kod: String) {
        if (webViewYok || !this::webView.isInitialized) return
        runOnUiThread {
            if (webViewYok || !this::webView.isInitialized) return@runOnUiThread
            try { webView.evaluateJavascript(kod, null) } catch (t: Throwable) {}
        }
    }

    /** Android hata kodunu JS'in anlayacagi kisa etikete cevirir. */
    private fun sesHataEtiket(kod: Int): String = when (kod) {
        SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "ag_zaman_asimi"
        SpeechRecognizer.ERROR_NETWORK -> "ag_yok"
        SpeechRecognizer.ERROR_AUDIO -> "ses_donanimi"
        SpeechRecognizer.ERROR_SERVER -> "sunucu"
        SpeechRecognizer.ERROR_CLIENT -> "istemci"
        SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> "sessizlik"
        SpeechRecognizer.ERROR_NO_MATCH -> "anlasilmadi"
        SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> "mesgul"
        SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "izin_yok"
        11 -> "sunucu_baglanti"          // ERROR_SERVER_DISCONNECTED (API 31)
        12 -> "dil_desteklenmiyor"       // ERROR_LANGUAGE_NOT_SUPPORTED (API 31)
        13 -> "dil_kullanilamiyor"       // ERROR_LANGUAGE_UNAVAILABLE (API 31)
        14 -> "cevrimdisi_veri_yok"      // ERROR_CANNOT_CHECK_SUPPORT (API 31)
        else -> "bilinmeyen_$kod"
    }

    /** Dinlemeyi baslatir. SpeechRecognizer YALNIZCA ana is parcaciginda kullanilabilir. */
    private fun dinlemeBaslat(dilKodu: String, surekli: Boolean = false, sure: Long = 180000L) {
        if (!dinlemeIstegi) return   // iptal edildikten sonra gelen ertelenmis baslatmalar

        // 1) Kendi TTS'imiz konusuyorsa mikrofonu acma: kendi sesini duyar.
        if (try { tts?.isSpeaking == true } catch (t: Throwable) { false }) {
            sesSonHata = "tts konusuyor"
            jsSes("if(window.sesHata)window.sesHata('tts_konusuyor','');")
            return
        }
        // 2) Izin
        if (checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) !=
            android.content.pm.PackageManager.PERMISSION_GRANTED) {
            sesSonHata = "izin yok"
            jsSes("if(window.sesHata)window.sesHata('izin_yok','');")
            return
        }
        // 3) Servis
        if (!SpeechRecognizer.isRecognitionAvailable(this)) {
            sesSonHata = "tanima servisi yok"
            jsSes("if(window.sesHata)window.sesHata('servis_yok','');")
            return
        }
        // 4) Cok hizli ard arda startListening -> ERROR_CLIENT. Nefes payi birak.
        val gecen = android.os.SystemClock.uptimeMillis() - sonBaslatma
        if (gecen in 0..280) {
            anaKuyruk.postDelayed({ dinlemeBaslat(dilKodu) }, 300 - gecen)
            return
        }
        if (dinliyor) { try { tanici?.cancel() } catch (t: Throwable) {} }
        /* Bolumlu oturumu YALNIZ cihaz ustu tanici destekliyor: cevrimici Google
           tanicisi istegi yok sayip 5 sn'de kapaniyordu (telefonda denendi). */
        val bolumlu = surekli && Build.VERSION.SDK_INT >= 33 && !cihazdaKullanilamaz &&
            (try { SpeechRecognizer.isOnDeviceRecognitionAvailable(this) } catch (t: Throwable) { false })
        surekliOturum = false
        surekliSure = sure

        /* SpeechRecognizer ORNEGI YENIDEN KULLANILAMAZ.
           Ayni ornekle birkac oturum sonra ERROR_CLIENT (kod 5) gelir ve bir daha
           duzelmez — Android'in bilinen davranisi. Bu yuzden her dinleme oturumu
           icin tanici sifirdan kurulur, oturum bitince yok edilir.
           Maliyeti ~50 ms; alternatifi birkac hamle sonra ozelligin olmesi. */
        if (tanici == null || taniciYenilensin || taniciCihazda != bolumlu) {
            taniciYok(true)
            tanici = try {
                if (bolumlu) SpeechRecognizer.createOnDeviceSpeechRecognizer(this)
                else SpeechRecognizer.createSpeechRecognizer(this)
            } catch (t: Throwable) { null }
            taniciCihazda = bolumlu
            if (tanici == null) {
                sesSonHata = "tanici olusturulamadi"
                jsSes("if(window.sesHata)window.sesHata('servis_yok','');")
                return
            }
            taniciYenilensin = false
            tanici?.setRecognitionListener(object : RecognitionListener {
                override fun onReadyForSpeech(p: Bundle?) {
                    bekciIptal()
                    dinliyor = true
                    otoTekrar = 0
                    jsSes("if(window.sesDurum)window.sesDurum('dinliyor');")
                }
                override fun onBeginningOfSpeech() {
                    jsSes("if(window.sesDurum)window.sesDurum('konusma');")
                }
                override fun onRmsChanged(rms: Float) {
                    // Saniyede ~12 kereden fazla JS'e girme: evaluateJavascript pahali.
                    val simdi = android.os.SystemClock.uptimeMillis()
                    if (simdi - sonRmsGonderim < 80L) return
                    sonRmsGonderim = simdi
                    val v = Math.max(0f, Math.min(10f, rms))
                    jsSes("if(window.sesSeviye)window.sesSeviye($v);")
                }
                override fun onBufferReceived(b: ByteArray?) {}
                override fun onEndOfSpeech() {
                    jsSes("if(window.sesDurum)window.sesDurum('isliyor');")
                }
                override fun onError(hata: Int) {
                    bekciIptal()
                    dinliyor = false
                    taniciYenilensin = true          // bu ornek artik guvenilmez
                    if (!dinlemeIstegi) return       // biz iptal ettik: iptalin dogurdugu hata, tekrar deneme yok
                    val et = sesHataEtiket(hata)
                    sesSonHata = et + " (oturum " + sesOturum + ")"
                    /* ERROR_CLIENT ve BUSY genelde ornegin bozulmasindan gelir.
                       Taniciyi atip BIR KEZ kendimiz tekrar deneriz; JS'e hata
                       gondermeyiz ki kullanici gereksiz uyari gormesin. */
                    if ((hata == SpeechRecognizer.ERROR_CLIENT ||
                         hata == SpeechRecognizer.ERROR_RECOGNIZER_BUSY) && otoTekrar < 1) {
                        otoTekrar++
                        taniciYok()
                        // Eller serbest dongusu aciksa tekrar da o modda olsun; eskiden duz
                        // oturum aciliyor, sonuc gelince dongu kopuyordu (telefonda goruldu).
                        anaKuyruk.postDelayed({
                            if (surekliAktif) dinlemeBaslat(sonDil, true, surekliSure) else dinlemeBaslat(sonDil)
                        }, 420L)
                        return
                    }
                    otoTekrar = 0
                    if (surekliAktif && (hata == SpeechRecognizer.ERROR_NO_MATCH ||
                                         hata == SpeechRecognizer.ERROR_SPEECH_TIMEOUT)) {
                        surekliYenidenAc(); return
                    }
                    // Cihaz ustu tanicida dil yok/indirilmemis: bu oturumda cevrimici yola don.
                    if (taniciCihazda && (hata == 12 || hata == 13 || hata == 14)) {
                        cihazdaKullanilamaz = true
                        surekliOturum = false
                        taniciYok()
                        anaKuyruk.postDelayed({ dinlemeBaslat(sonDil) }, 300L)
                        return
                    }
                    surekliOturum = false
                    jsSes("if(window.sesHata)window.sesHata(" + JSONObject.quote(et) + ",'');")
                }
                override fun onResults(sonuc: Bundle?) {
                    bekciIptal()
                    dinliyor = false
                    taniciYenilensin = true          // oturum bitti, sonraki icin yenile
                    otoTekrar = 0
                    if (surekliAktif) {
                        sonuclariGonder(sonuc, true, "sesBolum")   // JS icin oturum suruyor
                        surekliYenidenAc()
                    } else sonuclariGonder(sonuc, true)
                }
                override fun onPartialResults(sonuc: Bundle?) {
                    sonuclariGonder(sonuc, false)
                }
                override fun onEvent(tur: Int, p: Bundle?) {}
                // Kesintisiz oturum: her sozce bitince (oturum acik kalir)
                override fun onSegmentResults(bolum: Bundle) {
                    sonuclariGonder(bolum, true, "sesBolum")
                }
                override fun onEndOfSegmentedSession() {
                    bekciIptal()
                    dinliyor = false
                    surekliOturum = false
                    taniciYenilensin = true
                    jsSes("if(window.sesDurum)window.sesDurum('oturum_bitti');")
                }
            })
        }

        val niyet = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                     RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, dilKodu)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, dilKodu)
            putExtra(RecognizerIntent.EXTRA_ONLY_RETURN_LANGUAGE_PREFERENCE, true)
            // n-best: tek bir metin yerine aday listesi al. Satranc komutlarinda
            // dogru hamle cogu zaman 1. adayda degil 2-3. adayda cikiyor.
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 8)
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, packageName)
            // Komutlar kisa: uzun sessizlik beklemeden kapat.
            putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 900L)
            putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, 900L)
            putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS, 700L)
            if (sesCevrimdisiTercih && Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
            }
            if (bolumlu) {
                // Oturum en az surekliSure acik kalir; sozceler sessizlikte bolunur.
                putExtra(RecognizerIntent.EXTRA_SEGMENTED_SESSION,
                         RecognizerIntent.EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS)
                putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS, surekliSure)
            }
        }
        surekliOturum = bolumlu
        sonDil = dilKodu
        sonBaslatma = android.os.SystemClock.uptimeMillis()
        sesOturum++
        try {
            tanici?.startListening(niyet)
            /* BEKCI: bazi cihazlarda startListening sessizce hicbir sey yapmaz —
               ne onReadyForSpeech ne onError gelir, ozellik donar. 4 sn icinde
               hazir olmazsa taniciyi atip JS'i haberdar ederiz. */
            bekciIptal()
            hazirBekcisi = Runnable {
                if (!dinliyor) {
                    taniciYenilensin = true
                    taniciYok()
                    sesSonHata = "hazir olmadi (zaman asimi)"
                    jsSes("if(window.sesHata)window.sesHata('baslatilamadi','');")
                }
            }
            anaKuyruk.postDelayed(hazirBekcisi!!, 4000L)
        } catch (t: Throwable) {
            dinliyor = false
            taniciYenilensin = true
            sesSonHata = "baslatilamadi: " + (t.message ?: "?")
            jsSes("if(window.sesHata)window.sesHata('baslatilamadi','');")
        }
    }

    /** Eller serbest: oturumu yeni tanici ile hemen ac; sure dolduysa JS'e haber ver. */
    private fun surekliYenidenAc() {
        taniciYok()
        if (android.os.SystemClock.uptimeMillis() - surekliBaslangic > surekliSure) {
            surekliAktif = false
            bildirimSesiBirazSonraAc()
            jsSes("if(window.sesDurum)window.sesDurum('oturum_bitti');")
            return
        }
        surekliBekleyen = true
        anaKuyruk.postDelayed({
            surekliBekleyen = false
            if (surekliAktif) dinlemeBaslat(sonDil, true, surekliSure)
        }, 50L)
    }

    private fun bekciIptal() {
        hazirBekcisi?.let { try { anaKuyruk.removeCallbacks(it) } catch (t: Throwable) {} }
        hazirBekcisi = null
    }

    /** Taniciyi guvenle yok et. Callback ICINDEN destroy() cagirmak cokme uretebilir,
     *  bu yuzden dinleyici once sokulur. */
    private fun taniciYok(hemen: Boolean = false) {
        val t = tanici
        tanici = null
        if (t == null) return
        try { t.setRecognitionListener(null) } catch (x: Throwable) {}
        try { t.cancel() } catch (x: Throwable) {}
        // Callback ICINDEN destroy() cokme uretebilir -> kuyruga at.
        // Callback disindaysak hemen yok et ki iki tanici ayni anda servise
        // baglanip ERROR_RECOGNIZER_BUSY uretmesin.
        if (hemen) { try { t.destroy() } catch (x: Throwable) {} }
        else anaKuyruk.post { try { t.destroy() } catch (x: Throwable) {} }
    }

    /** n-best listesini ve varsa guven skorlarini JSON olarak JS'e verir. */
    private fun sonuclariGonder(sonuc: Bundle?, kesin: Boolean, hedef: String = "") {
        val liste = sonuc?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
        if (liste == null || liste.isEmpty()) {
            // Kesintisiz oturumda bos bolum normaldir (oksuruk, gurultu): sessiz gec.
            if (kesin && hedef.isEmpty()) jsSes("if(window.sesHata)window.sesHata('anlasilmadi','');")
            return
        }
        val skorlar = try { sonuc.getFloatArray(SpeechRecognizer.CONFIDENCE_SCORES) } catch (t: Throwable) { null }
        val dizi = JSONArray()
        for (i in liste.indices) {
            val o = JSONObject()
            o.put("metin", liste[i])
            o.put("skor", if (skorlar != null && i < skorlar.size) skorlar[i].toDouble() else -1.0)
            dizi.put(o)
        }
        // JSON'u JS string literali olarak kacir, sonra JS tarafinda parse et.
        val yuk = JSONObject.quote(dizi.toString())
        val fn = if (hedef.isNotEmpty()) hedef else if (kesin) "sesSonuc" else "sesOnSonuc"
        jsSes("if(window.$fn)window.$fn(JSON.parse($yuk));")
    }

    /** Mikrofon izni cevabi. */
    override fun onRequestPermissionsResult(
        requestCode: Int, permissions: Array<out String>, grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == KAMERA_IZIN_KODU) {
            val r = kameraIstek; kameraIstek = null
            val hepsi = grantResults.isNotEmpty() && grantResults.all { it == android.content.pm.PackageManager.PERMISSION_GRANTED }
            try { if (r != null) { if (hepsi) r.grant(kameraIstenen) else r.deny() } } catch (t: Throwable) {}
            return
        }
        if (requestCode != SES_IZIN_KODU) return
        sesIzinBekliyor = false
        val verildi = grantResults.isNotEmpty() &&
            grantResults[0] == android.content.pm.PackageManager.PERMISSION_GRANTED
        // Kalici red: kullanici "bir daha sorma" dediyse rationale de false doner.
        // Bu durumda JS ayarlara yonlendirme teklif eder.
        val kalici = !verildi && !shouldShowRequestPermissionRationale(
            android.Manifest.permission.RECORD_AUDIO)
        jsSes("if(window.sesIzin)window.sesIzin($verildi,$kalici);")
    }

    private val BILDIRIM_KANAL = "sah_dustu_sira"
    /** Uzak oyun istegi bildirimleri (FCM). Sunucu bu kanal adini kullanir (functions/index.js). */
    private val DAVET_KANAL = Hatirlatici.KANAL_DAVET

    private fun otoBaslatmaMarkasi(m: String) =
        listOf("xiaomi", "redmi", "poco", "oppo", "realme", "oneplus", "vivo", "iqoo", "huawei", "honor").any { m.contains(it) }

    private fun bildirimAyariAc(tur: String) {
        val paket = packageName
        val adaylar = mutableListOf<Intent>()
        if (tur == "otobaslat") {
            for ((p, c) in listOf(
                "com.miui.securitycenter" to "com.miui.permcenter.autostart.AutoStartManagementActivity",
                "com.coloros.safecenter" to "com.coloros.safecenter.permission.startup.StartupAppListActivity",
                "com.oplus.safecenter" to "com.oplus.safecenter.permission.startup.StartupAppListActivity",
                "com.vivo.permissionmanager" to "com.vivo.permissionmanager.activity.BgStartUpManagerActivity",
                "com.huawei.systemmanager" to "com.huawei.systemmanager.startupmgr.ui.StartupNormalAppListActivity",
                "com.hihonor.systemmanager" to "com.hihonor.systemmanager.startupmgr.ui.StartupNormalAppListActivity"))
                adaylar.add(Intent().setComponent(android.content.ComponentName(p, c)))
        } else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            adaylar.add(Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                .putExtra(android.provider.Settings.EXTRA_APP_PACKAGE, paket))
        }
        // Son care: uygulama bilgisi sayfasi (oradan Bildirimler / Otomatik baslatma)
        adaylar.add(Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
            android.net.Uri.parse("package:$paket")))
        for (n in adaylar) {
            try { startActivity(n.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return } catch (t: Throwable) {}
        }
    }

    private fun uzakJetonGonder() {
        try {
            com.google.firebase.messaging.FirebaseMessaging.getInstance().token
                .addOnSuccessListener { jeton ->
                    if (jeton.isNullOrEmpty()) return@addOnSuccessListener
                    val j = jeton.replace("'", "")
                    webView.evaluateJavascript(
                        "if(window.bildirimJetonuGeldi)window.bildirimJetonuGeldi('android','$j');", null)
                }
        } catch (t: Throwable) {}
    }

    private fun olusturBildirimKanali() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val kanal = NotificationChannel(
                BILDIRIM_KANAL,
                getString(R.string.bildirim_kanal_ad),
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = getString(R.string.bildirim_kanal_aciklama)
            }
            val mgr = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            mgr.createNotificationChannel(kanal)
            Hatirlatici.kanallariKur(this)
            Hatirlatici.planla(this)
        }
    }

    private fun gosterBildirim(baslik: String, govde: String, kanal: String = BILDIRIM_KANAL) {
        // Uygulamayi one getiren niyet
        val niyet = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP
        }
        val bayrak = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M)
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        else PendingIntent.FLAG_UPDATE_CURRENT
        val pi = PendingIntent.getActivity(this, 0, niyet, bayrak)

        val bildirim = NotificationCompat.Builder(this, kanal)
            .setSmallIcon(R.drawable.ic_bildirim)
            .setContentTitle(baslik)
            .setContentText(govde)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setAutoCancel(true)
            .setContentIntent(pi)
            .build()

        try {
            val mgr = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            mgr.notify(1001, bildirim)
        } catch (e: Exception) {}
    }

    private fun konusmaBitti(id: String = "") {
        // WebView yok edildikten sonra evaluateJavascript COKME uretir.
        if (webViewYok || !this::webView.isInitialized) return
        // Kimlik JS'e string olarak gecer; tirnak kacisi sart.
        val g = id.replace("\\", "").replace("'", "").replace("\n", "")
        runOnUiThread {
            if (webViewYok || !this::webView.isInitialized) return@runOnUiThread
            try {
                webView.evaluateJavascript("if(window.ttsBitti)window.ttsBitti('$g');", null)
            } catch (t: Throwable) {}
        }
    }

    override fun onPause() {
        super.onPause()
        bannerView?.pause()
        // Arka plana gecerken mikrofonu MUTLAKA birak: acik kalirsa hem pil yer
        // hem de kullanici "dinleniyorum" hissi yasar.
        dinlemeIstegi = false
        bekciIptal()
        surekliAktif = false
        surekliBekleyen = false
        bildirimSesiAc()
        if (dinliyor) {
            dinliyor = false
            taniciYok()
            jsSes("if(window.sesDurum)window.sesDurum('bitti');")
        }
    }

    /* Su anki cozunurlukteki en yuksek yenileme hizli ekran modu */
    private fun enYuksekMod(): android.view.Display.Mode? {
        return try {
            val ekran = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) display else
                @Suppress("DEPRECATION") windowManager.defaultDisplay
            val su = ekran?.mode ?: return null
            ekran.supportedModes
                .filter { it.physicalWidth == su.physicalWidth && it.physicalHeight == su.physicalHeight }
                .maxByOrNull { it.refreshRate }
        } catch (t: Throwable) { null }
    }
    private fun yenilemeUygula(maks: Boolean) {
        try {
            val mod = if (maks) enYuksekMod() else null
            window.attributes = window.attributes.apply { preferredDisplayModeId = mod?.modeId ?: 0 }
        } catch (t: Throwable) {}
    }

    /* ISINMA KORUMASI: Android'in sicaklik durumunu JS'e bildir. JS orta (2) ve uzeri
       durumda parcaciklari kapatir, 60 Hz'e iner; soguyunca geri acar. */
    private var isiDinleyici: Any? = null
    private fun isiDinle() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) return
        try {
            val pm = getSystemService(POWER_SERVICE) as android.os.PowerManager
            val l = android.os.PowerManager.OnThermalStatusChangedListener { durum ->
                if (!webViewYok) webView.evaluateJavascript("window.isiDurumu&&window.isiDurumu($durum)", null)
            }
            pm.addThermalStatusListener(l)
            isiDinleyici = l
        } catch (t: Throwable) {}
    }

    private fun kenardanKenaraUygula() {
        val stil = if (gezinmeAcik) SystemBarStyle.light(gezinmeRenk, gezinmeRenk)
                   else SystemBarStyle.dark(gezinmeRenk)
        enableEdgeToEdge(statusBarStyle = SystemBarStyle.dark(0xFF06070B.toInt()), navigationBarStyle = stil)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) window.isNavigationBarContrastEnforced = false
    }

    private fun gezinmeUygula() {
        if (!::kok.isInitialized) return
        kok.setBackgroundColor(gezinmeRenk)
        /* Cubuk rengi enableEdgeToEdge ile (Android 14 ve oncesinde cubuk bu renge boyanir; 15+ kapsayici rengi gorunur). */
        kenardanKenaraUygula()
        WindowInsetsControllerCompat(window, window.decorView).apply {
            hide(WindowInsetsCompat.Type.statusBars())
            if (gezinmeGoster) show(WindowInsetsCompat.Type.navigationBars())
            else hide(WindowInsetsCompat.Type.navigationBars())
            isAppearanceLightNavigationBars = gezinmeAcik
            systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
    }

    override fun onResume() {
        super.onResume()
        if (bannerKap?.visibility == android.view.View.VISIBLE) bannerView?.resume()
        gezinmeUygula()   // arka plandan donunce sistem cubuklari eski haline donebiliyor
        /* Uygulama one geldiginde reklam denemelerini sifirla: gecici bir ag
           veya WebView sorunu yuzunden "pes edilmis" durumda kalmasin. */
        if (reklamSdkHazir && odulluReklam == null) {
            reklamDeneme = 0
            anaKuyruk.removeCallbacks(reklamTekrarIsi)
            anaKuyruk.postDelayed(reklamTekrarIsi, 800L)
        }
    }

    /* ===================== GOOGLE PLAY FATURALANDIRMA (4 Ekim 2026) =====================
       Tek seferlik, kalici Premium (uygulama ici urun, tuketilmez). Urun kimligi Play
       Console'da AYNEN bu olmali. Acilista sahip olunan satin almalar sorgulanir:
       uygulamayi silip yeniden kuran da Premium'u geri alir. Satin alma 3 gun icinde
       onaylanmazsa Google iade eder: PURCHASED olan her satin alma onaylanir. */
    private val PREMIUM_URUN = "chess64_premium"
    @Volatile private var premiumVar = false
    private var premiumUrun: ProductDetails? = null
    private var fatura: BillingClient? = null

    private fun faturaBaslat() {
        try {
            val f = BillingClient.newBuilder(this)
                .setListener { sonuc, alimlar -> alimlarGeldi(sonuc, alimlar) }
                .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
                .build()
            fatura = f
            f.startConnection(object : BillingClientStateListener {
                override fun onBillingSetupFinished(sonuc: BillingResult) {
                    if (sonuc.responseCode == BillingClient.BillingResponseCode.OK) {
                        sahipOlunanlariSorgula(); urunuGetir(null)
                    } else hataKaydet("Fatura baglantisi: " + sonuc.debugMessage)
                }
                override fun onBillingServiceDisconnected() { /* bir sonraki satin almada yeniden baglanilir */ }
            })
        } catch (t: Throwable) { hataKaydet("Fatura baslatilamadi: " + (t.message ?: "?")) }
    }
    private fun sahipOlunanlariSorgula() {
        val f = fatura ?: return
        f.queryPurchasesAsync(QueryPurchasesParams.newBuilder()
            .setProductType(BillingClient.ProductType.INAPP).build()) { sonuc, alimlar ->
            if (sonuc.responseCode == BillingClient.BillingResponseCode.OK) {
                alimlar.forEach { alimIsle(it, sessiz = true) }
            }
        }
    }
    private fun urunuGetir(sonra: (() -> Unit)?) {
        val f = fatura ?: return
        val p = QueryProductDetailsParams.newBuilder().setProductList(listOf(
            QueryProductDetailsParams.Product.newBuilder()
                .setProductId(PREMIUM_URUN).setProductType(BillingClient.ProductType.INAPP).build()
        )).build()
        // Billing 8: geri cagri artik QueryProductDetailsResult verir (liste onun icinde).
        // Play, kapali test yuklemesinde en az 8.0.0 istedi (9 Ekim 2026).
        f.queryProductDetailsAsync(p) { sonuc, urunSonucu ->
            val liste = urunSonucu.productDetailsList
            if (sonuc.responseCode == BillingClient.BillingResponseCode.OK && liste.isNotEmpty()) {
                premiumUrun = liste[0]
                runOnUiThread { if (!webViewYok) webView.evaluateJavascript("window.premiumFiyatGeldi&&premiumFiyatGeldi()", null) }
            }
            sonra?.let { runOnUiThread(it) }
        }
    }
    private fun satinAlmaBaslat() {
        val f = fatura
        if (f == null || !f.isReady) {
            faturaBaslat()
            Toast.makeText(this, getString(R.string.satin_alma_yakinda), Toast.LENGTH_SHORT).show()
            return
        }
        val urun = premiumUrun
        if (urun == null) {
            urunuGetir {
                if (premiumUrun != null) satinAlmaBaslat()
                else Toast.makeText(this, getString(R.string.satin_alma_yakinda), Toast.LENGTH_SHORT).show()
            }
            return
        }
        val params = BillingFlowParams.newBuilder().setProductDetailsParamsList(listOf(
            BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(urun).build()
        )).build()
        f.launchBillingFlow(this, params)
    }
    private fun alimlarGeldi(sonuc: BillingResult, alimlar: List<Purchase>?) {
        when (sonuc.responseCode) {
            BillingClient.BillingResponseCode.OK -> alimlar?.forEach { alimIsle(it, sessiz = false) }
            BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED -> { sahipOlunanlariSorgula(); premiumBildir(false) }
            BillingClient.BillingResponseCode.USER_CANCELED -> {}
            else -> hataKaydet("Satin alma: " + sonuc.responseCode + " " + sonuc.debugMessage)
        }
    }
    private fun alimIsle(alim: Purchase, sessiz: Boolean) {
        if (!alim.products.contains(PREMIUM_URUN)) return
        if (alim.purchaseState != Purchase.PurchaseState.PURCHASED) return   // beklemede (ör. nakit): onaylanınca yeniden gelir
        if (!alim.isAcknowledged) {
            fatura?.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder()
                .setPurchaseToken(alim.purchaseToken).build()) { r ->
                if (r.responseCode != BillingClient.BillingResponseCode.OK) hataKaydet("Onay: " + r.debugMessage)
            }
        }
        premiumBildir(sessiz)
    }
    private fun premiumBildir(sessiz: Boolean) {
        premiumVar = true
        bannerUygula()
        kareUygula()
        runOnUiThread {
            if (webViewYok) return@runOnUiThread
            // Acilista geri yukleme sessiz; yeni satin almada tesekkur mesaji
            webView.evaluateJavascript(
                if (sessiz) "window.premiumGeriYuklendi&&premiumGeriYuklendi()"
                else "window.satinAlmaSonucu&&satinAlmaSonucu('1')", null)
        }
    }

    override fun onDestroy() {
        // Once bayrak: bu andan sonra konusmaBitti() WebView'e dokunmaz.
        webViewYok = true
        try { bannerView?.destroy() } catch (t: Throwable) {}
        try { kareView?.destroy() } catch (t: Throwable) {}
        try { fatura?.endConnection() } catch (t: Throwable) {}
        bildirimSesiAc()
        try { anaKuyruk.removeCallbacksAndMessages(null) } catch (t: Throwable) {}
        try { tts?.setOnUtteranceProgressListener(null) } catch (t: Throwable) {}
        try { tts?.stop() } catch (t: Throwable) {}
        try { tts?.shutdown() } catch (t: Throwable) {}
        tts = null
        dinliyor = false
        bekciIptal()
        val _t = tanici; tanici = null
        try { _t?.setRecognitionListener(null) } catch (t: Throwable) {}
        try { _t?.cancel() } catch (t: Throwable) {}
        try { _t?.destroy() } catch (t: Throwable) {}
        try { webView.destroy() } catch (t: Throwable) {}
        super.onDestroy()
    }

    /* ---- Google yerel giris yardimcisi ---- */
    private fun googleKimlikIste(otomatik: Boolean) {
        val gonder = { ok: Boolean, token: String, hata: String ->
            val o = JSONObject().put("ok", ok).put("token", token).put("hata", hata).put("otomatik", otomatik)
            webView.evaluateJavascript("if(window.googleKimlikSonuc)window.googleKimlikSonuc(" + o.toString() + ");", null)
        }
        try {
            val secenek = com.google.android.libraries.identity.googleid.GetGoogleIdOption.Builder()
                .setServerClientId(GOOGLE_WEB_ISTEMCI)
                .setFilterByAuthorizedAccounts(otomatik)
                .setAutoSelectEnabled(otomatik)
                .build()
            val istek = androidx.credentials.GetCredentialRequest.Builder().addCredentialOption(secenek).build()
            val yonetici = androidx.credentials.CredentialManager.create(this)
            yonetici.getCredentialAsync(this, istek, android.os.CancellationSignal(), mainExecutor,
                object : androidx.credentials.CredentialManagerCallback<androidx.credentials.GetCredentialResponse,
                        androidx.credentials.exceptions.GetCredentialException> {
                    override fun onResult(result: androidx.credentials.GetCredentialResponse) {
                        val c = result.credential
                        if (c is androidx.credentials.CustomCredential &&
                            c.type == com.google.android.libraries.identity.googleid.GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) {
                            try {
                                val g = com.google.android.libraries.identity.googleid.GoogleIdTokenCredential.createFrom(c.data)
                                gonder(true, g.idToken, "")
                            } catch (t: Throwable) { gonder(false, "", "ayristirma") }
                        } else gonder(false, "", "tur")
                    }
                    override fun onError(e: androidx.credentials.exceptions.GetCredentialException) {
                        val kod = when (e) {
                            is androidx.credentials.exceptions.GetCredentialCancellationException -> "iptal"
                            is androidx.credentials.exceptions.NoCredentialException -> "yok"
                            else -> "hata:" + (e.type ?: "")
                        }
                        gonder(false, "", kod)
                    }
                })
        } catch (t: Throwable) { gonder(false, "", "istisna") }
    }
}
