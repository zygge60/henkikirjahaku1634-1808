#!/usr/bin/env python3
"""
Rakentaa SQLite-tietokannan aineisto/henkikirjat.sqlite CSV-tiedostoista. Tietokanta rakennetaan
aina kokonaan uudelleen, joten korjaukset tehdään CSV-tiedostoihin.

Lähteet:
  aineisto/nide.csv                  päätaulukot
  aineisto/hakemisto_teksti.csv      kuntahakemiston litterointi
  aineisto/hakemisto.csv             hakemiston suhteet (jasenna_hakemisto.py)
  aineisto/kihlakunta_vastaavuus.csv hakemiston kihlakunta -> taulukon rivinimi; ensisijaisuus 2 = käytetään
                                     vain, jos ensisijaisia rivejä ei ole (jakamaton kihlakunta)
  aineisto/vuosivastaavuudet.csv     taulukon rivi, jota käytetään yksittäisenä vuonna, kun hakemiston
                                     kihlakunnalle ei sinä vuonna ole riviä omalla nimellään (Pohjanmaan
                                     rivejä vuosilta 1642-1653); sarake hakemiston_vuosi: kunnan kihlakunta
                                     luetaan hakemiston toisesta vuodesta, kun jakso päättyy hakemistossa
                                     aiemmin kuin taulukossa (Äyräpää 1707-1708); sarake pitaja: erillinen
                                     pitäjän rivi kytketään kihlakunnan rivin lisäksi kuntiin, joiden reitissä
                                     pitäjä on (Kajaanin pit. 1650); huomautus näkyy
                                     hakutuloksen lisätiedoissa; vapaaehtoinen
  aineisto/taulukkonimet.csv         taulukoiden rivinimet ja niiden tyyppi (kihlakunta/kaupunki/muu)
  aineisto/lisapitajat.csv           vanhat hallintopitäjät (Tennilä, Uusikylä), joita hakemistossa ei ole
                                     omana rivinään: kihlakuntajaksot ja perusteet; vapaaehtoinen
  aineisto/laanitarkenteet.csv       läänirajaus hakemiston kihlakuntajaksolle, jolta läänimerkintä puuttuu
                                     ohjekirjasta (Mikkeli ja Mäntyharju 1776-1808); huomautus näkyy kunnan
                                     kuvauksessa; vapaaehtoinen
  aineisto/nimivastineet.csv         käsin lisätyt vastineet hakemiston viittauksille, joita hakemistossa
                                     ei ole (esim. Salo -> Saloinen, Nyby -> Uusikylä); selite näkyy
                                     hakutuloksen reitissä; vapaaehtoinen
  aineisto/nimet_sv_fi.csv           kirjan ruotsi-suomi-nimitaulukko (s. 295-297) ja vastaava hakemiston kunta
  aineisto/hakusanat.csv             hakusivun lisähakusanat: kunnan aiempi nimi, vanha pitäjä, kaupungin
                                     ruotsinkielinen nimi (esim. Pidisjärvi -> Nivala); vapaaehtoinen
  aineisto/selkonimet.csv            läänien, kihlakuntien ja taulukon rivien nimet Kansallisarkiston
                                     nimimuodoin sekä ruotsinkieliset nimet
  aineisto/astia_niteet.csv          niteen numero -> aineistotunnus, Digihakemiston ja Astian osoite (koottu
                                     Digihakemiston läänintilien Asiakirjat-luetteloista)
  aineisto/vaestoluettelot.csv       kirjan s. 269 Vanhan Suomen väestöluettelot: pitäjä kirjassa -> vuoden 1939
                                     kunta; kunnat, joita hakemistossa ei ole, lisätään (lahde 'väestöluettelo')
  aineisto/henkikirjajaksot.csv      pitäjien henkikirjat niteissä Digihakemiston jaksoluettelon mukaan (niteet
                                     9953, 9991, 10075, 10100 ja 9025a); vapaaehtoinen

Taulut:
  nide                  päätaulukoiden rivit; tulkitut arvot (korjaukset huomioitu) omissa sarakkeissaan
  kunta, hakemisto      kuntahakemisto
  kihlakunta_vastaavuus, taulukkonimi, astia_nide
  kunta_nide            valmiiksi laskettu haku: kunta (1939) -> vuosi -> hakemiston kihlakunta -> nide.
                        reitti kertoo, minkä emäpitäjän kautta tieto on saatu. nide_id on tyhjä, jos
                        kihlakunta on tiedossa mutta luettelossa ei ole sille nidettä sinä vuonna.
  kunta_huomautus       esim. viittaukset pitäjiin, joita hakemistossa ei ole, ja lisätyt läänirajaukset
  vaestoluettelo        Vanhan Suomen väestöluettelot (s. 269) pitäjittäin ja kunnittain
  henkikirjajakso       Digihakemiston jaksot pitäjittäin (henkikirjajaksot.csv); kunta_jarjestys ja nide_id
                        kertovat, mihin kuntaan ja ohjekirjan riviin jakso liittyy; lisatty = 1, jos kunnan yhteys
                        kihlakuntaan lisättiin, 2, jos ohjekirjasta puuttuva niterivi lisättiin
Näkymä v_haku yhdistää kunta_nide-, kunta- ja nide-taulut.

Kunnan kihlakunnat vuosittain:
  1. Kunnan omat kihlakuntajaksot (hakemiston kihlakuntasarake).
  2. Emäpitäjien (ks.) jaksot: vuosivälillä merkitty viittaus niinä vuosina, joina omaa jaksoa ei ole;
     merkitsemätön viittaus vuosina ennen kunnan ensimmäistä omaa kihlakuntatietoa. 'ks. myös' lisätään
     aina. Jos viitattua pitäjää ei ole hakemistossa, käytetään aiempaa nimeä (Oulu -> Oulujoki,
     Saarioinen -> Akaa); muuten kunnalle kirjataan huomautus. Kunta, jolla on vain aiempi nimi
     (Kaarlela, Outokumpu), saa tiedot aiemman nimen kautta.
  3. Läänin rajaus: Hl = Uudenmaan ja Hämeen, Ml = Kyminkartanon, Kl = Kyminkartanon (1776-1793) tai
     Savon ja Karjalan lääni (1794-); 'Vanha-Suomi 1743-1782' ja '1776-1808 Ml' rajaavat vain mainitut
     vuodet, '1776-1808 myös Ml' lisää läänin. Ml- ja Kl-rajaus koskee vain vuosia 1776-, sillä läänit
     perustettiin 1776 (Juva: 'Savon alinen khlk Ml 1686-1808'). Ilman rajausta Vanhan Suomen niteitä
     käytetään vain, jos kihlakunnalla ei ole sinä vuonna muuta taulukkoa (vuosiväli taulukkonimet.csv:stä).
  4. Hakemiston jaksot päättyvät 1808; vuoden 1809 niteet (Kyminkartanon lääni) liitetään niihin.
  5. Digihakemiston jaksot (henkikirjajaksot.csv): jos kunta on niteen jaksoluettelossa kihlakunnan kohdalla,
     mutta hakemisto ei liitä sitä tähän kihlakuntaan sinä vuonna, yhteys lisätään (kunta_nide.peruste =
     'Digihakemisto'). Jos ohjekirjassa ei ole riviä lainkaan (Haminan ja Lappeenrannan henkikirjat 1746),
     lisätään niterivi (nide.lahde 'Digihakemisto (ei ohjekirjassa)'). Kunnan rivin sarakkeeseen
     digihakemisto kirjataan jaksot, joissa kunnan tai sen emäpitäjän henkikirja on.
Kaupunkien omat rivit (Turku, Oulu, Helsinki ...) haetaan suoraan nide-taulusta (hae.py).

Ajo projektin juuresta:
  python3 ohjelmat/rakenna_kanta.py
"""
import csv
import os
import re
import sqlite3
import sys

