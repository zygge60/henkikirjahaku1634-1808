# Tekninen kuvaus

Tämä tiedosto kuvaa julkaisun tiedostot, tietokannan rakentamisen ja hakuohjelmien päättelysäännöt.
Yleiskuvaus ja käyttöohje ovat projektin juuren tiedostossa `README.md`. Aineistot ovat kansiossa
`aineisto/`, ohjelmat kansiossa `ohjelmat/` ja valmis hakusivu on juuressa (`index.html` ja sama tiedosto nimellä `henkikirjat1634-1808.html`). Kaikki
komennot ajetaan projektin juuresta. Ohjelmat tarvitsevat vain Pythonin
(3.8 tai uudempi) vakiokirjaston.

Versionumero (nyt 1.1) on ohjelmassa `ohjelmat/tee_html.py` (`VERSIO`) ja näkyy hakusivun alatunnisteessa.
Versioiden muutokset on lueteltu tiedostossa `README.md`.

Tekstissä "luettelo" ja "kirja" tarkoittavat ohjekirjaa *Luettelo henkikirjamikrofilmien käyttökopioista
1634–1808* (Valtionarkisto, 2. painos 1989). Hakusivulla ja `hae.py`:n tulosteissa siitä käytetään
nimitystä ohjekirja.

## Päätaulukot (`aineisto/nide.csv`)

Ohjekirjan lääneittäiset taulukot (painetut s. 11–268) luettiin sivukuvista tekstintunnistuksella kahteen
kertaan kahdella eri kielimallilla (Claude Opus ja Claude Sonnet). Erot, epävarmat luennat ja muodoltaan
poikkeavat arvot tarkistettiin sivukuvista. Tunnistusvaiheen ohjelmat ja välitiedostot eivät ole tässä
julkaisussa; julkaisun lähtötieto on tarkistettu `nide.csv`.

`nide.csv`:n sarakkeet: `laani; kihlakunta; vuosi; niteen_no; sivu; filmin_no; korjaus; alaviite;
huom; tarkistettu; painettu_sivu; pdf_sivu; rivi`. Yksi rivi on yksi taulukon solu (kihlakunta tai
kaupunki, vuosi).

- Arvot ovat kuten ohjekirjaan painettu. Ohjekirjan painovirhe jätetään arvoon, ja oikea arvo on
  sarakkeessa `korjaus` (esim. `niteen_no 9364`, `kihlakunta Kymin` tai `sivu 441`). Merkintä
  `(todennäköinen)` tarkoittaa, että korjaus on päätelty sarakkeen muista arvoista mutta sitä ei ole
  varmistettu Astiasta. Sivun korjaus on tehty vain vuoden 1743 Lappeen ja Jääsken riveille (painettu
  s. 145), joiden sivut ovat päinvastoin kuin s. 255:llä ja Digihakemiston jaksojärjestyksessä.
- Alaviitteen merkki (`*`, `**`, `+`, `x)`) on poistettu arvosta, ja alaviitteen teksti on sarakkeessa
  `alaviite`.
- `tarkistettu` kertoo, miten epävarma luenta on varmistettu (esim. `kaksi lukua`, `kuva`).
- `painettu_sivu` on ohjekirjan sivu ja `pdf_sivu` Kansallisarkiston PDF:n sivu.

Tunnistuksen jälkeen tehdyt korjaukset ovat tiedostossa `aineisto/korjaukset.csv` (`pdf_sivu; rivi;
vuosi; kentta; vanha; uusi; tyyppi; peruste`), ja jokainen tehty muutos on kirjattu tiedostoon
`aineisto/korjausloki.csv` (rivi, kenttä, arvo ennen ja jälkeen, peruste). Uudet korjaukset tehdään
suoraan `nide.csv`:hen, minkä jälkeen tietokanta ja hakusivu rakennetaan uudelleen.

## Merkinnät tuloksissa

- Tyhjä `niteen_no` ja `sivu`, mutta `filmin_no` annettu: henkikirja on luettelossa vain filmin
  numerolla (esim. Ruotsissa kuvatut Pohjanmaan henkikirjat 1655–1659, Tornio). Nämä ovat tärkeitä,
  koska niitä ei välttämättä löydy Astiasta läänintilien niteinä.
- `{?}` epävarma luenta, `{…}` lukukelvoton.
- Kihlakunnan nimen perässä `*`: rivillä on alaviite, jonka teksti on sarakkeessa `alaviite`.

## Kuntahakemisto (painetut s. 271–294)

Hakemisto on litteroitu käsin sivukuvista (13.12.2026), ei eräajona.

| Tiedosto | Sisältö |
|---|---|
| `aineisto/hakemisto_teksti.csv` | **Litterointi**, yksi rivi per kunta: `kunta; emapitaja; kihlakunta; painettu_sivu; pdf_sivu; huom`. Solun teksti on sanatarkasti kuten painettu, ja painetut rivinvaihdot on merkitty ` / `. Rivin lopun tavutukset (`Janak-` / `kala`) on yhdistetty. Korjaukset tehdään tähän tiedostoon. |
| `aineisto/hakemisto.csv` | Jäsennetyt suhteet, yksi rivi per suhde: `jarjestys; kunta; suhde; kohde; alkuvuosi; loppuvuosi; osa; laani; tarkenne; …`. `suhde` = `kihlakunta`, `emapitaja`, `aiempi_nimi` tai `viittaus` (kihlakuntasarakkeen `osa ks. X`). |
| `aineisto/hakemisto_tarkistus.txt` | Viittaukset pitäjiin, joita hakemistossa ei ole, epätavalliset vuodet, aakkosjärjestyksen poikkeamat ja luettelo hakemiston kihlakunnista. Tiedosto syntyy, kun `jasenna_hakemisto.py` ajetaan; se ei ole mukana julkaisussa (`.gitignore`). |

