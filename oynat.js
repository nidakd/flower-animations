// Önce çiçek sıfırdan oluşur (giris), bitince aynı kareden başlayan döngüye (dongu) geçilir.
// Videolar oynatılmadan önce tamamen indirilir; böylece bağlantı yavaşsa bile ortasında takılmaz.
const giris = document.querySelector("#giris");
const dongu = document.querySelector("#dongu");
const durum = document.querySelector("#durum");
let siradaki = null;
const oynat = () => siradaki?.play().catch(() => {});

async function indir(video) {
  try {
    const yanit = await fetch(video.dataset.src);
    if (!yanit.ok) throw new Error(yanit.status);
    video.src = URL.createObjectURL(await yanit.blob());
  } catch {
    video.src = video.dataset.src;
  }
}

const donguHazir = (async () => {
  await indir(giris);
  siradaki = giris;
  oynat();
  await indir(dongu); // oluşma oynarken arkada iner
})();
const donguyeGec = async () => { await donguHazir; siradaki = dongu; oynat(); };
giris.addEventListener("playing", () => durum.remove(), { once: true });
giris.addEventListener("ended", donguyeGec);
giris.addEventListener("error", donguyeGec);
// Döngünün ilk karesi ekrana gelene kadar girişin son karesi üstte kalır.
dongu.addEventListener("playing", () => { durum.remove(); giris.style.visibility = "hidden"; }, { once: true });
// Telefon otomatik oynatmayı engellerse (ör. düşük güç modu) ilk dokunuşta başlar.
addEventListener("pointerdown", oynat);