OHJELMAKANSIO = os.path.dirname(os.path.abspath(__file__))
OCR = os.path.normpath(os.path.join(OHJELMAKANSIO, ".."))
TULOKSET = os.path.join(OCR, "aineisto")
KANTA = os.path.join(TULOKSET, "henkikirjat.sqlite")

ENSIMMAINEN, VIIMEINEN = 1634, 1809
LAANIT = {"Tl": "Turun ja Porin lääni", "Hl": "Uudenmaan ja Hämeen lääni", "Ml": "Kyminkartanon lääni",
          "Kl": "Savon ja Karjalan lääni", "Vanha-Suomi": "Vanha-Suomi"}
VS = "Vanha-Suomi"
# Samannimiset kunnat: viittaava kunta -> oikea kohde
MONIKASITTEISET = {("Kanneljärvi", "Uusikirkko"): "Uusikirkko Vl", ("Kuolemanjärvi", "Uusikirkko"): "Uusikirkko Vl",
                   ("Terijoki", "Uusikirkko"): "Uusikirkko Vl", ("Pyhämaa", "Uusikirkko"): "Uusikirkko Tl",
                   ("Pyhäranta", "Uusikirkko"): "Uusikirkko Tl", ("Uusikaupunki", "Uusikirkko"): "Uusikirkko Tl"}


def lue(polku):
    return list(csv.DictReader(open(polku, encoding="utf-8"), delimiter=";"))


def korjattu(korjaus, kentta):
    """korjaus-sarakkeesta kentän arvo: ('9364', varma) tai (None, None)."""
    for osa in korjaus.split(";"):
        osa = osa.strip()
        if osa.startswith(kentta + " "):
            arvo = osa[len(kentta) + 1:].strip()
            varma = "(todennäköinen)" not in arvo
            return arvo.replace("(todennäköinen)", "").strip(), varma
    return None, None


def filmisarja(filmi):
    m = re.match(r"^([A-Z]{2})\s", filmi or "")
    return m.group(1) if m else ""


# ------------------------------------------------------------------ hakemiston jaksot

def vuosivali(a, l):
    """Hakemiston vuosiväli. Hakemisto päättyy vuoteen 1808; vuoden 1809 niteet (Kyminkartanon lääni)
    liitetään jaksoihin, jotka päättyvät 1808."""
    loppu = int(l) if l else VIIMEINEN
    if loppu == 1808:
        loppu = VIIMEINEN
    return (int(a) if a else ENSIMMAINEN, loppu)


def laanit_lyhenteesta(lyh, vuosi):
    """Hakemiston lääninlyhenne -> taulukoiden lääni(t) vuonna vuosi."""
    if lyh in ("Ml", "Kl") and vuosi < 1776:   # läänit perustettiin 1776: aiemmin ei rajausta
        return set()
    if lyh == "Kl":   # Kuopion lääni: 1776-1793 Kymenkartanon ja Savon lääni, 1794- Savon ja Karjalan lääni
        return {"Kyminkartanon lääni"} if vuosi < 1794 else {"Savon ja Karjalan lääni"}
    return {LAANIT[lyh]}


def laanirajaukset(suhde):
    """Lista (alku, loppu, {lyhenteet}, lisäävä) jakson läänirajauksille."""
    alku, loppu = vuosivali(suhde["alkuvuosi"], suhde["loppuvuosi"])
    rajat = []
    lyh = set(re.findall(r"\b(Tl|Hl|Ml|Kl)\b", suhde["laani"]))
    if lyh:
        rajat.append((alku, loppu, lyh, False))
    for t in [x.strip() for x in suhde["tarkenne"].split(";") if x.strip()]:
        m = re.search(r"(\d{4})-(\d{4})", t)
        if not m:
            continue
        a, l = vuosivali(m.group(1), m.group(2))
        lyh = set(re.findall(r"\b(Tl|Hl|Ml|Kl)\b", t))
        if "Vanha-Suomi" in t:
            lyh.add("Vanha-Suomi")
        if lyh:
            rajat.append((a, l, lyh, "myös" in t))
    return rajat


def sallitut_laanit(rajat, vuosi):
    """(perus, lisä): perus None = ei rajausta (oletussääntö), muuten joukko läänejä; lisä = aina mukaan."""
    perus, lisa = None, set()
    for a, l, lyhenteet, lisaava in rajat:
        if a <= vuosi <= l:
            laanit = set()
            for x in lyhenteet:
                laanit |= laanit_lyhenteesta(x, vuosi)
            if not laanit:
                continue
            if lisaava:
                lisa |= laanit
            else:
                perus = (perus or set()) | laanit
    return perus, lisa