Litteroinnin korjauksen jälkeen jäsennys ajetaan uudelleen:

```
python3 ohjelmat/jasenna_hakemisto.py
```

Huomioita:

- Läänien lyhenteet (hakemiston johdannon mukaan): Tl = Turun ja Porin lääni, Hl = Hämeen lääni,
  Ml = Kymenkartanon lääni, Kl = Kuopion lääni. Vl (Uusikirkko Vl) = Viipurin lääni.
- `jarjestys` erottaa samannimiset kunnat (kolme Pyhäjärveä, kaksi Koskea, kaksi Uusikirkkoa).
- Vuosi tyhjä = rajaamaton (painettu esim. `-1775`). Yksittäinen vuosi (`1772`) on alku- ja loppuvuosi.
- Kirjan omat poikkeamat on jätetty sellaisiksi ja merkitty `huom`-sarakkeeseen: Jääski `1782-1780`,
  Loimaa `1634-1643`, Kokemäki `1647-` (ilman loppuvuotta), Pälkäne `Saaksmäen`.
- 12 viitattua emäpitäjää ei ole hakemistossa omana kuntanaan (esim. Tennilä, Uusikylä, Pellosniemi,
  Mäskälä, Nyby). Oulu ja Saarioinen löytyvät aiempina niminä (Oulujoki, Akaa). Suomussalmen kohdalla
  painettu `ks. Kyrynsalmi` on painovirhe, oikea on Hyrynsalmi. Litterointiin on jätetty painettu muoto,
  ja vastine on tiedostossa `nimivastineet.csv`.
- Muut puuttuvat viittaukset ovat vanhoja hallintopitäjien nimiä, jotka löytyvät henkikirjojen
  otsikoista (Digihakemisto, 13.12.2026):
  - Kaarlepyy (Kaustinen) = Kokkolan pitäjä (Karleby, Gamlakarleby).
  - Tennilä (Kärkölä, Koski Hl, Iitti, Mäntsälä) = Kärkölän ja Kosken vanha hallintopitäjä,
    henkikirjoissa "Tennilä sochn" Hollolan ylisessä kihlakunnassa.
  - Nyby (Artjärvi, Nastola, Orimattila) ja Uusikylä (Iitti, Jaala, Kuusankoski) ovat sama pitäjä,
    henkikirjoissa "Nyby Sochn <Uusikylä>" Hollolan ylisessä kihlakunnassa. Siihen kuuluivat mm.
    Artjärvi, Nastola, Villähde, Jaala, Kausala ja Iitin pappila.
  - Mäskälä (Hämeenlinna, Vanaja) = Vanajan hallintopitäjä.
  - Pellosniemi (Mikkeli, Mäntyharju, Ristiina, Anttola) = Mikkelin (Savilahden) hallintopitäjä.
  - Tennilän ja Uusikylän itäosat olivat 1748–1775 Kymenkartanon ja Savon läänin Kymin kihlakunnassa
    ("Kymmene härad: … Uusikylä, Iitti, Hollola, Tännilä, Asikkala, Lammi, Artjärvi"). Hakemisto ei
    kerro tätä Hollolan, Asikkalan ja Lammin kohdalla.
  - Vesulahti (Mikkeli -1665) ja Muurlan lääni (Nummi, Suomusjärvi) jäävät ratkaisematta, mutta niitä ei
    tarvita, koska näillä kunnilla on oma kihlakuntatieto.

## Tietokanta ja haku

Tietokanta `aineisto/henkikirjat.sqlite` rakennetaan CSV-tiedostoista. Korjaukset tehdään aina
CSV-tiedostoihin, ja kanta rakennetaan sen jälkeen uudelleen (kestää muutaman sekunnin). Ohjelmat
tarvitsevat vain Pythonin vakiokirjaston, joten virtuaaliympäristöä ei tarvita.

```
python3 ohjelmat/rakenna_kanta.py
python3 ohjelmat/hae.py Valkeala
python3 ohjelmat/hae.py Valkeala --vuodet 1720-1730
python3 ohjelmat/hae.py Koski                  # sekä Koski Tl että Koski Hl
python3 ohjelmat/hae.py Turku                  # kaupungin omat rivit
python3 ohjelmat/hae.py --rivi Tornio          # luettelon rivit nimen osalla (Tornion seutu ei ole hakemistossa)
python3 ohjelmat/hae.py Valkeala --csv valkeala.csv
python3 ohjelmat/hae.py Valkeala --kaikki      # myös litterointihuomautukset ja PDF-sivut
```

Haku tulostaa kunnan hakemistotiedot sellaisinaan ja sen jälkeen vuosittain hakemiston kihlakunnan,
läänin, niteen numeron, niteen sivun, filmin numeron ja luettelon painetun sivun. Lopussa luetellaan
vuodet, joina kihlakunta on hakemiston mukaan tiedossa mutta luettelossa ei ole nidettä (luettelo ei
merkitse puuttuvia henkikirjoja). Jos nimi on sekä hakemiston kunta että luettelon kaupunki (esim.
Helsinki, Porvoo, Kuopio), molemmat näytetään erikseen.

Merkinnät hakutuloksessa:

