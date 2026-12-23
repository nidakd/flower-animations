// Önce çiçek sıfırdan oluşur (giris), bitince aynı kareden başlayan döngüye (dongu) geçilir.
const giris = document.querySelector("#giris");
const dongu = document.querySelector("#dongu");
let siradaki = giris;
const oynat = () => siradaki.play().catch(() => {});
const donguyeGec = () => { siradaki = dongu; oynat(); };
giris.addEventListener("ended", donguyeGec);
giris.addEventListener("error", donguyeGec);
// Döngünün ilk karesi ekrana gelene kadar girişin son karesi üstte kalır.
dongu.addEventListener("playing", () => { giris.style.visibility = "hidden"; }, { once: true });
oynat();
// Telefon otomatik oynatmayı engellerse (ör. düşük güç modu) ilk dokunuşta başlar.
addEventListener("pointerdown", oynat);
