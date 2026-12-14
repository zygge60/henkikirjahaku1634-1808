#!/usr/bin/env python3
"""
Kuntahakemiston (painetut s. 271–294) jäsennys.

Lähtötieto: aineisto/hakemisto_teksti.csv – hakemisto litteroituna sanatarkasti, yksi rivi per kunta:
  kunta; emapitaja; kihlakunta; painettu_sivu; pdf_sivu; huom
Solun painetut rivinvaihdot on merkitty ' / '. Litterointivirheet korjataan tähän tiedostoon, ja
jäsennys ajetaan uudelleen.

Tulos: aineisto/hakemisto.csv – yksi rivi per suhde:
  jarjestys   kunnan järjestysnumero hakemistossa (erottaa samannimiset, esim. kolme Pyhäjärveä)
  kunta       kunta v. 1939 kuntajaon mukaan
  suhde       kihlakunta | emapitaja | aiempi_nimi | viittaus
              (viittaus = kihlakuntasarakkeen 'osa ks. X' tai 'ks. myös X')
  kohde       kihlakunta tai lääni painetussa muodossa (esim. 'Sääksmäen alinen khlk',
              'Viipurin lääni') tai kunta/pitäjä
  alkuvuosi, loppuvuosi   tyhjä = rajaamaton (painettu esim. '-1775')
  osa         'osa', jos vain osa kunnasta
  laani       läänin lyhenne, jos painettu (Tl, Hl, Ml, Kl)
  tarkenne    sulkeissa painettu lisätieto, esim. '1776-1808 myös Ml', 'Vanha-Suomi 1743-1782'
  painettu_sivu, pdf_sivu, huom

Lisäksi aineisto/hakemisto_tarkistus.txt: viittaukset pitäjiin, joita hakemistossa ei ole
(vanhat emäpitäjät), epätavalliset vuodet ja aakkosjärjestyksen poikkeamat.

Ajo projektin juuresta:
  python3 ohjelmat/jasenna_hakemisto.py
"""
import csv
import os
import re
import sys

OHJELMAKANSIO = os.path.dirname(os.path.abspath(__file__))
OCR = os.path.normpath(os.path.join(OHJELMAKANSIO, ".."))
TULOKSET = os.path.join(OCR, "aineisto")
SISAAN = os.path.join(TULOKSET, "hakemisto_teksti.csv")
ULOS = os.path.join(TULOKSET, "hakemisto.csv")
RAPORTTI = os.path.join(TULOKSET, "hakemisto_tarkistus.txt")

SARAKKEET = ["jarjestys", "kunta", "suhde", "kohde", "alkuvuosi", "loppuvuosi", "osa", "laani", "tarkenne",
             "painettu_sivu", "pdf_sivu", "huom"]
LAANI = r"(?:Tl|Hl|Ml|Kl|Vl)"
VUODET = re.compile(r"(?P<a>\d{4})?\s*-\s*(?P<l>\d{4})?|(?P<y>\d{4})")


def vuodet(teksti):
    """'1634-1639' -> ('1634','1639'); '-1775' -> ('','1775'); '1772' -> ('1772','1772')."""
    m = VUODET.fullmatch(teksti.strip())
    if not m:
        return None
    if m.group("y"):
        return m.group("y"), m.group("y")
    return m.group("a") or "", m.group("l") or ""


def rivit_yhteen(solu):
    return re.sub(r"\s+", " ", solu.replace(" / ", " ")).strip()


# ------------------------------------------------------------------ kihlakuntasarake

RE_JAKSO = re.compile(r"^(?P<osa>osa\s+)?(?P<nimi>.*?)\s*(?P<laani>%s(?:\s+ja\s+%s)?)?\s*"
                      r"(?P<v>(?:\d{4})?\s*-\s*(?:\d{4})?|\d{4})?$" % (LAANI, LAANI))


def jasenna_kihlakunnat(solu):
    """Palauttaa listan dict: suhde, kohde, alkuvuosi, loppuvuosi, osa, laani, tarkenne."""
    tulos, edellinen, osa_seuraavaan = [], None, False
    for osa in re.split(r"(\([^)]*\))", solu):
        if osa.startswith("("):
            sis = osa[1:-1].strip()
            if edellinen is not None:
                edellinen["tarkenne"] = (edellinen["tarkenne"] + "; " if edellinen["tarkenne"] else "") + sis
            continue
        for seg in re.split(r",|/", osa):
            seg = seg.strip()
            if not seg:
                continue
            if seg == "osa":
                osa_seuraavaan = True
                continue
            m = re.match(r"^(osa\s+)?ks\.\s+(.+)$", seg)
            if m:
                tulos.append({"suhde": "viittaus", "kohde": m.group(2).strip(), "alkuvuosi": "", "loppuvuosi": "",
                              "osa": "osa" if (m.group(1) or osa_seuraavaan) else "", "laani": "", "tarkenne": ""})
                osa_seuraavaan = False
                continue
            m = RE_JAKSO.match(seg)
            nimi = m.group("nimi").strip() if m else seg
            v = vuodet(m.group("v")) if m and m.group("v") else ("", "")
            if not nimi and edellinen is not None and not (edellinen["alkuvuosi"] or edellinen["loppuvuosi"]):
                edellinen["alkuvuosi"], edellinen["loppuvuosi"] = v      # vuodet seuraavalla rivillä
                continue
            if not nimi and edellinen is not None:      # pelkkä vuosiväli: sama kihlakunta toisen kerran
                uusi = dict(edellinen, alkuvuosi=v[0], loppuvuosi=v[1], tarkenne="")
                tulos.append(uusi)
                edellinen = uusi
                continue
            uusi = {"suhde": "kihlakunta", "kohde": nimi, "alkuvuosi": v[0], "loppuvuosi": v[1],
                    "osa": "osa" if ((m and m.group("osa")) or osa_seuraavaan) else "",
                    "laani": (m.group("laani") or "") if m else "", "tarkenne": ""}
            osa_seuraavaan = False
            tulos.append(uusi)
            edellinen = uusi
    return tulos