- `osa` – vain osa pitäjästä kuului kihlakuntaan; tarkista myös rinnakkaiset kihlakunnat
- `ks. X` – tieto on saatu emäpitäjän X kautta; `ks. Oulu (= Oulujoki, aik. nimi)` aiemman nimen kautta
- `–` niteen kohdalla ja `ei niteen numeroa (vain filmi)` – luettelossa on vain filmin numero
  (esim. Ruotsissa kuvatut Pohjanmaan henkikirjat); nidettä ei välttämättä ole Astiassa
- `ohjekirjassa painovirhe 8373` – kirjan painovirhe, näytetty numero on korjattu
- `8531?` – todennäköinen korjaus, jota ei ole varmistettu Astiasta
- `ohjekirjassa sivu 441 (painovirhe)` – ohjekirjan sivunumero on korjattu
- `Digihakemisto: Lappee jaksoissa 443–446` – pitäjän henkikirjan jaksot niteessä Digihakemiston
  jaksoluettelon mukaan (`henkikirjajaksot.csv`)
- `ei ohjekirjan kuntahakemistossa tämän kihlakunnan kohdalla; lisätty Digihakemiston jaksoluettelon
  perusteella` – yhteys kunnasta kihlakuntaan on lisätty, koska pitäjä on niteen jaksoluettelossa
  kihlakunnan kohdalla

### Hakusivu selaimeen (`index.html`, `henkikirjat1634-1808.html`)

Hakusivu on yksi HTML-tiedosto, johon koko aineisto on upotettu (noin 2 Mt). Se toimii selaimessa
sellaisenaan ilman Pythonia, tietokantaa tai verkkoyhteyttä; vain Astian, Digihakemiston ja luettelon
PDF:n linkit tarvitsevat verkon. Sivu rakennetaan tietokannasta aina sen jälkeen, kun kanta on rakennettu
uudelleen:

```
python3 ohjelmat/rakenna_kanta.py
python3 ohjelmat/tee_html.py
```

Hakusivulla ja `hae.py`:n tulosteissa kirjasta käytetään nimitystä *ohjekirja* (esim. sarakkeet *Niteen sivu* =
arkistossa olevan niteen sivu ja *Ohjekirjan sivu* = kirjan sivu), jotta käyttäjä ei sekoita kirjaa luetteloihin.

Sivun ulkoasu ja toiminta ovat pohjassa `ohjelmat/hakusivu_pohja.html`; `tee_html.py` korvaa siinä
merkinnän `/*__DATA__*/null` tietokannasta kootulla JSON-aineistolla. Pohjaa voi muokata, ja muutos tulee
voimaan seuraavalla ajolla.

Sivun toiminnot:

- Haku vuoden 1939 kunnan nimellä, ruotsinkielisellä nimellä (kirjan nimitaulukko, esim. Borgå → Porvoo,
  Pedersöre → Pietarsaaren pitäjä), kaupungin nimellä tai nimillä *Tornion seutu* ja *Kemin ja Tornion
  Lappi*. Ehdotukset näkyvät kirjoitettaessa; kirjainkoko ja ääkköset eivät haittaa (aanek → Äänekoski).
  Myös nimitaulukon suomenkielinen nimi käy hakusanaksi, kun kuntahakemisto käyttää toista nimimuotoa
  (Lapinjärvi → Lappträsk, Luoto → Larsmo, Maksamaa → Maksmo, Kristiinankaupunki → Kristiina). Ehdotusten
  järjestys: nimi täsmälleen, nimen alku, lisähakusana täsmälleen, lisähakusanan alku (Åland → Ahvenanmaan
  kihlakunta), osuma nimen keskellä. Kuntien aiemmat nimet ja vanhat pitäjät ovat hakusanoina tiedostosta
  `hakusanat.csv` (Pidisjärvi → Nivala, Pellosniemi → Mikkeli).
- Haku kihlakunnan tai voutikunnan nimellä (selkonimi, ruotsinkielinen nimi tai kirjan kirjoitusasu, esim.
  *Kymin kihlakunta*, *Kymmene härad*, *Pohjoinen khlk*): tulos kertoo, mitkä vuoden 1939 kunnat kuuluivat
  kuntahakemiston mukaan kihlakuntaan ja minä vuosina, sekä kihlakunnan henkikirjojen vuodet lääneittäin.
  Kirjan hakemiston kaksi kirjoitusasua samasta kihlakunnasta (Kemi/Kemin, Sääksmäen/Saaksmäen) on yhdistetty.
- Vanhan Suomen väestöluettelot (kirjan s. 269) näkyvät kunnan haussa omana osanaan, niteen numerolla
  (esim. *9804*) ja hakukohteena *Vanhan Suomen väestöluettelot*.
- Niteiden 9953, 9991, 10075, 10100 ja 9025a pitäjien jaksot Digihakemistossa näkyvät kunnan haun sarakkeessa
  *Lisätietoja* (myös emäpitäjän kautta, esim. Lemi → Taipalsaari) ja niteen näkymässä omana taulukkonaan
  *Pitäjät niteessä Digihakemiston jaksoluettelon mukaan*.
- Haku niteen numerolla (esim. *8774*, Digihakemiston osan tunnus *7344a* tai luettelon painovirheellinen
  numero kuten *427* → 7427): tulos kertoo, minkä kihlakuntien henkikirjat niteessä on, millä sivuilla, ja
  kunnat, jotka kuntahakemiston mukaan kuuluivat kihlakuntaan sinä vuonna. Kunnan haun tuloksissa niteen
  numero on linkki niteen näkymään. Vuosirajaus ei koske niteen hakua.
