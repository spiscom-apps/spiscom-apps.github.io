// Ustawienia strony. Po wgraniu filmu na YouTube wystarczy wpisać tu identyfikatory
// (część adresu po „watch?v=”). Dopóki są puste, odtwarza się film z tej strony.
const YOUTUBE = { pl: '4WRJX3izx6k', en: 'Qar8EPz_Bks' };
const REPO = 'spiscom-apps/orbiroad-viewer';

const lang = document.documentElement.lang;
const $$ = s => document.querySelectorAll(s);

// Film: nic nie jest pobierane z YouTube, dopóki ktoś nie kliknie „odtwórz”.
for (const film of $$('[data-film]')) {
  const id = YOUTUBE[lang] || YOUTUBE.en;
  const link = document.querySelector('[data-youtube-link]');
  if (id && link) { link.href = `https://www.youtube.com/watch?v=${id}`; link.closest('[hidden]')?.removeAttribute('hidden'); }
  film.querySelector('.play').addEventListener('click', () => {
    let player;
    if (id) {
      player = document.createElement('iframe');
      player.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&hl=${lang}`;
      player.allow = 'autoplay; fullscreen; picture-in-picture; encrypted-media';
      player.referrerPolicy = 'strict-origin-when-cross-origin';
    } else {
      player = document.createElement('video');
      player.src = film.dataset.film;
      player.controls = player.autoplay = player.playsInline = true;
    }
    player.title = film.dataset.title;
    film.replaceChildren(player);
    player.focus();
  });
}

// Podgląd w telefonie: bez ruchu, jeśli ktoś tak ustawił system.
for (const phone of $$('.phone:has(video)')) {
  const video = phone.querySelector('video'), button = phone.querySelector('button');
  const label = () => { button.textContent = video.paused ? button.dataset.play : button.dataset.pause; };
  button.hidden = false;
  button.addEventListener('click', () => { video.paused ? video.play().catch(() => {}) : video.pause(); });
  video.addEventListener('play', label);
  video.addEventListener('pause', label);
  label();
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) video.play().catch(() => {});
}

// Licznik pobrań i dane najnowszej wersji prosto z GitHub. Gdy serwer nie odpowie, licznik się nie pokazuje.
if ($$('[data-downloads]').length) {
  fetch(`https://api.github.com/repos/${REPO}/releases?per_page=100`, { headers: { Accept: 'application/vnd.github+json' } })
    .then(r => r.ok ? r.json() : Promise.reject(r.status))
    .then(all => {
      const releases = all.filter(r => !r.draft && !r.prerelease);
      const setup = r => r.assets.filter(a => a.name.endsWith('.exe'));
      if (!releases.some(r => setup(r).length)) return;
      const total = releases.flatMap(setup).reduce((n, a) => n + a.download_count, 0);
      for (const e of $$('[data-downloads]')) {
        e.querySelector('b').textContent = total.toLocaleString(lang, { useGrouping: 'always' });
        e.hidden = false;
      }
      const latest = releases.find(r => setup(r).length), file = setup(latest)[0];
      const fill = (name, text) => { for (const e of $$(`[data-${name}]`)) e.textContent = text; };
      fill('version', latest.tag_name.replace(/^v/, ''));
      fill('size', `${Math.round(file.size / 1e6)} MB`);
      if (file.digest?.startsWith('sha256:')) fill('sha', file.digest.slice(7));
    })
    .catch(() => {});
}
