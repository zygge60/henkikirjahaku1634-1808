# Henkikirjat 1634–1808: haku kunnan, kihlakunnan tai niteen numeron perusteella

Tämä hakukone on tehty Kansallisarkiston (silloisen Valtionarkiston) vanhasta ohjekirjasta
[*Luettelo henkikirjamikrofilmien käyttökopioista 1634–1808*](https://portti.kansallisarkisto.fi/__attachments/a_af677dd0b59493e43f36402f9814a32821aa077dd927064efa2d2d90e809d297/henkikirjamikrofilmien_kaytt%C3%B6kopiot-compressed.pdf?cb=de046ff8a55d09a07933e5471d3f4bc1)
(2. painos 1989). Ohjekirjan taulukot ja kuntahakemisto on muutettu hakukoneeksi.

**Versio 1.1** (15.12.2026). Muutokset edelliseen versioon ovat luvussa [Muutokset](#muutokset).

Ohjekirja laadittiin aikanaan kertomaan, miltä mikrofilmirullalta kunkin kaupungin ja kihlakunnan
henkikirjat löytyvät. Se soveltuu kuitenkin edelleen henkikirjojen etsimiseen Kansallisarkiston
kokoelmista, sillä se kertoo myös läänintilien niteen numeron ja sivun, jolta henkikirja alkaa. Niteet
ovat nykyään digitoituina Kansallisarkiston [Astia](https://astia.narc.fi/)-palvelussa, ja hakukone antaa
jokaiselle niteelle linkin Astiaan ja [Digihakemistoon](https://digihakemisto.net/).

## Käyttö

Avaa tiedosto [`henkikirjat1634-1808.html`](henkikirjat1634-1808.html) tai [`index.html`](index.html)
selaimessa; ne ovat sama hakusivu. Sivu on yksi tiedosto, johon koko aineisto on upotettu; se ei tarvitse
asennuksia, ja sen voi tallentaa omalle koneelle (kuvaavampi nimi `henkikirjat1634-1808.html` on tätä varten). Kun repositoriossa on
otettu käyttöön GitHub Pages (haara `main`, kansio `/`), sivu toimii suoraan repositorion
verkko-osoitteessa. Verkkoyhteyttä tarvitaan vain Astian, Digihakemiston ja ohjekirjan PDF:n linkkeihin.

Hakukenttään voi kirjoittaa

- **kunnan nimen** vuoden 1939 kuntajaon mukaan (myös ruotsinkielinen nimi tai kaupunki): tulos kertoo
  vuosittain, missä kihlakunnassa ja läänissä pitäjä oli, missä niteessä kihlakunnan henkikirja on ja
  miltä niteen sivulta se alkaa
- **kihlakunnan tai voutikunnan nimen**: tulos kertoo, mitkä kunnat siihen kuuluivat ja minä vuosina
- **niteen numeron**: tulos kertoo, minkä kihlakuntien ja kuntien henkikirjat niteessä on.

Haun voi rajata vuosiin, ja sivulla on aakkoselliset luettelot kunnista sekä kihlakunnista ja
voutikunnista. Tuloksen voi ladata CSV-tiedostona.

**Huomaa sivunumerot:** ohjekirjan sivunumero kertoo, miltä niteen sivulta kihlakunnan henkikirja
alkaa, ei kunnan tai pitäjän kohtaa, sillä pitäjät ovat henkikirjassa peräkkäin. Digihakemistossa niteen
sivunumerot eivät välttämättä pidä paikkaansa. Selaa siksi nidettä ohjekirjan ilmoittamasta sivusta
eteenpäin, kunnes löydät pitäjän otsikon.

Sivun ohjeissa kerrotaan tarkemmin, mitä Ruotsin vallan ajan henkikirjat ovat, miten henkikirja löytyy
niteestä ja mitä tulosten merkinnät tarkoittavat.

## Sisältö

| Kansio tai tiedosto | Sisältö |
|---|---|
| `henkikirjat1634-1808.html`, `index.html` | Valmis hakusivu kahdella nimellä (tiedostot ovat samat; `index.html` on GitHub Pagesia varten). |
| `README.md`, `LICENSE`, `LICENSE-DATA` | Tämä kuvaus ja lisenssit. |
| `aineisto/nide.csv` | Ohjekirjan päätaulukot (6 583 riviä): lääni, kihlakunta tai kaupunki, vuosi, niteen numero, niteen sivu, mikrofilmin numero, painovirheiden korjaukset ja alaviitteet. |
| `aineisto/hakemisto_teksti.csv` | Ohjekirjan kuntahakemisto (502 kuntaa) sanatarkasti litteroituna. |
| `aineisto/hakemisto.csv` | Kuntahakemisto jäsennettynä suhteiksi (kihlakunta, emäpitäjä, aiempi nimi). |
| `aineisto/nimet_sv_fi.csv` | Ohjekirjan taulukko kuntien ruotsinkielisistä nimistä ja niiden suomenkielisistä vastineista. |
| `aineisto/hakusanat.csv` | Hakusivun lisähakusanat, jotka eivät ole ohjekirjan nimitaulukossa: kuntien aiemmat nimet (esim. Pidisjärvi → Nivala), vanhat pitäjät (Pellosniemi → Mikkeli) ja Helsingfors. |
| `aineisto/vaestoluettelot.csv` | Ohjekirjan Vanhan Suomen väestöluettelot (s. 269) pitäjittäin. |
| `aineisto/henkikirjajaksot.csv` | Pitäjien henkikirjojen jaksot niteissä 9953, 9991, 10075 ja 10100 Digihakemiston jaksoluettelon mukaan sekä niteessä 9025a niteen kuvista tarkistettuna (ei ohjekirjasta). |
| `aineisto/laanitarkenteet.csv` | Läänirajaukset kuntahakemiston kihlakuntajaksoille, joilta läänimerkintä puuttuu ohjekirjasta (Mikkeli ja Mäntyharju 1776–1808), perusteineen (ei ohjekirjasta). |
| `aineisto/vuosivastaavuudet.csv` | Taulukon rivi, jota käytetään yksittäisenä vuonna, kun kuntahakemiston kihlakunnalle ei sinä vuonna ole riviä omalla nimellään (Pohjanmaan rivejä vuosilta 1642–1653, joiden nimi poikkeaa kuntahakemiston kihlakunnasta) kun kihlakunnan jakso päättyy kuntahakemistossa aiemmin kuin taulukossa (Äyräpää 1707–1708) tai kun taulukossa on erillinen pitäjän rivi (Kajaanin pit. 1650), perusteineen. |
| `aineisto/korjaukset.csv`, `aineisto/korjausloki.csv` | Tekstintunnistuksen jälkeen tehdyt korjaukset perusteineen. |
| `aineisto/` muut CSV-tiedostot | Tietokannan apuaineistot: kihlakuntien vastaavuudet, Kansallisarkiston käyttämät selkeät nimet (selkonimet), vanhojen pitäjien vastineet sekä niteiden linkit Astiaan ja Digihakemistoon. |
| `aineisto/henkikirjat.sqlite` | SQLite-tietokanta, josta hakusivu on rakennettu. Näkymä `v_haku` yhdistää kunnan, vuoden, kihlakunnan ja niteen. |
| `ohjelmat/` | Ohjelmat tietokannan ja hakusivun rakentamiseen (`rakenna_kanta.py`, `tee_html.py`, `jasenna_hakemisto.py`, sivupohja `hakusivu_pohja.html`) sekä komentorivihaku `hae.py`. |
| `ohjeet/tekninen-kuvaus.md` | Tekninen kuvaus: tiedostojen sarakkeet, päättelysäännöt ja rajoitukset. |

## Tietojen rakentaminen uudelleen

Korjaukset tehdään CSV-tiedostoihin, minkä jälkeen tietokanta ja hakusivu rakennetaan uudelleen.
Ohjelmat tarvitsevat vain Pythonin (3.8 tai uudempi) vakiokirjaston. Komennot ajetaan projektin juuresta:

```
python3 ohjelmat/jasenna_hakemisto.py   # vain, jos hakemisto_teksti.csv:tä on muutettu
python3 ohjelmat/rakenna_kanta.py
python3 ohjelmat/tee_html.py
```

Komentorivihaku:

```
python3 ohjelmat/hae.py Valkeala --vuodet 1720-1730
python3 ohjelmat/hae.py Borgå
python3 ohjelmat/hae.py --rivi Tornio
python3 ohjelmat/hae.py Valkeala --csv valkeala.csv
```

## Aineiston synty ja luotettavuus

- Ohjekirjan taulukot luettiin sivukuvista tekstintunnistuksella kahteen kertaan kahdella eri
  kielimallilla (Claude Opus ja Claude Sonnet). Erot, epävarmat luennat ja muodoltaan poikkeavat arvot
  tarkistettiin sivukuvista. Kuntahakemisto ja muut taulukot on litteroitu sivukuvista.
- Ohjekirjan painovirheet on korjattu ja merkitty; alkuperäinen painettu arvo on säilytetty.
  Todennäköiset, Astiasta varmistamattomat korjaukset on merkitty kysymysmerkillä.
- Niteiden linkit Astiaan ja Digihakemistoon on koottu Digihakemiston niteluetteloista 13.–14.12.2026.
- Vanhan Suomen niteistä 9953 (1743), 9991 (1746), 10075 (1753) ja 10100 (1755) on koottu pitäjien
  jaksot Digihakemiston jaksoluetteloista 15.12.2026. Niiden perusteella on lisätty kuntia, joita
  ohjekirjan kuntahakemisto ei liitä kyseiseen kihlakuntaan (esim. Mäntyharjun, Rantasalmen, Sulkavan ja
  Puumalan Venäjän puoleiset osat), sekä Haminan ja Lappeenrannan henkikirjat 1746, jotka puuttuvat
  ohjekirjasta. Lisäykset on merkitty hakutuloksiin.
- Niteen 9025a (1799) henkikirja on osin palanut, eikä sivunumeroita näy. Kuopion kaupungin sekä Kuopion,
  Iisalmen ja Rautalammin pitäjien jaksot on tarkistettu niteen kuvista ja Digihakemiston indeksistä
  15.12.2026 ja merkitty hakutuloksiin.
- Kihlakuntien, voutikuntien ja läänien nimet esitetään Kansallisarkiston arkisto- ja nidenimien
  mukaisina, ja ohjekirjan oma nimimuoto näkyy rinnalla.
- Ohjekirjan kuntahakemisto on tehty vuoden 1939 kuntajaon mukaan eikä kerro kaikkia pitäjien osia;
  kylien siirrot pitäjien välillä tekevät tarkan vastaavuuden mahdottomaksi. Rajoitukset on kuvattu
  hakusivun ohjeissa ja tiedostossa `ohjeet/tekninen-kuvaus.md`.

## Lähteet

- *Luettelo henkikirjamikrofilmien käyttökopioista 1634–1808.* Valtionarkisto, 2. painos 1989.
  Kansallisarkisto, [PDF](https://portti.kansallisarkisto.fi/__attachments/a_af677dd0b59493e43f36402f9814a32821aa077dd927064efa2d2d90e809d297/henkikirjamikrofilmien_kaytt%C3%B6kopiot-compressed.pdf?cb=de046ff8a55d09a07933e5471d3f4bc1).
- Kansallisarkisto: [Astia](https://astia.narc.fi/) ja aineisto-opas
  [Henkikirjat](https://portti.kansallisarkisto.fi/arkistojen-portti/henkikirjat).
- [Digihakemisto](https://digihakemisto.net/).

## Lisenssi

- **Ohjelmakoodi** (kansio `ohjelmat/` ja hakusivun JavaScript) on lisensoitu
  [MIT-lisenssillä](LICENSE).
- **Aineisto** (kansio `aineisto/` ja hakusivuun upotettu aineisto) sekä ohjeet on lisensoitu
  [Creative Commons Nimeä 4.0 Kansainvälinen (CC BY 4.0)](LICENSE-DATA) -lisenssillä.

Aineisto perustuu Valtionarkiston ohjekirjaan *Luettelo henkikirjamikrofilmien käyttökopioista
1634–1808* (2. painos 1989) sekä Kansallisarkiston Astia- ja Digihakemisto-palvelujen tietoihin.
Ohjekirjan PDF ei sisälly julkaisuun.

Kun käytät aineistoa, mainitse lähde esimerkiksi näin:

> Jari Aro: Henkikirjat 1634–1808 -hakukone (CC BY 4.0). Perustuu Valtionarkiston ohjekirjaan
> *Luettelo henkikirjamikrofilmien käyttökopioista 1634–1808* (2. painos 1989).

## Muutokset

### Versio 1.1 (15.12.2026)

Aineisto

- Ohjekirjan painovirheitä korjattu niteistä tarkistettuna: 16 rivillä niteen numero oli väärä
  (esim. Masku 1780: 7710 → 7711, Pohjanmaan kaupungit 1707: 9246 → 9246b). Korjaukset perusteineen ovat
  tiedostossa `aineisto/korjausloki.csv`; ohjekirjan painettu numero näkyy edelleen hakutuloksessa.
- Osiin jaetut niteet 7314 (1670) ja 7564 (1750): molemmat osat on linkitetty, ja oikea osa on merkitty.
- Nide 9025a (1799, osin palanut, ei sivunumeroita): Kuopion kaupungin sekä Kuopion, Iisalmen ja
  Rautalammin pitäjien jaksot.
- Pohjanmaa 1642–1653: ohjekirjan rivit on kytketty kuntiin, joilta ne puuttuivat, koska taulukon rivin
  nimi poikkesi kuntahakemiston kihlakunnasta (`aineisto/vuosivastaavuudet.csv`). Samoin Äyräpään
  kihlakunta 1707–1708 ja Kajaanin pitäjä 1650.
- Mikkeli, Anttola, Hirvensalmi, Mäntyharju ja Pertunmaa 1794–1808: ylimääräinen Savon ja Karjalan läänin
  rivi poistettu (`aineisto/laanitarkenteet.csv`).
- Niteen näkymässä Savon ylinen, keskinen ja alinen kihlakunta näkyvät oikeilla nimillään.

Haku ja käyttöliittymä

- Hakusanoina toimivat myös ohjekirjan nimitaulukon suomenkieliset nimet (Lapinjärvi, Luoto, Maksamaa,
  Kristiinankaupunki), kuntien aiemmat nimet ja vanhat pitäjät (Pidisjärvi, Pellosniemi) sekä Helsingfors
  (`aineisto/hakusanat.csv`). Ehdotusten järjestystä on parannettu.
- Rajattu vuosiväli näkyy tuloksen yläpuolella, ja linkki *Näytä kaikki vuodet* poistaa rajauksen. Osoite
  ilman vuosia näyttää koko vuosivälin.
- Virheellinen tai katkennut linkki näyttää viestin eikä tyhjää sivua.
- Harmailla riveillä näkyy lääni, kun kihlakunnan jakso on rajattu lääniin.
- Taulukon otsikkorivi pysyy näkyvissä vieritettäessä (leveä näyttö). Puhelimella lääni näkyy kihlakunnan
  nimen alla, jotta niteen sivu ja linkit mahtuvat paremmin näkyviin.
- Vuosikenttään kirjoitettu vuosi vaikuttaa heti.

## Tekijä

Jari Aro
jari.t.aro at gmail.com