- Luettelot: `#luettelo/kunnat` (kaikki kunnat ja niiden kihlakunnat vuosineen) ja `#luettelo/kihlakunnat`
  (kihlakunnat ja voutikunnat, ruotsinkieliset nimet, läänit, henkikirjojen vuosiväli ja kuntien määrä).
  Molemmat voi ladata CSV-tiedostona.
- Haun voi rajata vuosiin. Osoiterivi tallentaa haun, joten linkin voi jakaa tai tallentaa
  kirjanmerkiksi: `index.html#Valkeala/1720-1730`, `index.html#Kymin%20kihlakunta`,
  `index.html#Nide%208774`. Osoite ilman vuosia näyttää koko vuosivälin 1634–1809. Jos osoitteen nimeä ei löydy (virheellinen tai
  katkennut linkki), sivu näyttää saman viestin kuin osumaton haku. Kun vuosiväli on rajattu,
  tuloksen yläpuolella on huomautus (*Näytetään vain vuosi 1799*) ja linkki *Näytä kaikki vuodet*; niteen
  näkymän kuntalinkit rajaavat haun niteen vuoteen.
- Kunnan haun tulos näyttää vuosittain kihlakunnan tai voutikunnan ja läänin selkonimellä (ruotsinkielinen nimi
  alla), niteen numeron, niteen sivun, linkit niteeseen Astiassa ja Digihakemistossa sekä luettelon
  sivun, joka avaa Kansallisarkiston PDF:n kyseiseltä sivulta. Jos Digihakemisto on jakanut niteen
  osiin, sivun sisältävä osa on merkitty nuolella. Linkkien alla on niteen nimi arkistossa ilman vuosia
  (esim. *Tositekirja*, *Kymenkartanon provinssin henkikirja*); niteen haussa näkyy koko nimi vuosineen.
- Harmaat rivit kertovat vuodet, joilta kihlakunta on tiedossa mutta luettelossa ei ole henkikirjaa.
  Jos kihlakunnan jakso on rajattu lääniin, lääni näkyy harmaalla rivillä: sama kihlakunta voi olla
  samana vuonna toisen läänin taulukossa (esim. Hankasalmi 1801, Savon alinen kihlakunta).
  Näkyvyyden voi kytkeä pois, samoin mikrofilmien numerot päälle.
- Tuloksen voi ladata CSV-tiedostona (puolipiste-erotin, UTF-8), joka aukeaa Excelissä.
- Sivun alaosassa on ohjeet niteen sivun etsimiseen ja merkintöjen selitykset.

### Tiedostot