# ------------------------------------------------------------------ emäpitäjäsarake

def jasenna_emapitajat(solu):
    tulos = []
    teksti = rivit_yhteen(solu)
    # Erityistapaukset
    m = re.fullmatch(r"aik\. osa (\w+)", teksti)
    if m:
        nimi = m.group(1)
        perusmuoto = {"Pellosniemeä": "Pellosniemi"}.get(nimi, nimi)
        return [{"suhde": "emapitaja", "kohde": perusmuoto, "alkuvuosi": "", "loppuvuosi": "", "osa": "osa",
                 "laani": "", "tarkenne": "aik. osa %s" % nimi}]
    if "puoleinen" in teksti:                         # Mäntyharju: Hämeen/Savon/Karjalan puoleinen osa
        for osa_nimi, kohteet in re.findall(r"(\w+ puoleinen) osa: ks\. (.+?)(?=\s+\w+ puoleinen|$)", teksti):
            for k in re.split(r",|\s+ja\s+", kohteet):
                if k.strip():
                    tulos.append({"suhde": "emapitaja", "kohde": k.strip(), "alkuvuosi": "", "loppuvuosi": "",
                                  "osa": "osa", "laani": "", "tarkenne": osa_nimi + " osa"})
        return tulos
    # Sulkeet: (aik. X), (Nimi -1749), (ulkosaaret), (Rusko bol)
    sulkeet = []
    for sis in re.findall(r"\(([^)]*)\)", teksti):
        sulkeet.append(sis.strip())
    teksti_ilman = re.sub(r"\([^)]*\)", " ", teksti)
    # aik. ilman sulkeita kemiö-tapauksessa: 'ks. Kemiö (aik. Kyrkosundsskär)' on jo sulkeissa
    viimeisin = None
    teksti_ilman = re.sub(r"\b[Kk]s\.\s*", "ks. ", teksti_ilman)
    myos = "ks. myös" in teksti_ilman
    teksti_ilman = teksti_ilman.replace("ks. myös", "ks.")
    osa_seuraavaan = False
    for kappale in re.split(r"\bks\.\s*", teksti_ilman):
        kappale = kappale.strip().strip(",")
        if not kappale:
            continue
        osa_kappale = False
        for seg in re.split(r",|\s+ja\s+", kappale):
            seg = seg.strip()
            if not seg:
                continue
            if seg == "osa":
                osa_seuraavaan = True
                continue
            osa = "osa" if (osa_seuraavaan or osa_kappale) else ""
            osa_seuraavaan = False
            if seg.startswith("osa "):          # 'osa X, Y' – osa koskee myös seuraavia samassa luettelossa
                osa, seg, osa_kappale = "osa", seg[4:].strip(), True
            m = re.match(r"^(?P<nimi>.*?)\s*(?P<v>(?:\d{4})?\s*-\s*\d{4}|\d{4}\s*-\s*(?:\d{4})?)?$", seg)
            nimi = m.group("nimi").strip()
            v = vuodet(m.group("v")) if m.group("v") else ("", "")
            if not nimi and viimeisin is not None:
                uusi = dict(viimeisin, alkuvuosi=v[0], loppuvuosi=v[1])
                tulos.append(uusi)
                viimeisin = uusi
                continue
            uusi = {"suhde": "emapitaja", "kohde": nimi, "alkuvuosi": v[0], "loppuvuosi": v[1], "osa": osa,
                    "laani": "", "tarkenne": "ks. myös" if myos else ""}
            tulos.append(uusi)
            viimeisin = uusi
    for sis in sulkeet:
        m = re.fullmatch(r"aik\.\s+(.+)", sis)
        if m:
            tulos.append({"suhde": "aiempi_nimi", "kohde": m.group(1).strip(), "alkuvuosi": "", "loppuvuosi": "",
                          "osa": "", "laani": "", "tarkenne": ""})
            continue
        m = re.fullmatch(r"(\w+)\s+(-\d{4})", sis)
        if m:
            v = vuodet(m.group(2))
            tulos.append({"suhde": "emapitaja", "kohde": m.group(1), "alkuvuosi": v[0], "loppuvuosi": v[1],
                          "osa": "", "laani": "", "tarkenne": ""})
            continue
        # muu lisätieto (ulkosaaret, Rusko bol) liitetään edelliseen viittaukseen
        kohde = next((t for t in reversed(tulos) if t["suhde"] == "emapitaja"), None)
        if kohde is not None:
            kohde["tarkenne"] = (kohde["tarkenne"] + "; " if kohde["tarkenne"] else "") + sis
    return tulos


