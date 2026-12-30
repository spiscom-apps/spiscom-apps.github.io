# spiscom-apps.github.io

Strona dewelopera **Spiscom**, aplikacji Orbiroad i programu Orbiroad Viewer, publikowana przez GitHub Pages:
https://spiscom-apps.github.io/

Czysty HTML, jeden plik CSS (`assets/style.css`) i dwa małe skrypty (`assets/site.js`, `assets/lang.js`), bez frameworka. Linki są względne.

| Adres | EN | PL |
|---|---|---|
| Spiscom – lista aplikacji, kontakt | `/` | `/pl/` |
| Orbiroad – opis aplikacji | `/orbiroad/` | `/orbiroad/pl/` |
| Orbiroad Viewer – program na Windows | `/orbiroad/viewer/` | `/orbiroad/pl/viewer/` |
| Orbiroad – polityka prywatności | `/orbiroad/privacy/` | `/orbiroad/pl/privacy/` |
| Orbiroad – zasady korzystania | `/orbiroad/terms/` | `/orbiroad/pl/terms/` |
| Orbiroad – pomoc | `/orbiroad/support/` | `/orbiroad/pl/support/` |

## Języki

Strona jest w 13 językach aplikacji (cs, de, en, es, fr, it, nl, pl, pt, ru, sk, tr, uk); w adresie zamiast `pl` jest kod języka.
Polityka prywatności i zasady są tylko po angielsku i polsku, a odnośniki do nich mają w innych językach dopisek „(EN)”.

- Angielski i polski edytuje się wprost w HTML. Pozostałe strony **powstają same, nie poprawiaj ich ręcznie**.
- Tłumaczenia są w `tools/lang/<język>.txt`: wiersz `= tekst angielski`, pod nim tłumaczenie.
- Po każdej zmianie strony angielskiej lub tłumaczenia: `python tools/build.py`. Skrypt wypisze brakujące teksty.
- Adres bez języka otwiera się w języku przeglądarki (`assets/lang.js`), bez ciasteczek. Kto wybrał „English”, zostaje przy angielskim.

Nowa aplikacja dostaje własny katalog (`/<aplikacja>/`) z własną polityką prywatności i kartę na stronie głównej.

## Film i YouTube

Film odtwarza się z `orbiroad/media/film-<język>.mp4`. Po wgraniu go na YouTube wpisz identyfikatory (część adresu po `watch?v=`)
w `YOUTUBE` na początku `assets/site.js`. Języki bez własnego filmu pokazują angielski. Strona pokaże wtedy film z YouTube (dopiero po kliknięciu) i odnośnik „Obejrzyj na YouTube”.

## Program i licznik pobrań

Instalator jest w GitHub Releases repozytorium `spiscom-apps/orbiroad-viewer`:

- plik w każdym wydaniu musi się nazywać **`OrbiroadViewer-setup.exe`** (stały adres `releases/latest/download/…`), a znacznik `v<wersja>`, np. `v0.7.0`;
- licznik sumuje pobrania plików `.exe` ze wszystkich wydań; gdy GitHub nie odpowie, nie pokazuje się;
- numer wersji, rozmiar i SHA-256 strona odczytuje z najnowszego wydania. Wartości zapasowe są w HTML (EN i PL, resztę odświeży `tools/build.py`; numer wersji jest też w `tools/lang/*.txt`) i przy nowej wersji też trzeba je zmienić:
  `grep -rn "data-version\|data-size\|data-sha" --include=*.html .`

Krój pisma: Roboto Flex (SIL OFL, `assets/fonts/OFL.txt`), trzymany u nas, żeby nic nie łączyło się z serwerami Google.

Zmiana działania aplikacji (nowe uprawnienie, serwer, analityka) wymaga aktualizacji polityki: numeru wersji i daty.