| Tiedosto | Sisältö |
|---|---|
| `ohjelmat/rakenna_kanta.py` | Rakentaa tietokannan ja laskee valmiiksi jokaiselle kunnalle ja vuodelle kihlakunnat ja niteet. |
| `ohjelmat/hae.py` | Haku kunnan nimellä, kaupungin nimellä tai luettelon rivinimellä; tulos ruudulle ja halutessa CSV:ksi. |
| `aineisto/taulukkonimet.csv` | Päätaulukoiden 142 rivinimeä lääneittäin: `tyyppi` (kihlakunta/kaupunki/muu), vuosiväli ja rivimäärä. |
| `aineisto/kihlakunta_vastaavuus.csv` | Hakemiston 63 kihlakuntanimeä → taulukoiden rivinimet. `ensisijaisuus` 2 = jakamaton kihlakunta, jota käytetään vain, jos jaetun kihlakunnan riviä ei sinä vuonna ole (esim. Hollolan ylinen → Hollolan). |
| `aineisto/nimivastineet.csv` | Käsin lisätyt vastineet viittauksille, joita hakemistossa ei ole: Salo → Saloinen, Kaarlepyy → Kokkola, Nyby → Uusikylä, Mäskälä → Vanaja, Pellosniemi → Mikkeli ja painovirhe Kyrynsalmi → Hyrynsalmi. Sarakkeessa `peruste` on lähde, ja `selite` näkyy hakutuloksessa, esim. `ks. Nyby (= Uusikylä)`. |
| `aineisto/lisapitajat.csv` | Vanhat pitäjät, joita hakemistossa ei ole ja joille ei ole yhtä vastinekuntaa: Tennilä ja Uusikylä. Jokaisella kihlakuntajaksolla on peruste (henkikirjan otsikko Digihakemistossa tai päättely hakemistosta). Näkyvät hakutuloksessa muodossa `ks. Tennilä (vanha pitäjä)`, ja niitä voi hakea nimellä (`hae.py Tennilä`). |
| `aineisto/laanitarkenteet.csv` | Läänirajaukset kihlakuntajaksoille, joilta läänimerkintä puuttuu ohjekirjan kuntahakemistosta: Mikkeli ja Mäntyharju, `Savon ylinen khlk`, 1776–1808 `Ml`. Ilman rajausta kunnat (ja niiden kautta Anttola, Hirvensalmi ja Pertunmaa) kytkeytyivät vuosina 1794–1808 myös Savon ja Karjalan läänin samannimiseen kihlakuntaan, joka on Kuopion seutu (60 ylimääräistä riviä, poistettu 15.12.2026). Rajaus lisätään jakson `tarkenne`-kenttään samassa muodossa kuin ohjekirjan omat merkinnät (`1776-1808 Ml`), sarake `huomautus` näkyy kunnan kuvauksessa ja `peruste` kertoo, mitä on tarkistettu niteistä ja mikä on päätelty. |
| `aineisto/vuosivastaavuudet.csv` | Vuosikohtaiset vastaavuudet: `hakemiston_kihlakunta; vuosi; taulukon_nimi; hakemiston_vuosi; pitaja; huomautus; peruste`. Riviä käytetään vain, jos kihlakunnalle ei sinä vuonna löydy taulukon riviä tiedoston `kihlakunta_vastaavuus.csv` kautta. Ohjekirjan s. 181 käsin piirretty hakanen yhdistää vuosina 1652 ja 1653 rivit Vaasan voutik. ja Uudenkaarlepyyn voutik. sekä Kokkolan voutik. ja Oulun voutik.; lisäksi kuntahakemisto käyttää vuodesta 1653 nimiä Eteläinen ja Pohjoinen khlk, mutta taulukossa on sinä vuonna vielä vanhat nimet. Neljä riviä: Uudenkaarlepyyn khlk 1652 → Vaasan voutik., Oulun khlk 1652 → Kokkolan voutik., Eteläinen khlk 1653 → Vaasan voutik., Pohjoinen khlk 1653 → Kokkolan voutik. Ennen korjausta 15.12.2026 näillä 178 kunnalla luki "Ohjekirjassa ei henkikirjaa tältä vuodelta". Vuosi 1653 on tarkistettu niteen 9136 kuvista (s. 175 Pedersöre, s. 271 Kruunupyy), vuosi 1652 vain ohjekirjasta ja Digihakemiston indeksistä. Vuonna 1642 taulukon rivit ovat vielä nimillä Eteläinen (Kokkolan) voutik. ja Pohjoinen (Oulun) voutik., vaikka kuntahakemisto käyttää jo nimiä Vaasan, Uudenkaarlepyyn, Kokkolan ja Oulun khlk. Neljä riviä: Vaasan khlk ja Uudenkaarlepyyn khlk 1642 → Eteläinen (Kokkolan) voutik., Kokkolan khlk ja Oulun khlk 1642 → Pohjoinen (Oulun) voutik. (118 kuntaa, korjattu 15.12.2026). Tarkistettu niteiden kuvista: 9112 s. 231 Lapväärtti ja 9113 s. 331 Kemi. Kokkolan seudun pitäjät ovat Digihakemiston indeksin mukaan niteen 9113 luettelossa. Uudenkaarlepyyn kihlakunnan kunnat on päätelty eteläiseen riviin. Vuosina 1643 ja 1644 pohjoinen rivi on edelleen nimellä Pohjoinen (Oulun) voutik.: Kokkolan khlk ja Oulun khlk → Pohjoinen (Oulun) voutik. (70 kuntaa kumpanakin vuonna, korjattu 15.12.2026). Tarkistettu niteiden kuvista: 9115 s. 290 ja 9117 s. 253 alkavat Kemistä, ja Kokkolan seudun pitäjät ovat samassa luettelossa. Vuonna 1645 pohjoisosalla on vain rivi Oulun voutik. (nide 9120 s. 386): Kokkolan khlk (31 kuntaa) ja Pohjoinen khlk (Ii ja viisi siitä muodostettua kuntaa) 1645 → Oulun voutik. (korjattu 15.12.2026). Tarkistettu niteen kuvista: s. 386 alkaa Salosta. Ii ja Kokkolan seudun pitäjät ovat Digihakemiston indeksin mukaan samassa luettelossa. Iin ja siitä muodostettujen viiden kunnan kihlakunta on kuntahakemistossa Pohjoinen khlk 1634–1690, joten ne eivät kytkeytyneet vuosien 1647–1652 riveihin: Pohjoinen khlk 1647–1651 → Oulun voutik. ja 1652 → Kokkolan voutik. (korjattu 15.12.2026; Ii on tarkistettu kunkin vuoden niteestä: 9125, 9126, 9128, 9131, 9132 ja 9134). Jos `hakemiston_vuosi` on annettu, kunnan kihlakunta luetaan kuntahakemistosta siltä vuodelta: Muolaan, Kivennavan ja Uudenkirkon jakso `Äyräpään khlk` päättyy hakemistossa vuoteen 1706, mutta taulukossa on Äyräpään rivi vielä vuosille 1707 (nide 8750 s. 3155) ja 1708 (nide 8753 s. 1965). Rivit kytketään kuntiin, jotka olivat Äyräpään kihlakunnassa 1706 (11 kuntaa, korjattu 15.12.2026; pitäjät tarkistettu kummastakin niteestä). Jos `pitaja` on annettu, taulukon rivi on erillinen pitäjän rivi: se kytketään kihlakunnan oman rivin lisäksi niihin kuntiin, joiden reitissä pitäjä on. Ohjekirjan s. 180 rivi Kajaanin pit. 1650 (nide 9132 s. 285) kytketään Paltamoon ja kuntiin, joiden emäpitäjä Paltamo on (10 kuntaa, korjattu 15.12.2026; niteestä tarkistettu, että sivulta 285 alkaa vuoden 1650 Kajaanin pitäjän manttaaliluettelo). `huomautus` tallentuu taulun `kunta_nide` sarakkeeseen `peruste` ja näkyy hakutuloksen lisätiedoissa. |
| `aineisto/hakusanat.csv` | Hakusivun lisähakusanat: `hakusana; kunta; selite; peruste`. Jokaisesta rivistä tulee oma hakukohde muodossa *Pidisjärvi = Nivala (aiempi nimi)*. 16 riviä (lisätty 15.12.2026): kuntahakemiston 11 aiempaa nimeä, joilla haku ei löytänyt mitään (Saarioinen, Prunkkala, Gustaf Adolfs, Kyrkosundsskär, Kakkis, Ylikannus, Alakiiminki, Luonnonmaa, Pidisjärvi, Kuivasmäki, Kulsiala), vanhat pitäjät Nyby, Mäskälä ja Pellosniemi (vastineet tiedostosta `nimivastineet.csv`), Vesulahti → Mikkeli (päätelty hakemiston viittauksesta, ei ohjekirjasta) ja Helsingfors → Helsinki. Tiedosto vaikuttaa vain hakuun, ei kuntien ja niteiden kytkentöihin. |
| `aineisto/nimet_sv_fi.csv` | Kirjan taulukko "Kuntien ruotsinkieliset nimet ja niiden suomenkieliset vastineet" (painetut s. 295–297), 218 nimeä. Tarkistettu sivukuvista; tekstikerroksen tunnistusvirheet korjattu (esim. Krcmoby → Kronoby, Kymlllene → Kymmene). Sarake `hakemiston_kunta` kertoo vastaavan hakemiston kunnan, kun hakemisto käyttää eri nimimuotoa (Lappfjärd → Lapväärtti, Maxmo → Maksmo, Pedersöre → Pietarsaari, Helsinge socken → Helsinki). Jakobstad on Pietarsaaren kaupunki, joka on
luettelossa omana rivinään, joten sillä ei ole hakemiston kuntaa. Haku hyväksyy ruotsinkielisen nimen (`hae.py Pedersöre`, `hae.py Åbo`). |
| `aineisto/vaestoluettelot.csv` | Kirjan s. 269 "Vanhan-Suomen väestöluettelot" (PDF-s. 252), litteroitu sivukuvasta: 43 pitäjäriviä, 5 nidettä (9804, 9805, 9807, 9810, 10084), vuodet 1722, 1723, 1724 ja 1754. `ryhma` = luettelon kohta (vuosi, nide, mikrofilmi), `pitaja_kirjassa` = nimi kirjassa, `kunta_1939` = vastaava kunta. Samannimisistä valitaan tarkenteella: `Pyhäjärvi (Viipurin lääni)`. Koitsanlahti = Parikkala (Digihakemisto: "Koitsanlahti/Parikkala"). Kunnat, joita hakemistossa ei ole, lisätään tietokantaan (`lahde` = `väestöluettelo`): Uukuniemi, Ruskeala, Sortavalan mlk, Salmi, Hiitola, Kurkijoki, Jaakkima, Parikkala. Luettelo ei anna sivunumeroita. |
| `aineisto/henkikirjajaksot.csv` | Pitäjien henkikirjat niteissä 9953 (1743), 9991 (1746), 10075 (1753) ja 10100 (1755) Digihakemiston jaksoluettelon (niteen Asiakirjat-sivun *Jakso*, *Sivunumero* ja *Kuvaus*) mukaan, koottu 15.12.2026: 104 riviä. Lisäksi neljä riviä niteestä 9025a (1799), jonka henkikirja on osin palanut eikä sivunumeroita näy: Kuopion kaupungin (jaksot 21–25) sekä Kuopion (26–99), Iisalmen (101–151) ja Rautalammin (152–176) pitäjien jaksot on tarkistettu niteen kuvista ja Digihakemiston indeksistä 15.12.2026, ja sivusarakkeet ovat tyhjät. `kihlakunta` = ohjekirjan taulukon rivi, `jakso_alku`–`jakso_loppu` = Digihakemiston jaksot, `sivu_alku`–`sivu_loppu` = Digihakemiston sivunumerot (eivät aina vastaa ohjekirjan sivuja; niteessä 9953 ohjekirja käyttää lehtinumeroita), `nimi` = pitäjä nykymuodossa, `nimi_niteessa` = otsikko niteessä, `kunta_1939` = tietokannan kunta (kaupungeilla sama kuin `kihlakunta`), `osa` = vain osa pitäjästä. Kirkkopitäjien osat ovat omina riveinään (esim. Valkealan ja Virolahden kirkkopitäjien kylät Lapveden kihlakunnassa, Joutsenon kirkkopitäjä Ruokolahden alussa). `rakenna_kanta.py` lisää puuttuvat yhteydet (18: Mäntyharju 1743–1755, Rantasalmi, Sulkava ja Puumala 1753 ja 1755, Kerimäki 1743 Savon alinen, Valkeala ja Virolahti) ja puuttuvat niterivit (Haminan ja Lappeenrannan henkikirjat 1746). |
| `aineisto/selkonimet.csv` | Selkeät nimet käyttäjälle: 10 lääniä, hakemiston 63 kihlakuntaa ja taulukoiden 142 rivinimeä. `selkonimi` on Kansallisarkiston arkisto- ja nidenimien mukainen muoto (esim. Pohjoinen khlk → Pohjanmaan pohjoinen voutikunta, Kyminkartanon lääni → Kymenkartanon lääni), `ruotsiksi` nimi sellaisena kuin se esiintyy henkikirjoissa nykyaikaistetulla kirjoitusasulla (esim. Övre Hollola härad, Korsholms norra fögderi), `lahde` nimimuodon lähde (KA:n nidenimi, Digihakemiston kuvaukset tai johdettu). Tarkistettu 13.12.2026. |
| `aineisto/astia_niteet.csv` | Niteen numero → aineistotunnus, Digihakemiston ja Astian osoite, arkisto ja niteen nimike. Koottu 13.12.2026 Digihakemiston läänintilien ja voutikuntien tilien "Asiakirjat"-luetteloista, joissa niteen nimi alkaa Kansallisarkiston numerolla (esim. "8774 Tositekirja (1724-1724)"). 831 / 831 nidettä (834 ennen 15.12.2026 korjattuja ohjekirjan painovirheitä: niteen numerot 7710, 9082 ja 7727 eivät enää ole käytössä). `kytkenta`: `tarkka`, `osissa` (Digihakemistossa nide on jaettu osiin a, b, c, esim. 7344, 7523, 8724, 9255, 10015) tai `ilman kirjainta` (kirjan 9252a–c = Digihakemiston 9252). Ohjekirjan viitteet "ULH konttori Gae 2" (1706) ja "Gae 3" (1707) tarkoittavat Uudenmaan lääninhallituksen konttorin arkiston sarjaa Gae Pääkirjojen tositteet (sarjan vuodet Digihakemistossa 1706–1897), jonka nykyiset niteet alkavat kuitenkin vuodesta 1708. Läänintileissä on vastaavat lisäniteet 8107a Tositekirja (1706) ja 8111a Tositekirja (1707), joten ne on kytketty todennäköisinä vastineina (`kytkenta` = `todennäköinen vastine, ei digitoitu`). Kumpaakaan ei ole digitoitu, ja niitä säilytetään Kansallisarkiston Hämeenlinnan toimipaikassa (Astia 14.12.2026). Hakusivu ja hae.py kertovat tämän tuloksessa. Väestöluettelojen niteet lisätty 14.12.2026 Vanhan Suomen tilejä -arkiston Asiakirjat-luettelosta (10084 on Digihakemistossa kahdessa osassa, 10084a ja 10084b). Asiakirjat-luettelo katkaisee pitkät nimet 60 merkkiin; 78 katkennutta nimeä korjattiin 15.12.2026 niteiden omilta Digihakemiston sivuilta (esim. 9953 Lappeenrannan käskynhaltijakunnan läänintilikirja (1743-1743)). Nimi näkyy hakusivun sarakkeessa *Avaa nide* ja niteen haussa sekä CSV-tulosteiden sarakkeessa *niteen nimi* / `niteen_nimi`. Hakutulos listaa näytettyjen niteiden linkit, ja CSV-tulosteessa ne ovat sarakkeissa `digihakemisto_url` ja `astia_url`. |
| `aineisto/henkikirjat.sqlite` | Tietokanta. Näkymä `v_haku` yhdistää kunnan, vuoden, kihlakunnan ja niteen. Taulun `kunta_nide` sarake `peruste` on `Digihakemisto` lisätyillä yhteyksillä ja `digihakemisto` kertoo pitäjän jaksot; taulun `nide` sarakkeet `sivu_ohjekirjassa` (korjattu sivu) ja `digihakemisto` (kaupungin jaksot); taulu `henkikirjajakso` on `henkikirjajaksot.csv` kunta- ja niteviittauksineen (`lisatty` 1 = kunnan yhteys lisätty, 2 = niterivi lisätty). |
| `ohjelmat/tee_html.py` | Rakentaa hakusivun tietokannasta ja pohjasta. |
| `ohjelmat/hakusivu_pohja.html` | Hakusivun ulkoasu, ohjeet ja JavaScript (ei ulkoisia kirjastoja). |
| `index.html`, `henkikirjat1634-1808.html` | Valmis hakusivu jaettavaksi (`tee_html.py` kirjoittaa saman sivun molemmilla nimillä). Älä muokkaa käsin, vaan muokkaa pohjaa tai CSV-tiedostoja ja aja ohjelmat uudelleen. |