# ------------------------------------------------------------------ pääohjelma

def jarjestysavain(nimi):
    """Suomalainen aakkosjärjestys: å, ä, ö z:n jälkeen; väliviiva ja välilyönti ohitetaan."""
    erikois = {"å": 1, "ä": 2, "ö": 3}
    return [ord("z") + erikois[c] if c in erikois else ord(c) for c in nimi.lower() if c not in "- "]


def main():
    if not os.path.exists(SISAAN):
        sys.exit("Puuttuu: %s" % SISAAN)
    kunnat = list(csv.DictReader(open(SISAAN, encoding="utf-8"), delimiter=";"))
    rivit, raportti = [], []
    for i, k in enumerate(kunnat, 1):
        suhteet = jasenna_emapitajat(k["emapitaja"]) + jasenna_kihlakunnat(k["kihlakunta"])
        if not suhteet:
            raportti.append("Kunnalla %s ei ole emäpitäjää eikä kihlakuntaa." % k["kunta"])
        for s in suhteet:
            rivit.append(dict(s, jarjestys=i, kunta=k["kunta"], painettu_sivu=k["painettu_sivu"],
                              pdf_sivu=k["pdf_sivu"], huom=k["huom"]))
    with open(ULOS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SARAKKEET, delimiter=";")
        w.writeheader()
        w.writerows(rivit)

    nimet = {k["kunta"] for k in kunnat}
    nimet_ilman_laania = {re.sub(r"\s+%s$" % LAANI, "", n) for n in nimet}
    puuttuvat = {}
    for r in rivit:
        if r["suhde"] in ("emapitaja", "viittaus"):
            kohde = re.sub(r"\s+%s$" % LAANI, "", r["kohde"])
            if kohde not in nimet_ilman_laania:
                puuttuvat.setdefault(r["kohde"], []).append(r["kunta"])
    raportti.append("")
    raportti.append("Viittaukset pitäjiin, joita hakemistossa ei ole omana kuntanaan (%d):" % len(puuttuvat))
    for kohde, kunnat_ in sorted(puuttuvat.items()):
        raportti.append("  %-28s <- %s" % (kohde, ", ".join(kunnat_)))
    aiemmat = {}
    for r in rivit:
        if r["suhde"] == "aiempi_nimi":
            aiemmat.setdefault(r["kohde"], []).append(r["kunta"])
    for kohde in sorted(puuttuvat):
        if kohde in aiemmat:
            raportti.append("  %s on kunnan %s aiempi nimi" % (kohde, ", ".join(aiemmat[kohde])))
    raportti.append("")
    raportti.append("Vuosien tarkistus:")
    for r in rivit:
        a, l = r["alkuvuosi"], r["loppuvuosi"]
        if (a and not 1634 <= int(a) <= 1808) or (l and not 1634 <= int(l) <= 1808) or (a and l and int(a) > int(l)):
            raportti.append("  %s: %s %s-%s" % (r["kunta"], r["kohde"], a, l))
    for r in rivit:
        if r["suhde"] == "kihlakunta" and not (r["alkuvuosi"] or r["loppuvuosi"]):
            raportti.append("  %s: %s ilman vuosia" % (r["kunta"], r["kohde"]))
    raportti.append("")
    raportti.append("Aakkosjärjestyksen poikkeamat:")
    for a, b in zip(kunnat, kunnat[1:]):
        if jarjestysavain(a["kunta"]) > jarjestysavain(b["kunta"]):
            raportti.append("  %s (s. %s) ennen %s" % (a["kunta"], a["painettu_sivu"], b["kunta"]))
    kihl = sorted({r["kohde"] for r in rivit if r["suhde"] == "kihlakunta"})
    raportti.append("")
    raportti.append("Kihlakunnat ja läänit hakemistossa (%d):" % len(kihl))
    raportti.extend("  " + k for k in kihl)
    open(RAPORTTI, "w", encoding="utf-8").write("\n".join(raportti) + "\n")

    print("Kuntia %d, suhteita %d -> %s" % (len(kunnat), len(rivit), os.path.relpath(ULOS, OCR)))
    laskuri = {}
    for r in rivit:
        laskuri[r["suhde"]] = laskuri.get(r["suhde"], 0) + 1
    print("  " + ", ".join("%s %d" % kv for kv in sorted(laskuri.items())))
    print("Tarkistusraportti -> %s" % os.path.relpath(RAPORTTI, OCR))


if __name__ == "__main__":
    main()
