// Önce çiçek sıfırdan oluşur (giris), bitince aynı kareden başlayan döngüye (dongu) geçilir.
// Videolar oynatılmadan önce tamamen indirilir; böylece bağlantı yavaşsa bile ortasında takılmaz.
// Hiçbir durumda "Yükleniyor"da kalınmaz: oynatma engellenirse düğme, indirme donarsa ikinci yol çıkar.
(function () {
  var giris = document.querySelector("#giris");
  var dongu = document.querySelector("#dongu");
  var durum = document.querySelector("#durum");
  var baslat = document.querySelector("#baslat");
  var DONMA = 8000; // bu kadar süre hiç veri gelmezse indirme donmuş sayılır
  var siradaki = null, hata = false, bekci;

  function yaz(metin) { durum.textContent = metin; durum.hidden = !metin; }
  function dugme(metin) { yaz(""); baslat.textContent = metin; baslat.hidden = false; }

  // Tamamını indirir; olmazsa adresi doğrudan videoya verir.
  function indir(video, ilerleme) {
    return new Promise(function (bitti) {
      var istek = new XMLHttpRequest(), sayac, tamam = false;
      function sonuc(adres) {
        if (tamam) return;
        tamam = true;
        clearTimeout(sayac);
        video.src = adres;
        video.load();
        bitti();
      }
      function dogrudan() { sonuc(video.dataset.src); istek.abort(); }
      function kur() { clearTimeout(sayac); sayac = setTimeout(dogrudan, DONMA); }
      istek.open("GET", video.dataset.src);
      istek.responseType = "blob";
      istek.onprogress = function (o) {
        if (tamam) return;
        kur();
        if (ilerleme && o.lengthComputable) ilerleme(Math.floor(100 * o.loaded / o.total));
      };
      istek.onload = function () {
        if (istek.status === 200 && istek.response) sonuc(URL.createObjectURL(istek.response));
        else dogrudan();
      };
      istek.onerror = dogrudan;
      kur();
      istek.send();
    });
  }

  function oynat() {
    var video = siradaki;
    if (!video || hata) return;
    clearTimeout(bekci);
    // Bazı uygulama içi tarayıcılar engellediğini söylemez; başlamadıysa yine düğme çıkar.
    bekci = setTimeout(function () { if (!hata && video === siradaki && video.paused) dugme("▶ Başlat"); }, 3000);
    var soz = video.play();
    if (soz) soz.catch(function (e) {
      if (e.name === "NotAllowedError" && video === siradaki) dugme("▶ Başlat");
    });
  }

  function basladi(video) {
    if (video !== siradaki) return;
    clearTimeout(bekci);
    yaz("");
    baslat.hidden = true;
    // Döngünün ilk karesi ekrana gelene kadar girişin son karesi üstte kalır.
    if (video === dongu) giris.style.visibility = "hidden";
  }

  function bozuldu(video) {
    if (!video.getAttribute("src")) return;
    if (video.src.indexOf("blob:") === 0) { // indirilen kopya açılmadı: doğrudan dene
      video.src = video.dataset.src;
      if (video === siradaki) oynat();
    } else if (video === giris && siradaki === giris) {
      donguyeGec();
    } else if (video === dongu) {
      hata = true;
      if (siradaki === dongu) dugme("Açılamadı, tekrar dene");
    }
  }

  var donguIndi;
  function donguyuIndir() { return donguIndi || (donguIndi = indir(dongu)); }
  function donguyeGec() {
    donguyuIndir().then(function () {
      siradaki = dongu;
      if (hata) dugme("Açılamadı, tekrar dene"); else oynat();
    });
  }

  [giris, dongu].forEach(function (video) {
    video.addEventListener("playing", function () { basladi(video); });
    video.addEventListener("error", function () { bozuldu(video); });
  });
  giris.addEventListener("ended", donguyeGec);

  // Dokunma olayı "click" olmalı: telefonlar pointerdown'ı oynatma izni saymaz.
  baslat.addEventListener("click", function () {
    if (hata) { location.reload(); return; }
    // Aynı dokunuş döngüye de izin versin ki geçişte yeniden sorulmasın.
    if (siradaki === giris) {
      var izin = dongu.play();
      if (izin) izin.catch(function () {});
      dongu.pause();
    }
    oynat();
  });
  // Sekme arkadayken duran animasyon, dönünce devam eder.
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && siradaki && siradaki.paused && !siradaki.ended) oynat();
  });

  indir(giris, function (yuzde) { if (!siradaki) yaz("Yükleniyor %" + yuzde); }).then(function () {
    siradaki = giris;
    oynat();
    donguyuIndir(); // oluşma oynarken arkada iner
  });
})();