### Päättelysäännöt

1. Kunnan omat kihlakuntajaksot hakemiston kihlakuntasarakkeesta.
2. Emäpitäjä (`ks.`): vuosivälillä merkitty viittaus niinä vuosina, joina kunnalla ei ole omaa jaksoa;
   merkitsemätön viittaus vuosina ennen kunnan ensimmäistä omaa kihlakuntatietoa. `ks. myös` otetaan
   aina mukaan. Ketju seurataan enintään viiden pitäjän syvyyteen.
3. Jos viitattua pitäjää ei ole hakemistossa, käytetään aiempaa nimeä (Oulu → Oulujoki, Saarioinen →
   Akaa), tiedostoa `lisapitajat.csv` ja tiedostoa `nimivastineet.csv`. Muuten kunnalle kirjataan
   huomautus. Kunta, jolla on vain
   aiempi nimi (Kaarlela, Outokumpu), saa tiedot aiemman nimen kautta.
4. Lääni: `Hl` = Uudenmaan ja Hämeen lääni, `Ml` = Kyminkartanon lääni, `Kl` = Kyminkartanon lääni
   1776–1793 ja Savon ja Karjalan lääni 1794–1808. `Vanha-Suomi 1743-1782` ja `1776-1808 Ml` rajaavat
   vain mainitut vuodet, `1776-1808 myös Ml` lisää läänin. `Ml`- ja `Kl`-rajaus koskee vain vuosia
   1776–, koska läänit perustettiin silloin (Juva: `Savon alinen khlk Ml 1686-1808`; ennen korjausta
   15.12.2026 Juvalta puuttuivat henkikirjat 1686–1775). Ilman merkintää Vanhan Suomen niteitä
   käytetään vain, jos kihlakunnalla ei ole sinä vuonna taulukkoa Ruotsin puolella. Jos läänimerkintä
   puuttuu ohjekirjasta ja samanniminen kihlakunta on kahdessa läänissä (Savon ylinen 1794–1808),
   rajaus annetaan tiedostossa `laanitarkenteet.csv`.