class Hakemisto:
    def __init__(self, kunnat, suhteet, nimivastineet=()):
        self.kunnat = {int(k["jarjestys"]): k for k in kunnat}
        self.suhteet = {}
        for s in suhteet:
            self.suhteet.setdefault(int(s["jarjestys"]), []).append(s)
        self.nimi = {}
        for j, k in self.kunnat.items():
            self.nimi.setdefault(k["kunta"], []).append(j)
            perus = re.sub(r"\s+(Tl|Hl|Vl)$", "", k["kunta"])
            if perus != k["kunta"]:
                self.nimi.setdefault(perus, []).append(j)
        # aiempi nimi -> nykyinen kunta (esim. Oulu -> Oulujoki, Saarioinen -> Akaa)
        self.aiempi = {}
        for s in suhteet:
            if s["suhde"] == "aiempi_nimi":
                self.aiempi.setdefault(s["kohde"], int(s["jarjestys"]))
        self.vastine = {v["viitattu_nimi"]: v["hakemiston_kunta"] for v in nimivastineet}
        self.vastine_selite = {v["viitattu_nimi"]: (v.get("selite") or "").strip() for v in nimivastineet}
        self.huomautukset = {}

    def kohde(self, kunta, kohde):
        """Palauttaa (järjestysnumero, selite) tai (None, None)."""
        if (kunta, kohde) in MONIKASITTEISET:
            kohde = MONIKASITTEISET[(kunta, kohde)]
        ehdokkaat = self.nimi.get(kohde) or self.nimi.get(re.sub(r"\s+(Tl|Hl|Vl)$", "", kohde))
        if ehdokkaat:
            return ehdokkaat[0], ""
        if kohde in self.aiempi:
            j = self.aiempi[kohde]
            return j, "%s (= %s, aik. nimi)" % (kohde, self.kunnat[j]["kunta"])
        if kohde in self.vastine and self.vastine[kohde] in self.nimi:
            selite = self.vastine_selite.get(kohde) or "%s (kirjassa %s)" % (self.vastine[kohde], kohde)
            return self.nimi[self.vastine[kohde]][0], selite
        return None, None

    def jaksot(self, j, vuosi, reitti=(), syvyys=0):
        """Palauttaa listan (hakemiston_kihlakunta, osa, rajat, reitti) kunnalle j vuonna vuosi.
        reitti on tuple selitteitä (kunnan nimi tai 'X = Y (aik. nimi)')."""
        if syvyys > 4 or any(isinstance(x, int) and x == j for x in reitti):
            return []
        reitti = reitti + (j,)
        suhteet = self.suhteet.get(j, [])
        omat_kaikki = [s for s in suhteet if s["suhde"] == "kihlakunta"]
        ensimmainen_oma = min((vuosivali(s["alkuvuosi"], s["loppuvuosi"])[0] for s in omat_kaikki), default=None)
        omat, viittaukset = [], []
        for s in omat_kaikki:
            a, l = vuosivali(s["alkuvuosi"], s["loppuvuosi"])
            if a <= vuosi <= l:
                omat.append((s["kohde"], s["osa"], laanirajaukset(s), reitti))
        viittaavat = [s for s in suhteet if s["suhde"] in ("emapitaja", "viittaus")]
        if not omat_kaikki and not viittaavat:
            # vain aiempi nimi, esim. Kaarlela (aik. Kokkola), Outokumpu (aik. Kuusjärvi)
            viittaavat = [dict(s, suhde="aiempi") for s in suhteet if s["suhde"] == "aiempi_nimi"]
        for s in viittaavat:
            lisaava = s["suhde"] == "viittaus" or "ks. myös" in s["tarkenne"]
            if s["alkuvuosi"] or s["loppuvuosi"]:
                a, l = vuosivali(s["alkuvuosi"], s["loppuvuosi"])
                if not a <= vuosi <= l:
                    continue
                if omat and not lisaava:
                    continue
            elif not lisaava and ensimmainen_oma is not None and vuosi >= ensimmainen_oma:
                # vuosiväliltään merkitsemätön emäpitäjä koskee aikaa ennen kunnan omaa kihlakuntatietoa
                continue
            kohde, selite = self.kohde(self.kunnat[j]["kunta"], s["kohde"])
            if kohde is None:
                self.huomautukset.setdefault(reitti[0], set()).add(
                    "Viittaus %s: pitäjää ei ole hakemistossa, joten sen kautta kulkevaa kihlakuntaa ei voitu "
                    "päätellä." % s["kohde"])
                continue
            uusi_reitti = reitti + ((selite,) if selite else ())
            for hk, osa, rajat, r in self.jaksot(kohde, vuosi, uusi_reitti, syvyys + 1):
                viittaukset.append((hk, "osa" if (osa or s["osa"]) else "", rajat, r))
        return omat + viittaukset


# ------------------------------------------------------------------ pääohjelma

def jaksoteksti(osat):
    """[(nimi, alku, loppu)] -> 'Digihakemisto: Lappee jaksoissa 443–446, Lapveden kirkkopitäjän kylät jaksossa 450'"""
    return "Digihakemisto: " + ", ".join(
        "%s jaksossa %d" % (n, a) if a == b else "%s jaksoissa %d–%d" % (n, a, b) for n, a, b in osat)


