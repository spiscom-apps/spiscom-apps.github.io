// Adres bez języka (np. /orbiroad/) otwiera się w języku przeglądarki, jeśli mamy taką wersję.
// Kto przyszedł z innej strony tej witryny, np. wybrał „English”, zostaje przy angielskim.
// Nic nie zapisujemy: wystarcza adres poprzedniej strony, który podaje przeglądarka.
if (document.documentElement.lang === 'en' && !document.referrer.startsWith(location.origin + '/')) {
  for (const wanted of navigator.languages || [navigator.language]) {
    const code = wanted.slice(0, 2).toLowerCase();
    if (code === 'en') break;
    const page = document.querySelector(`link[rel="alternate"][hreflang="${code}"]`);
    if (page) { location.replace(new URL(page.href).pathname + location.search + location.hash); break; }
  }
}

// Lista języków zamyka się po kliknięciu obok i klawiszem Esc.
for (const type of ['click', 'keydown']) {
  document.addEventListener(type, e => {
    const menu = document.querySelector('details.lang[open]');
    if (menu && (type === 'click' ? !menu.contains(e.target) : e.key === 'Escape')) menu.open = false;
  });
}