5. Hakemiston jaksot päättyvät 1808. Vuoden 1809 niteet (Kyminkartanon lääni) liitetään niihin.
   Jos kihlakunnalle ei jonakin vuonna ole taulukossa riviä omalla nimellään, käytetään tiedoston
   `vuosivastaavuudet.csv` riviä (Pohjanmaa 1642–1653, Äyräpää 1707–1708).
6. Digihakemiston jaksot (`henkikirjajaksot.csv`): jos pitäjä on niteen jaksoluettelossa kihlakunnan
   kohdalla mutta hakemisto ei liitä kuntaa siihen sinä vuonna, yhteys lisätään. Yhteyttä ei lisätä
   kuntiin, jotka on muodostettu pitäjästä myöhemmin. Kunnan riveille kirjataan kunnan omat ja reitin
   (emäpitäjien) jaksot saman niteen samassa kihlakunnassa.

### Linkit Digihakemistoon ja Astiaan

Haku antaa jokaiselle näytetylle niteelle linkin niteen sivulle sekä Digihakemistossa että Astiassa
(sama aineistotunnus, esim. `https://digihakemisto.net/aineisto/1593690643` ja
`https://astia.narc.fi/uusiastia/kortti_aineisto.html?id=1593690643`). Jos Digihakemisto on jakanut
niteen osiin, haku näyttää kaikki osat ja merkitsee osan, jonka sivuväli (f. tai s.) kattaa luettelon
sivun.