def digihakemiston_jaksot(c, hak, kn_rivit, taulukoksi):
    """Lukee henkikirjajaksot.csv:n, lisää puuttuvat kunta–nide-yhteydet ja niterivit sekä kirjaa kunnan
    riveille jaksot. kn_rivit: kunta_nide-rivit listoina [j, vuosi, hk, osa, reitti, raja, nide_id, peruste,
    digihakemisto]; lista päivitetään paikallaan."""
    polku = os.path.join(TULOKSET, "henkikirjajaksot.csv")
    if not os.path.exists(polku):
        return None
    jaksot = lue(polku)
    kunta_nimella = {}
    for j, k in hak.kunnat.items():
        kunta_nimella.setdefault(k["kunta"], []).append(j)
    nide_laani = dict(c.execute("SELECT id, laani FROM nide"))
    tilasto = {"jaksoja": len(jaksot), "niteet": [], "lisatyt": [], "uudet_niteet": []}
    for i, r in enumerate(jaksot, 1):
        vuosi, kihl, nro = int(r["vuosi"]), r["kihlakunta"], r["niteen_no"]
        if nro not in tilasto["niteet"]:
            tilasto["niteet"].append(nro)
        ids = [x[0] for x in c.execute("SELECT id FROM nide WHERE vuosi=? AND niteen_no_tulkittu=? AND "
                                       "kihlakunta_tulkittu=? ORDER BY id", (vuosi, nro, kihl))]
        lisatty = 0
        if not ids:
            # Ohjekirjassa ei ole riviä (esim. Haminan henkikirja 1746): lisätään niterivi saman niteen
            # muiden rivien taulukkoon. Niteen sivu on Digihakemiston numeroinnin mukainen.
            laani = c.execute("SELECT laani FROM nide WHERE vuosi=? AND niteen_no_tulkittu=? ORDER BY id",
                              (vuosi, nro)).fetchone()
            if not laani or not c.execute("SELECT 1 FROM taulukkonimi WHERE laani=? AND taulukon_nimi=?",
                                          (laani[0], kihl)).fetchone():
                sys.exit("henkikirjajaksot.csv rivi %d: riviä %r ei voi lisätä niteelle %s" % (i + 1, kihl, nro))
            nid = c.execute("SELECT MAX(id) FROM nide").fetchone()[0] + 1
            c.execute("INSERT INTO nide VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                nid, laani[0], kihl, kihl, vuosi, nro, nro, 1, r["sivu_alku"], "", "",
                "Digihakemisto (ei ohjekirjassa)", "", "", "", "", None, None, None, "", ""))
            nide_laani[nid] = laani[0]
            ids = [nid]
            lisatty = 2
            tilasto["uudet_niteet"].append("%s %d (%s)" % (kihl, vuosi, nro))
        j, nide_id = None, ids[0]
        kaupunki = r["kunta_1939"] == kihl
        if r["kunta_1939"] and not kaupunki:
            ehdokkaat = kunta_nimella.get(r["kunta_1939"], [])
            if len(ehdokkaat) != 1:
                sys.exit("henkikirjajaksot.csv rivi %d: kuntaa %r ei löydy yksiselitteisesti" % (i + 1, r["kunta_1939"]))
            j = ehdokkaat[0]
            omat = [x for x in kn_rivit if x[0] == j and x[1] == vuosi]
            loytyi = [x[6] for x in omat if x[6] in ids]
            if loytyi:
                nide_id = loytyi[0]
            else:
                hk = kihl + " khlk"
                if hk not in taulukoksi:
                    sys.exit("henkikirjajaksot.csv rivi %d: kihlakunnalle %r ei ole hakemiston nimeä" % (i + 1, kihl))
                # sama taulukko kuin kunnan muilla riveillä sinä vuonna, muuten Vanha Suomi
                laanit = {nide_laani.get(x[6]) for x in omat if x[6]}
                nide_id = next((x for x in ids if nide_laani[x] in laanit), None) or \
                    next((x for x in ids if nide_laani[x] == VS), ids[0])
                kn_rivit[:] = [x for x in kn_rivit if not (x[0] == j and x[1] == vuosi and x[2] == hk and x[6] is None)]
                kn_rivit.append([j, vuosi, hk, "osa" if r["osa"] else "", hak.kunnat[j]["kunta"], "", nide_id,
                                 "Digihakemisto", ""])
                lisatty = 1
                tilasto["lisatyt"].append("%s %d (%s)" % (r["kunta_1939"], vuosi, r["kihlakunta"]))
        c.execute("INSERT INTO henkikirjajakso VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            i, nro, vuosi, kihl, int(r["jakso_alku"]), int(r["jakso_loppu"]), r["sivu_alku"], r["sivu_loppu"],
            r["nimi"], r["nimi_niteessa"], r["kunta_1939"], r["osa"], r["huom"], j, nide_id, lisatty))

    # Jaksot kunnan riveille: kunnan omat ja reitin (emäpitäjien) pitäjät saman niteen samassa kihlakunnassa
    per = {}
    for r in c.execute("SELECT * FROM henkikirjajakso ORDER BY jakso_alku, id").fetchall():
        per.setdefault((r[2], r[1], r[3]), []).append(r)   # (vuosi, nide, kihlakunta)
    tiedot = {r[0]: (r[1], r[2], r[3]) for r in c.execute("SELECT id, vuosi, niteen_no_tulkittu, kihlakunta_tulkittu "
                                                           "FROM nide")}
    for x in kn_rivit:
        if x[6] is None:
            continue
        osat = per.get(tiedot[x[6]], [])
        if not osat:
            continue
        nimet = {re.sub(r" \(.*\)$", "", n) for n in x[4].split(" → ")}
        osumat = [(r[8], r[4], r[5]) for r in osat if r[10] in nimet]
        if osumat:
            x[8] = jaksoteksti(osumat)
    # Kaupungit: jaksot niterivin sarakkeeseen digihakemisto
    for (vuosi, nro, kihl), osat in per.items():
        kaup = [(r[8], r[4], r[5]) for r in osat if r[10] == kihl]
        if kaup:
            c.execute("UPDATE nide SET digihakemisto=? WHERE vuosi=? AND niteen_no_tulkittu=? AND kihlakunta_tulkittu=?",
                      (jaksoteksti(kaup), vuosi, nro, kihl))
    return tilasto