Oikea kohta niteestä etsitään luettelon sivunumeron perusteella selaamalla kuvia. Niteistä 9953, 9991,
10075 ja 10100 on lisäksi koottu pitäjien jaksot Digihakemiston jaksoluettelosta ja niteestä 9025a niteen kuvista
(`henkikirjajaksot.csv`).
Kuvatason linkkejä ei koota tarkoituksella: Digihakemiston sisällysluettelot ovat vajaita, ja monessa niteessä niiden
sivunumerot eivät enää täsmää, koska Kansallisarkisto on kuvannut niteet uudelleen ja kuvien järjestys
on muuttunut.

### Rajoitukset

- Kirjan sivujen kattavuus tarkistettu 14.12.2026: kaikki PDF:n sisältösivut ovat aineistossa. Ilman
  tietoja ovat vain alkusivut (sisällys ja johdanto) ja lääniosien otsikkosivut. PDF:stä puuttuvat
  painetut sivut (esim. 10, 68, 136, 222, 234, 248, 270) ovat tyhjiä sivuja otsikkosivujen takana ja
  lääniosien lopussa; jokaisen lääniosan taulukko päättyy läänin viimeiseen vuoteen.
- Henkikirja-sana: kirja kutsuu koko sarjaa henkikirjoiksi, mutta asiakirjat ovat Ruotsin vallan ajan
  manttaaliluetteloita (1634 alkaen myllytullimanttaaliluetteloita), ja Astiassa niteiden nimet ovat
  esim. Tositekirja, Henkikirja, Läänintili-, maa- ja henkikirja tai Henkikirja ja karjaluettelo.
  Hakusivun ohjeissa on tästä selitys.
- Hakusivulla kirjan kolme Pyhäjärveä näkyvät nimillä Pyhäjärvi Ul, Pyhäjärvi Ol ja Pyhäjärvi Vl
  (tietokannassa ja hae.py:ssä nimi on kirjan mukainen Pyhäjärvi).

- Kaikille 502 kunnalle löytyy niteitä, eikä yhdellekään jää huomautusta puuttuvasta emäpitäjästä.
  Vastineet ja lisäpitäjät eivät ole kirjasta, vaan ne on koottu henkikirjojen otsikoista
  (Digihakemisto); perusteet ovat tiedostoissa `nimivastineet.csv` ja `lisapitajat.csv`.
- Pellosniemen kihlakunta otetaan Mikkelistä. Ristiinan alue (aik. osa Pellosniemeä) kuului välillä
  eri kihlakuntaan, ks. Ristiinan oma rivi.
- Uudenmaan ja Hämeen läänin vuodet 1750, 1760, 1770 ja 1781 puuttuvat kirjasta kokonaan (tarkistettu
  sivukuvista: painettu s. 95 päättyy vuoteen 1749 ja s. 96 alkaa vuodesta 1751).
- Muiden Vanhan Suomen niteiden jaksoluetteloita ei ole vielä käyty läpi. Niissä Mäntyharjun, Rantasalmen,
  Sulkavan ja Puumalan Venäjän puoleiset osat sekä Valkealan ja Virolahden kirkkopitäjien kylät ovat
  todennäköisesti samoin Lapveden tai Jääsken kihlakunnan kohdalla, vaikka kuntahakemisto ei sitä kerro.
- Vanhan Suomen väestöluetteloiden pitäjistä myöhemmin erotettuja Laatokan Karjalan kuntia (esim.
  Suistamo, Impilahti, Lumivaara, Saari, Simpele) ei ole yhdistetty, koska kirja ei kerro niiden emäpitäjiä.
- Tornion seudun ja Lapin kuntia (esim. Alatornio, Ylitornio, Karunki, Kolari, Kittilä, Sodankylä,
  Inari, Kuusamo) ei ole hakemistossa. Luettelon rivit löytyvät hauilla `--rivi Tornio` ja `--rivi Lappi`.
- Kaupunkien omat rivit haetaan nimellä. Viapori, rykmentit 1678 ja Turun akatemia 1805 löytyvät
  `--rivi`-haulla.
- Hakemisto ei kerro kaikkia jakoja. Esimerkiksi osa Valkealasta on Digihakemiston mukaan 1720-luvulla
  myös Lappeen kihlakunnan henkikirjassa, vaikka hakemisto antaa vuodesta 1722 vain Kymin kihlakunnan.