def main():
    tarvittavat = ["aineisto/nide.csv", "aineisto/hakemisto_teksti.csv", "aineisto/hakemisto.csv",
                   "aineisto/kihlakunta_vastaavuus.csv", "aineisto/taulukkonimet.csv"]
    for t in tarvittavat:
        if not os.path.exists(os.path.join(OCR, t)):
            sys.exit("Puuttuu: %s" % t)
    nide = lue(os.path.join(TULOKSET, "nide.csv"))
    kunnat = lue(os.path.join(TULOKSET, "hakemisto_teksti.csv"))
    for i, k in enumerate(kunnat, 1):
        k["jarjestys"] = i
        k["lahde"] = "hakemisto"
    hakemiston_kuntia = len(kunnat)
    suhteet = lue(os.path.join(TULOKSET, "hakemisto.csv"))
    # Lisäpitäjät: vanhat hallintopitäjät, joihin hakemisto viittaa mutta joita siinä ei ole omana rivinään
    lisa_polku = os.path.join(TULOKSET, "lisapitajat.csv")
    if os.path.exists(lisa_polku):
        lisat = {}
        for r in lue(lisa_polku):
            lisat.setdefault(r["pitaja"], []).append(r)
        for nimi, rivit in lisat.items():
            j = 1000 + len(kunnat) - hakemiston_kuntia + 1
            teksti = ", / ".join("%s%s %s-%s" % ("osa " if r["osa"] else "", r["kihlakunta"],
                                                  r["alkuvuosi"], r["loppuvuosi"]) + (" " + r["laani"] if r["laani"]
                                                                                      else "") for r in rivit)
            kunnat.append({"jarjestys": j, "kunta": nimi, "emapitaja": "", "kihlakunta": teksti,
                           "painettu_sivu": "", "pdf_sivu": "", "lahde": "lisätty",
                           "huom": "Vanha pitäjä, jota ei ole kirjan hakemistossa; kihlakunnat tiedostosta "
                                   "lisapitajat.csv."})
            for r in rivit:
                suhteet.append({"jarjestys": str(j), "kunta": nimi, "suhde": "kihlakunta", "kohde": r["kihlakunta"],
                                "alkuvuosi": r["alkuvuosi"], "loppuvuosi": r["loppuvuosi"], "osa": r["osa"],
                                "laani": r["laani"], "tarkenne": r["tarkenne"], "painettu_sivu": "", "pdf_sivu": "",
                                "huom": r["peruste"]})
    # Läänitarkenteet: läänirajaus kihlakuntajaksolle, jolta läänimerkintä puuttuu painetusta hakemistosta
    tarkenteet = []   # (kunnan järjestysnumero, huomautus kunnan kuvaukseen)
    tark_polku = os.path.join(TULOKSET, "laanitarkenteet.csv")
    if os.path.exists(tark_polku):
        for r in lue(tark_polku):
            if r["laani"] not in LAANIT:
                sys.exit("laanitarkenteet.csv: tuntematon läänin lyhenne %s (%s)" % (r["laani"], r["kunta"]))
            osumat = []
            for s in suhteet:
                if s["kunta"] == r["kunta"] and s["suhde"] == "kihlakunta" and s["kohde"] == r["kihlakunta"]:
                    a, l = vuosivali(s["alkuvuosi"], s["loppuvuosi"])
                    if a <= int(r["alkuvuosi"]) and vuosivali(r["alkuvuosi"], r["loppuvuosi"])[1] <= l:
                        osumat.append(s)
            if len(osumat) != 1:
                sys.exit("laanitarkenteet.csv: %s, %s %s-%s: hakemistossa on %d sopivaa jaksoa (pitää olla 1)" % (
                    r["kunta"], r["kihlakunta"], r["alkuvuosi"], r["loppuvuosi"], len(osumat)))
            s = osumat[0]
            lisays = "%s-%s %s" % (r["alkuvuosi"], r["loppuvuosi"], r["laani"])
            s["tarkenne"] = (s["tarkenne"] + "; " if s["tarkenne"] else "") + lisays
            s["huom"] = (s["huom"] + " " if s["huom"] else "") + ("Läänirajaus %s ei ole ohjekirjasta, vaan "
                                                                  "tiedostosta laanitarkenteet.csv." % lisays)
            if r["huomautus"]:
                tarkenteet.append((int(s["jarjestys"]), r["huomautus"]))
    # Vuosivastaavuudet: taulukon rivi yksittäisenä vuonna, kun kihlakunnalle ei ole riviä omalla nimellään
    vuosivastaavuus = {}   # (hakemiston kihlakunta, vuosi) -> [(taulukon nimi, huomautus)]
    siirretyt = {}         # vuosi -> [(hakemiston kihlakunta, hakemiston vuosi, taulukon nimi, huomautus)]
    pitajarivit = {}       # (hakemiston kihlakunta, vuosi) -> [(taulukon nimi, pitäjä, huomautus)]
    vv_polku = os.path.join(TULOKSET, "vuosivastaavuudet.csv")
    if os.path.exists(vv_polku):
        for r in lue(vv_polku):
            hv = (r.get("hakemiston_vuosi") or "").strip()
            if (r.get("pitaja") or "").strip():   # erillinen pitäjän rivi kihlakunnan rivin lisäksi
                pitajarivit.setdefault((r["hakemiston_kihlakunta"], int(r["vuosi"])), []).append(
                    (r["taulukon_nimi"], r["pitaja"].strip(), r["huomautus"]))
            elif hv and int(hv) != int(r["vuosi"]):   # kihlakunta hakemiston toisesta vuodesta
                siirretyt.setdefault(int(r["vuosi"]), []).append(
                    (r["hakemiston_kihlakunta"], int(hv), r["taulukon_nimi"], r["huomautus"]))
            else:
                vuosivastaavuus.setdefault((r["hakemiston_kihlakunta"], int(r["vuosi"])), []).append(
                    (r["taulukon_nimi"], r["huomautus"]))
    vastaavuus = lue(os.path.join(TULOKSET, "kihlakunta_vastaavuus.csv"))
    taulukkonimet = lue(os.path.join(TULOKSET, "taulukkonimet.csv"))
    nimivastineet = lue(os.path.join(TULOKSET, "nimivastineet.csv")) if os.path.exists(
        os.path.join(TULOKSET, "nimivastineet.csv")) else []
    astia = lue(os.path.join(TULOKSET, "astia_niteet.csv")) if os.path.exists(
        os.path.join(TULOKSET, "astia_niteet.csv")) else []

    if os.path.exists(KANTA):
        os.remove(KANTA)
    db = sqlite3.connect(KANTA)
    c = db.cursor()
    c.executescript("""
    CREATE TABLE nide (id INTEGER PRIMARY KEY, laani TEXT, kihlakunta TEXT, kihlakunta_tulkittu TEXT,
        vuosi INTEGER, niteen_no TEXT, niteen_no_tulkittu TEXT, niteen_no_varma INTEGER, sivu TEXT,
        filmin_no TEXT, filmisarja TEXT, lahde TEXT, korjaus TEXT, alaviite TEXT, huom TEXT, tarkistettu TEXT,
        painettu_sivu INTEGER, pdf_sivu INTEGER, rivi INTEGER, sivu_ohjekirjassa TEXT, digihakemisto TEXT);
    CREATE TABLE kunta (jarjestys INTEGER PRIMARY KEY, kunta TEXT, emapitaja_teksti TEXT, kihlakunta_teksti TEXT,
        painettu_sivu INTEGER, pdf_sivu INTEGER, huom TEXT, lahde TEXT);
    CREATE TABLE hakemisto (jarjestys INTEGER, kunta TEXT, suhde TEXT, kohde TEXT, alkuvuosi INTEGER,
        loppuvuosi INTEGER, osa TEXT, laani TEXT, tarkenne TEXT, painettu_sivu INTEGER, huom TEXT);
    CREATE TABLE kihlakunta_vastaavuus (hakemiston_kihlakunta TEXT, taulukon_nimi TEXT, laani TEXT,
        ensisijaisuus INTEGER, huom TEXT);
    CREATE TABLE taulukkonimi (laani TEXT, taulukon_nimi TEXT, tyyppi TEXT, normalisoitu TEXT,
        ensimmainen_vuosi INTEGER, viimeinen_vuosi INTEGER, riveja INTEGER, huom TEXT);
    CREATE TABLE astia_nide (niteen_no TEXT, aineistoId TEXT, digihakemisto_url TEXT, astia_url TEXT, arkisto TEXT,
        nimike TEXT, kytkenta TEXT, lahde TEXT);
    CREATE TABLE kunta_nide (kunta_jarjestys INTEGER, vuosi INTEGER, hakemiston_kihlakunta TEXT, osa TEXT,
        reitti TEXT, laanirajaus TEXT, nide_id INTEGER, peruste TEXT, digihakemisto TEXT);
    CREATE TABLE henkikirjajakso (id INTEGER PRIMARY KEY, niteen_no TEXT, vuosi INTEGER, kihlakunta TEXT,
        jakso_alku INTEGER, jakso_loppu INTEGER, sivu_alku TEXT, sivu_loppu TEXT, nimi TEXT, nimi_niteessa TEXT,
        kunta_1939 TEXT, osa TEXT, huom TEXT, kunta_jarjestys INTEGER, nide_id INTEGER, lisatty INTEGER);
    CREATE TABLE kunta_huomautus (kunta_jarjestys INTEGER, teksti TEXT);
    CREATE TABLE nimi_sv_fi (ruotsiksi TEXT, suomeksi TEXT, hakemiston_kunta TEXT, painettu_sivu INTEGER,
        pdf_sivu INTEGER, huom TEXT);
    CREATE TABLE hakusana (hakusana TEXT, kunta TEXT, selite TEXT, peruste TEXT);
    CREATE TABLE selkonimi (laji TEXT, kirjan_nimi TEXT, selkonimi TEXT, ruotsiksi TEXT, arkisto_tai_laani TEXT,
        vuodet TEXT, huom TEXT, lahde TEXT);
    CREATE TABLE vaestoluettelo (id INTEGER PRIMARY KEY, ryhma INTEGER, vuosi INTEGER, niteen_no TEXT,
        filmin_no TEXT, pitaja_kirjassa TEXT, osa TEXT, kunta_jarjestys INTEGER, huom TEXT, painettu_sivu INTEGER,
        pdf_sivu INTEGER);
    """)

    for i, r in enumerate(nide, 1):
        kihl, _ = korjattu(r["korjaus"], "kihlakunta")
        nro, varma = korjattu(r["korjaus"], "niteen_no")
        sivu, _ = korjattu(r["korjaus"], "sivu")   # ohjekirjan sivunumeron painovirhe (korjausloki.csv)
        c.execute("INSERT INTO nide VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            i, r["laani"], r["kihlakunta"], kihl or r["kihlakunta"], int(r["vuosi"]), r["niteen_no"],
            nro or r["niteen_no"], 1 if (varma is None or varma) else 0, sivu or r["sivu"], r["filmin_no"],
            filmisarja(r["filmin_no"]),
            "Kansallisarkisto, läänintilit" if r["niteen_no"] else "vain filmi (ei niteen numeroa)",
            r["korjaus"], r["alaviite"], r["huom"], r["tarkistettu"], int(r["painettu_sivu"] or 0),
            int(r["pdf_sivu"]), int(r["rivi"]), r["sivu"] if sivu else "", ""))
    for k in kunnat:
        c.execute("INSERT INTO kunta VALUES (?,?,?,?,?,?,?,?)", (k["jarjestys"], k["kunta"], k["emapitaja"],
                  k["kihlakunta"], int(k["painettu_sivu"]) if k["painettu_sivu"] else None,
                  int(k["pdf_sivu"]) if k["pdf_sivu"] else None, k["huom"], k["lahde"]))
    for s in suhteet:
        c.execute("INSERT INTO hakemisto VALUES (?,?,?,?,?,?,?,?,?,?,?)", (int(s["jarjestys"]), s["kunta"],
                  s["suhde"], s["kohde"], int(s["alkuvuosi"]) if s["alkuvuosi"] else None,
                  int(s["loppuvuosi"]) if s["loppuvuosi"] else None, s["osa"], s["laani"], s["tarkenne"],
                  int(s["painettu_sivu"]) if s["painettu_sivu"] else None, s["huom"]))
    sv_polku = os.path.join(TULOKSET, "nimet_sv_fi.csv")
    if os.path.exists(sv_polku):
        c.executemany("INSERT INTO nimi_sv_fi VALUES (?,?,?,?,?,?)",
                      [(r["ruotsiksi"], r["suomeksi"], r["hakemiston_kunta"], int(r["painettu_sivu"]),
                        int(r["pdf_sivu"]), r["huom"]) for r in lue(sv_polku)])
    hs_polku = os.path.join(TULOKSET, "hakusanat.csv")
    if os.path.exists(hs_polku):
        kuntanimet = {k["kunta"] for k in kunnat}
        for r in lue(hs_polku):
            if r["kunta"] not in kuntanimet:
                sys.exit("hakusanat.csv: kuntaa %s ei ole hakemistossa (hakusana %s)" % (r["kunta"], r["hakusana"]))
            c.execute("INSERT INTO hakusana VALUES (?,?,?,?)", (r["hakusana"], r["kunta"], r["selite"], r["peruste"]))
    sn_polku = os.path.join(TULOKSET, "selkonimet.csv")
    if os.path.exists(sn_polku):
        c.executemany("INSERT INTO selkonimi VALUES (?,?,?,?,?,?,?,?)",
                      [(r["laji"], r["kirjan_nimi"], r["selkonimi"], r["ruotsiksi"], r["arkisto_tai_laani"],
                        r["vuodet"], r["huom"], r["lahde"]) for r in lue(sn_polku)])
    c.executemany("INSERT INTO kihlakunta_vastaavuus VALUES (?,?,?,?,?)",
                  [(v["hakemiston_kihlakunta"], v["taulukon_nimi"], v["laani"], int(v["ensisijaisuus"] or 1),
                    v["huom"]) for v in vastaavuus])
    c.executemany("INSERT INTO taulukkonimi VALUES (?,?,?,?,?,?,?,?)",
                  [(t["laani"], t["taulukon_nimi"], t["tyyppi"], t["normalisoitu"], int(t["ensimmainen_vuosi"]),
                    int(t["viimeinen_vuosi"]), int(t["riveja"]), t["huom"]) for t in taulukkonimet])
    c.executemany("INSERT INTO astia_nide VALUES (?,?,?,?,?,?,?,?)",
                  [(a["niteen_no"], a["aineistoId"], a["digihakemisto_url"],
                    a.get("astia_url") or "https://astia.narc.fi/uusiastia/kortti_aineisto.html?id=" + a["aineistoId"],
                    a.get("arkisto", ""), a["nimike"], a.get("kytkenta", ""), a["lahde"]) for a in astia])

    # Haku valmiiksi: (taulukon nimi, vuosi) -> [(nide_id, lääni)]
    indeksi = {}
    for nid, laani, kihl, vuosi in c.execute("SELECT id, laani, kihlakunta_tulkittu, vuosi FROM nide"):
        indeksi.setdefault((kihl, vuosi), []).append((nid, laani))
    # taulukon nimen vuosijaksot muissa kuin Vanhan Suomen taulukoissa
    ei_vs_jaksot = {}
    for t in taulukkonimet:
        if t["laani"] != VS:
            ei_vs_jaksot.setdefault(t["taulukon_nimi"], []).append(
                (int(t["ensimmainen_vuosi"]), int(t["viimeinen_vuosi"])))
    taulukoksi = {}   # hakemiston kihlakunta -> {ensisijaisuus: [taulukon nimet]}
    for v in vastaavuus:
        taulukoksi.setdefault(v["hakemiston_kihlakunta"], {}).setdefault(int(v["ensisijaisuus"] or 1), []).append(
            v["taulukon_nimi"])

    for hk, v, nimi in [(hk, v, nimi) for (hk, v), lista in vuosivastaavuus.items() for nimi, _ in lista] + \
            [(hk, v, nimi) for v, lista in siirretyt.items() for hk, _, nimi, _ in lista] + \
            [(hk, v, nimi) for (hk, v), lista in pitajarivit.items() for nimi, _, _ in lista]:
        if hk not in taulukoksi:
            sys.exit("vuosivastaavuudet.csv: tuntematon hakemiston kihlakunta %s" % hk)
        if not indeksi.get((nimi, v)):
            sys.exit("vuosivastaavuudet.csv: taulukoissa ei ole riviä %s vuonna %d" % (nimi, v))

    hak = Hakemisto(kunnat, suhteet, nimivastineet)
    for lista in pitajarivit.values():
        for _, pitaja, _ in lista:
            if len(hak.nimi.get(pitaja) or []) != 1:
                sys.exit("vuosivastaavuudet.csv: pitäjää %s ei ole hakemistossa yksikäsitteisesti" % pitaja)
    rivit, puuttuvat_vastineet = [], set()
    vv_perusteet = {}   # (kunta, vuosi, nide_id) -> huomautus (vuosivastaavuudet.csv)
    for j, k in hak.kunnat.items():
        for vuosi in range(ENSIMMAINEN, VIIMEINEN + 1):
            # jaksot: (kihlakunta, osa, rajat, reitti, hakemiston vuosi, siirretty vastaavuus tai None)
            jaksot = [x + (vuosi, None) for x in hak.jaksot(j, vuosi)]
            for hk0, hv, nimi, huomautus in siirretyt.get(vuosi, []):
                jaksot += [x + (hv, (nimi, huomautus)) for x in hak.jaksot(j, hv) if x[0] == hk0]
            for hk, osa, rajat, reitti, hv, siirto in jaksot:
                tasot = taulukoksi.get(hk)
                if not tasot:
                    puuttuvat_vastineet.add(hk)
                    continue
                perus, lisa = sallitut_laanit(rajat, hv)
                valitut = []
                if siirto:   # taulukon rivi nimetään tiedostossa; kihlakunta on hakemiston vuodelta hv
                    valitut = [e for e in indeksi.get((siirto[0], vuosi), [])
                               if (e[1] in perus | lisa if perus is not None else e[1] != VS)]
                    for e in valitut:
                        vv_perusteet[(j, vuosi, e[0])] = siirto[1]
                for taso in ([] if siirto else sorted(tasot)):
                    ehdokkaat = [(nid, laani) for n in tasot[taso] for nid, laani in indeksi.get((n, vuosi), [])]
                    if perus is not None:
                        valitut = [e for e in ehdokkaat if e[1] in perus | lisa]
                    else:
                        # Vanhan Suomen niteet vain, jos kihlakunnalla ei ole muuta taulukkoa sinä vuonna
                        ruotsin_puoli = any(a <= vuosi <= b for n in tasot[taso] for a, b in ei_vs_jaksot.get(n, []))
                        valitut = [e for e in ehdokkaat if (e[1] != VS) == ruotsin_puoli]
                        valitut += [e for e in ehdokkaat if e[1] in lisa and e not in valitut]
                    if valitut:
                        break
                if not valitut and not siirto:   # vuosikohtainen vastaavuus (vuosivastaavuudet.csv)
                    for nimi, huomautus in vuosivastaavuus.get((hk, vuosi), []):
                        for e in indeksi.get((nimi, vuosi), []):
                            if (perus is None or e[1] in perus | lisa) and e not in valitut:
                                valitut.append(e)
                                vv_perusteet[(j, vuosi, e[0])] = huomautus
                for nimi, pitaja, huomautus in ([] if siirto else pitajarivit.get((hk, vuosi), [])):
                    if hak.nimi[pitaja][0] in reitti:   # kunta itse tai sen emäpitäjä
                        for e in indeksi.get((nimi, vuosi), []):
                            if e not in valitut:
                                valitut.append(e)
                                vv_perusteet[(j, vuosi, e[0])] = huomautus
                osat, ohita = [], False
                for x in reitti:   # selite 'Oulu (= Oulujoki, aik. nimi)' korvaa seuraavan kunnan nimen
                    if isinstance(x, str):
                        osat.append(x)
                        ohita = True
                    elif ohita:
                        ohita = False
                    else:
                        osat.append(hak.kunnat[x]["kunta"] + (" (vanha pitäjä)" if hak.kunnat[x].get("lahde") ==
                                                              "lisätty" else ""))
                reittiteksti = " → ".join(osat)
                rajateksti = ", ".join(sorted((perus or set()) | lisa))
                for nid, _ in valitut:
                    rivit.append((j, vuosi, hk, osa, reittiteksti, rajateksti, nid))
                if not valitut and not siirto:   # kihlakunta tiedossa, mutta luettelossa ei nidettä tälle vuodelle
                    rivit.append((j, vuosi, hk, osa, reittiteksti, rajateksti, None))
    # poista kaksoiskappaleet (sama nide samalle kunnalle ja vuodelle eri reittejä)
    nahty, uniikit = set(), []
    for r in rivit:
        avain = (r[0], r[1], r[6], r[4])
        if avain not in nahty:
            nahty.add(avain)
            uniikit.append(list(r) + [vv_perusteet.get((r[0], r[1], r[6]), ""), ""])   # peruste, digihakemisto
    hj_tilasto = digihakemiston_jaksot(c, hak, uniikit, taulukoksi)
    c.executemany("INSERT INTO kunta_nide VALUES (?,?,?,?,?,?,?,?,?)", uniikit)
    for j, tekstit in hak.huomautukset.items():
        for t in sorted(tekstit):
            c.execute("INSERT INTO kunta_huomautus VALUES (?,?)", (j, t))
    for j, t in tarkenteet:
        c.execute("INSERT INTO kunta_huomautus VALUES (?,?)", (j, t))
    c.executescript("""
    CREATE INDEX i_kn ON kunta_nide(kunta_jarjestys, vuosi);
    CREATE INDEX i_nide ON nide(kihlakunta_tulkittu, vuosi);
    CREATE INDEX i_kunta ON kunta(kunta);
    CREATE VIEW v_haku AS
      SELECT k.kunta, kn.vuosi, kn.hakemiston_kihlakunta, kn.osa, kn.reitti, kn.laanirajaus,
             n.laani, n.kihlakunta_tulkittu AS taulukon_rivi, n.niteen_no, n.niteen_no_tulkittu, n.niteen_no_varma,
             n.sivu, n.filmin_no, n.lahde, n.korjaus, n.alaviite, n.huom, n.painettu_sivu, n.pdf_sivu,
             n.sivu_ohjekirjassa, kn.peruste, kn.digihakemisto,
             (SELECT group_concat(a.digihakemisto_url, ' ') FROM astia_nide a
               WHERE a.niteen_no = n.niteen_no_tulkittu) AS digihakemisto_url,
             (SELECT group_concat(a.astia_url, ' ') FROM astia_nide a
               WHERE a.niteen_no = n.niteen_no_tulkittu) AS astia_url,
             (SELECT group_concat(a.nimike, '; ') FROM astia_nide a
               WHERE a.niteen_no = n.niteen_no_tulkittu) AS niteen_nimi
      FROM kunta_nide kn JOIN kunta k ON k.jarjestys = kn.kunta_jarjestys LEFT JOIN nide n ON n.id = kn.nide_id;
    CREATE INDEX i_astia ON astia_nide(niteen_no);
    """)
    # Vanhan Suomen väestöluettelot (s. 269). Kunta haetaan nimellä; 'Pyhäjärvi (Viipurin lääni)' valitsee
    # samannimisistä sen, jonka hakemistotiedoissa tarkenteen ensimmäinen sana esiintyy.
    vl_polku = os.path.join(TULOKSET, "vaestoluettelot.csv")
    vl_lisatyt = []
    if os.path.exists(vl_polku):
        uusi_j = 2000
        for i, r in enumerate(lue(vl_polku), 1):
            nimi, tarkenne = re.match(r"^(.*?)(?: \((.*)\))?$", r["kunta_1939"]).groups()
            ehdokkaat = c.execute("SELECT jarjestys, kihlakunta_teksti, huom FROM kunta WHERE kunta=?", (nimi,)).fetchall()
            if tarkenne and len(ehdokkaat) > 1:
                sana = tarkenne.split()[0]
                ehdokkaat = [e for e in ehdokkaat if sana in (e[1] or "") + " " + (e[2] or "")]
            if len(ehdokkaat) > 1:
                sys.exit("vaestoluettelot.csv: kunta %r on monikäsitteinen; lisää tarkenne" % r["kunta_1939"])
            if ehdokkaat:
                j = ehdokkaat[0][0]
            else:
                uusi_j += 1
                j = uusi_j
                c.execute("INSERT INTO kunta VALUES (?,?,?,?,?,?,?,?)", (
                    j, nimi, "", "", None, None, "Ei kirjan kuntahakemistossa; luettelossa vain Vanhan Suomen "
                    "väestöluettelo (s. 269).", "väestöluettelo"))
                vl_lisatyt.append(nimi)
            c.execute("INSERT INTO vaestoluettelo VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
                i, int(r["ryhma"]), int(r["vuosi"]), r["niteen_no"], r["filmin_no"], r["pitaja_kirjassa"], r["osa"],
                j, r["huom"], int(r["painettu_sivu"]), int(r["pdf_sivu"])))
    db.commit()
    nide_n = c.execute("SELECT COUNT(*) FROM nide").fetchone()[0]
    kn = c.execute("SELECT COUNT(*) FROM kunta_nide WHERE nide_id IS NOT NULL").fetchone()[0]
    kunnat_tuloksin = c.execute("SELECT COUNT(DISTINCT kunta_jarjestys) FROM kunta_nide WHERE nide_id IS NOT NULL"
                                " AND kunta_jarjestys < 1000").fetchone()[0]
    kayttamatta = c.execute("SELECT COUNT(*) FROM nide WHERE id NOT IN (SELECT nide_id FROM kunta_nide WHERE nide_id IS NOT NULL)").fetchone()[0]
    print("Tietokanta %s" % os.path.relpath(KANTA, OCR))
    print("  niteitä (taulukkorivejä) %d, kuntia %d, lisäpitäjiä %d, kunta–vuosi–nide-yhteyksiä %d" % (
        nide_n, hakemiston_kuntia, len(kunnat) - hakemiston_kuntia, kn))
    print("  kuntia, joille löytyi niteitä: %d / %d" % (kunnat_tuloksin, hakemiston_kuntia))
    print("  taulukkorivejä, joihin mikään kunta ei viittaa: %d (kaupungit, Tornion seutu ym.)" % kayttamatta)
    if puuttuvat_vastineet:
        print("  VAROITUS: hakemiston kihlakunnilta puuttuu vastine: %s" % ", ".join(sorted(puuttuvat_vastineet)))
    print("  kuntahuomautuksia %d" % c.execute("SELECT COUNT(*) FROM kunta_huomautus").fetchone()[0])
    vl = c.execute("SELECT COUNT(*), COUNT(DISTINCT niteen_no), COUNT(DISTINCT kunta_jarjestys) FROM vaestoluettelo").fetchone()
    if vl[0]:
        print("  Vanhan Suomen väestöluetteloita (s. 269): %d pitäjäriviä, %d nidettä, %d kuntaa; lisätyt kunnat: %s" % (
            vl[0], vl[1], vl[2], ", ".join(vl_lisatyt) or "–"))
    ilman = c.execute("SELECT COUNT(DISTINCT niteen_no_tulkittu) FROM nide WHERE niteen_no_tulkittu != '' AND "
                      "niteen_no_tulkittu NOT IN (SELECT niteen_no FROM astia_nide)").fetchone()[0]
    kaikki = c.execute("SELECT COUNT(DISTINCT niteen_no_tulkittu) FROM nide WHERE niteen_no_tulkittu != ''").fetchone()[0]
    print("  niteitä, joille on Digihakemiston linkki: %d / %d" % (kaikki - ilman, kaikki))
    if hj_tilasto:
        print("  Digihakemiston henkikirjajaksoja %d (niteet %s); lisätyt yhteydet %d: %s" % (
            hj_tilasto["jaksoja"], ", ".join(hj_tilasto["niteet"]), len(hj_tilasto["lisatyt"]),
            ", ".join(hj_tilasto["lisatyt"]) or "–"))
        if hj_tilasto["uudet_niteet"]:
            print("  niterivit, joita ohjekirjassa ei ole: %s" % ", ".join(hj_tilasto["uudet_niteet"]))
    db.close()


if __name__ == "__main__":
    main()
