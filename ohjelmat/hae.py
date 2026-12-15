#!/usr/bin/env python3
"""
Hakee henkikirjojen läänintilivolyymit 1939 kuntajaon kunnan nimellä tietokannasta
aineisto/henkikirjat.sqlite (rakenna ensin: python3 ohjelmat/rakenna_kanta.py).

Esimerkkejä (projektin juuresta):
  python3 ohjelmat/hae.py Valkeala
  python3 ohjelmat/hae.py Valkeala --vuodet 1720-1730
  python3 ohjelmat/hae.py Koski                  # molemmat: Koski Tl ja Koski Hl
  python3 ohjelmat/hae.py Turku                  # kaupungin omat rivit
  python3 ohjelmat/hae.py --rivi Tornio          # ohjekirjan rivit, joiden nimessä on 'Tornio'
  python3 ohjelmat/hae.py Valkeala --csv valkeala.csv
  python3 ohjelmat/hae.py Valkeala --kaikki      # myös litterointihuomautukset ja PDF-sivut
"""
import argparse
import csv
import os
import re
import sqlite3
import sys

OCR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
KANTA = os.path.join(OCR, "aineisto", "henkikirjat.sqlite")

LAANILYH = {
    "Turun ja Porin lääni": "TP", "Uudenmaan ja Hämeen lääni": "UH", "Viipurin ja Savonlinnan lääni": "ViS",
    "Savonlinnan ja Kyminkartanon lääni": "SK", "Kyminkartanon lääni": "Ky", "Savon ja Karjalan lääni": "SKa",
    "Pohjanmaan lääni": "Po", "Vaasan lääni": "Va", "Oulun lääni": "Ou", "Vanha-Suomi": "VSu",
}

CSV_SARAKKEET = ["haku", "kunta", "vuosi", "hakemiston_kihlakunta", "osa", "reitti", "laani", "taulukon_rivi",
                 "niteen_no_ohjekirjassa", "niteen_no", "niteen_no_varma", "niteen_sivu", "filmin_no", "lahde", "korjaus",
                 "alaviite", "huom", "ohjekirjan_sivu", "pdf_sivu", "digihakemisto_url", "astia_url",
                 "sivu_ohjekirjassa", "peruste", "digihakemiston_jaksot", "niteen_nimi"]
DH_HUOM = "ei ohjekirjan kuntahakemistossa tämän kihlakunnan kohdalla; lisätty Digihakemiston jaksoluettelon perusteella"
DH_NIDE = "ei ohjekirjassa; lisätty Digihakemiston jaksoluettelon perusteella, niteen sivu Digihakemiston numeroinnin mukaan"


def avaa():
    if not os.path.exists(KANTA):
        sys.exit("Tietokantaa ei ole. Aja ensin: python3 ohjelmat/rakenna_kanta.py")
    db = sqlite3.connect(KANTA)
    db.row_factory = sqlite3.Row
    db.create_function("pienet", 1, lambda s: (s or "").casefold())
    return db


def vuosivali(teksti):
    if not teksti:
        return 0, 9999
    m = re.fullmatch(r"(\d{4})(?:\s*-\s*(\d{4}))?", teksti.strip())
    if not m:
        sys.exit("Vuodet muodossa 1720 tai 1720-1730")
    return int(m.group(1)), int(m.group(2) or m.group(1))


def tiivista_vuodet(vuodet):
    """[1713, 1714, 1715, 1729] -> '1713–1715, 1729'"""
    vuodet = sorted(set(vuodet))
    osat, alku = [], None
    for i, v in enumerate(vuodet):
        if alku is None:
            alku = v
        if i == len(vuodet) - 1 or vuodet[i + 1] != v + 1:
            osat.append(str(alku) if alku == v else "%d–%d" % (alku, v))
            alku = None
    return ", ".join(osat)


EPAVARMA_NAYTETTY = []
NAYTETYT_NITEET = {}   # niteen numero -> [(vuosi, sivu, kihlakunta)], linkkiluetteloa varten


def muista_nide(r, vuosi, kihlakunta):
    n = r["niteen_no_tulkittu"]
    if n:
        kohta = (vuosi, r["sivu"] or "", kihlakunta)
        if kohta not in NAYTETYT_NITEET.setdefault(n, []):
            NAYTETYT_NITEET[n].append(kohta)


def osan_sivuvali(nimike):
    """'Tositekirja, f. 1–1944 (1723-1723)' -> (1, 1944); None jos väliä ei ole."""
    m = re.search(r"\b[fs]\.?\s*(\d+)\s*[–-]\s*(\d+)?", nimike)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)) if m.group(2) else 10 ** 6


def nide_teksti(r):
    """Niteen numero näytettäväksi ja siihen liittyvä huomautus."""
    kirjassa, tulkittu = r["niteen_no"] or "", r["niteen_no_tulkittu"] or ""
    if not kirjassa and not tulkittu:
        return "–", "ei niteen numeroa (vain filmi)" if r["filmin_no"] else ""
    if tulkittu != kirjassa:
        if r["niteen_no_varma"]:
            return tulkittu, "ohjekirjassa painovirhe %s" % kirjassa
        EPAVARMA_NAYTETTY.append(tulkittu)
        return tulkittu + "?", "ohjekirjassa %s; %s todennäköinen korjaus" % (kirjassa, tulkittu)
    return kirjassa, ""


def kirjoita_rivit(rivit, kaikki):
    """rivit: dictit, joissa vuosi, kihlakunta, laani, nide, niteen_sivu, filmi, luett, huom (lista)."""
    otsikot = ["Vuosi", "Kihlakunta", "Lääni", "Nide", "Niteen s.", "Filmi", "Ohjekirjan s."]
    if kaikki:
        otsikot.append("PDF")
    otsikot.append("Huomautuksia")
    taulu = []
    for r in rivit:
        rivi = [str(r["vuosi"]), r["kihlakunta"], r["laani"], r["nide"], r["niteen_sivu"], r["filmi"], r["luett"]]
        if kaikki:
            rivi.append(r["pdf"])
        rivi.append("; ".join(h for h in r["huom"] if h))
        taulu.append(rivi)
    leveys = [max([len(otsikot[i])] + [len(t[i]) for t in taulu]) for i in range(len(otsikot) - 1)]
    muoto = "  ".join("%%-%ds" % w for w in leveys) + "  %s"
    print(muoto % tuple(otsikot))
    for t in taulu:
        print((muoto % tuple(t)).rstrip())


def hae_kunta(db, kunta, vuodet, kaikki, csv_rivit, haku):
    a, l = vuodet
    print("=" * 100)
    if kunta["lahde"] == "lisätty":
        print("%s   (vanha pitäjä, ei ohjekirjan hakemistossa; lisätty tiedostosta lisapitajat.csv)" % kunta["kunta"])
        for r in db.execute("SELECT kohde, alkuvuosi, loppuvuosi, osa, laani, huom FROM hakemisto "
                            "WHERE jarjestys=? ORDER BY alkuvuosi", (kunta["jarjestys"],)):
            print("  %s%s %s-%s%s" % ("osa " if r["osa"] else "", r["kohde"], r["alkuvuosi"], r["loppuvuosi"],
                                      " " + r["laani"] if r["laani"] else ""))
            print("      peruste: %s" % r["huom"])
        print()
    elif kunta["lahde"] == "väestöluettelo":
        print("%s   (ei ohjekirjan kuntahakemistossa; vain Vanhan Suomen väestöluettelo, ohjekirjan s. 269)" % kunta["kunta"])
    else:
        print("%s   (ohjekirjan kuntahakemisto, s. %d)" % (kunta["kunta"], kunta["painettu_sivu"]))
    if kunta["emapitaja_teksti"]:
        print("  Emäpitäjä/viittaus: %s" % kunta["emapitaja_teksti"].replace(" / ", " "))
    if kunta["kihlakunta_teksti"]:
        print("  Kihlakunta:         %s" % kunta["kihlakunta_teksti"].replace(", / ", "; ").replace(" / ", " "))
    if kunta["huom"] and kunta["lahde"] not in ("lisätty", "väestöluettelo"):
        print("  Huom. (hakemisto):  %s" % kunta["huom"])
    for h in db.execute("SELECT teksti FROM kunta_huomautus WHERE kunta_jarjestys=?", (kunta["jarjestys"],)):
        print("  HUOM: %s" % h["teksti"])
    print()
    kysely = db.execute("""
        SELECT kn.vuosi, kn.hakemiston_kihlakunta, kn.osa, kn.reitti, kn.laanirajaus, kn.peruste,
               kn.digihakemisto AS kn_digihakemisto, n.*,
               (SELECT group_concat(a.digihakemisto_url, ' ') FROM astia_nide a WHERE a.niteen_no = n.niteen_no_tulkittu) AS digihakemisto_url,
               (SELECT group_concat(a.astia_url, ' ') FROM astia_nide a WHERE a.niteen_no = n.niteen_no_tulkittu) AS astia_url,
               (SELECT group_concat(a.nimike, '; ') FROM astia_nide a WHERE a.niteen_no = n.niteen_no_tulkittu) AS niteen_nimi
        FROM kunta_nide kn LEFT JOIN nide n ON n.id = kn.nide_id
        WHERE kn.kunta_jarjestys = ? AND kn.vuosi BETWEEN ? AND ?
        ORDER BY kn.vuosi, kn.hakemiston_kihlakunta, n.laani, n.rivi""", (kunta["jarjestys"], a, l)).fetchall()
    # sama nide samalle vuodelle usean emäpitäjän kautta -> yksi rivi, reitit yhdistettynä
    ryhmat = {}
    for r in kysely:
        reitti = r["reitti"].split(" → ")
        reitti_huom = " → ".join(reitti[1:]) if len(reitti) > 1 else ""
        avain = (r["vuosi"], r["hakemiston_kihlakunta"], r["id"])
        if avain not in ryhmat:
            ryhmat[avain] = [r, [], set(), [], []]
        if r["peruste"] == "Digihakemisto":
            ryhmat[avain][2].add("dh")
        elif r["peruste"] and r["peruste"] not in ryhmat[avain][4]:   # huomautus tiedostosta vuosivastaavuudet.csv
            ryhmat[avain][4].append(r["peruste"])
        for x in (r["kn_digihakemisto"] or "").replace("Digihakemisto: ", "").split(", "):
            if x and x not in ryhmat[avain][3]:
                ryhmat[avain][3].append(x)
        if reitti_huom and reitti_huom not in ryhmat[avain][1]:
            ryhmat[avain][1].append(reitti_huom)
        if not reitti_huom:
            ryhmat[avain][2].add("oma")
        if r["osa"]:
            ryhmat[avain][2].add("osa")
    rivit, puuttuvat, laanit = [], {}, set()
    for (vuosi, hk, nid), (r, reitit, liput, jaksot, perusteet) in ryhmat.items():
        reitti_huom = "ks. " + ", ".join(reitit) if reitit and "oma" not in liput else ""
        if nid is None:
            puuttuvat.setdefault((hk, reitti_huom), []).append(vuosi)
            continue
        nide, nide_huom = nide_teksti(r)
        muista_nide(r, vuosi, hk)
        laanit.add(r["laani"])
        huom = []
        if "osa" in liput:
            huom.append("osa")
        huom.append(reitti_huom)
        if "dh" in liput:
            huom.append(DH_HUOM)
        if jaksot:
            huom.append("Digihakemisto: " + ", ".join(jaksot))
        huom += perusteet
        huom.append(nide_huom)
        if r["sivu_ohjekirjassa"]:
            huom.append("ohjekirjassa sivu %s (painovirhe)" % r["sivu_ohjekirjassa"])
        if "kihlakunta " in (r["korjaus"] or ""):
            huom.append("rivin nimi ohjekirjassa '%s'" % r["kihlakunta"])
        if r["alaviite"]:
            huom.append("alaviite: " + r["alaviite"])
        if kaikki and r["huom"]:
            huom.append("litt.: " + r["huom"])
        if kaikki and r["tarkistettu"]:
            huom.append("tarkistettu: " + r["tarkistettu"])
        rivit.append({"vuosi": vuosi, "kihlakunta": hk,
                      "laani": LAANILYH.get(r["laani"], r["laani"]), "nide": nide, "niteen_sivu": r["sivu"] or "",
                      "filmi": r["filmin_no"] or "", "luett": str(r["painettu_sivu"] or ""),
                      "pdf": str(r["pdf_sivu"] or ""), "huom": huom})
        csv_rivit.append({"haku": haku, "kunta": kunta["kunta"], "vuosi": vuosi,
                          "hakemiston_kihlakunta": hk, "osa": "osa" if "osa" in liput else "",
                          "reitti": "; ".join(reitit) if reitit and "oma" not in liput else "",
                          "laani": r["laani"], "taulukon_rivi": r["kihlakunta_tulkittu"],
                          "niteen_no_ohjekirjassa": r["niteen_no"], "niteen_no": r["niteen_no_tulkittu"],
                          "niteen_no_varma": "kyllä" if r["niteen_no_varma"] else "ei", "niteen_sivu": r["sivu"],
                          "filmin_no": r["filmin_no"], "lahde": r["lahde"], "korjaus": r["korjaus"],
                          "alaviite": r["alaviite"], "huom": r["huom"], "ohjekirjan_sivu": r["painettu_sivu"],
                          "pdf_sivu": r["pdf_sivu"], "digihakemisto_url": r["digihakemisto_url"] or "",
                          "astia_url": r["astia_url"] or "", "niteen_nimi": r["niteen_nimi"] or "", "sivu_ohjekirjassa": r["sivu_ohjekirjassa"],
                          "peruste": "Digihakemisto" if "dh" in liput else "ohjekirja",
                          "digihakemiston_jaksot": ", ".join(jaksot)})
    vl = db.execute("""SELECT v.*, (SELECT group_concat(a.digihakemisto_url, ' ') FROM astia_nide a
                               WHERE a.niteen_no = v.niteen_no) AS digihakemisto_url,
                              (SELECT group_concat(a.astia_url, ' ') FROM astia_nide a
                               WHERE a.niteen_no = v.niteen_no) AS astia_url,
                              (SELECT group_concat(a.nimike, '; ') FROM astia_nide a
                               WHERE a.niteen_no = v.niteen_no) AS niteen_nimi
                       FROM vaestoluettelo v WHERE v.kunta_jarjestys=? AND v.vuosi BETWEEN ? AND ?
                       ORDER BY v.vuosi, v.ryhma""", (kunta["jarjestys"], a, l)).fetchall()
    if rivit:
        kirjoita_rivit(rivit, kaikki)
    elif not vl:
        print("Ei niteitä valituilta vuosilta.")
    if vl:
        print("\nVanhan Suomen väestöluettelot (ohjekirjan s. 269, ei sivunumeroita):")
        for r in vl:
            huom = [x for x in ["pitäjä ohjekirjassa: " + r["pitaja_kirjassa"], "osa" if r["osa"] else "", r["huom"]] if x]
            print("  %d  nide %-6s %-13s %s" % (r["vuosi"], r["niteen_no"], r["filmin_no"], "; ".join(huom)))
            kohta = (r["vuosi"], "", "väestöluettelo")
            if kohta not in NAYTETYT_NITEET.setdefault(r["niteen_no"], []):
                NAYTETYT_NITEET[r["niteen_no"]].append(kohta)
            csv_rivit.append({"haku": haku, "kunta": kunta["kunta"], "vuosi": r["vuosi"],
                              "hakemiston_kihlakunta": "", "osa": r["osa"], "reitti": "pitäjä ohjekirjassa: " + r["pitaja_kirjassa"],
                              "laani": "Vanha-Suomi", "taulukon_rivi": "Vanhan Suomen väestöluettelo",
                              "niteen_no_ohjekirjassa": r["niteen_no"], "niteen_no": r["niteen_no"], "niteen_no_varma": "kyllä",
                              "niteen_sivu": "", "filmin_no": r["filmin_no"], "lahde": "Kansallisarkisto, Vanhan Suomen tilejä",
                              "korjaus": "", "alaviite": "", "huom": r["huom"], "ohjekirjan_sivu": r["painettu_sivu"],
                              "pdf_sivu": r["pdf_sivu"], "digihakemisto_url": r["digihakemisto_url"] or "",
                              "astia_url": r["astia_url"] or "", "niteen_nimi": r["niteen_nimi"] or ""})
    if puuttuvat:
        print("\nKihlakunta tiedossa, mutta ohjekirjassa ei nidettä:")
        for (hk, reitti), vv in sorted(puuttuvat.items(), key=lambda x: min(x[1])):
            print("  %s%s: %s" % (hk, ", %s" % reitti if reitti else "", tiivista_vuodet(vv)))
    return laanit


def hae_rivit(db, nimi, vuodet, kaikki, csv_rivit, otsikko, ehto, arvo):
    """Ohjekirjan rivit suoraan nimen perusteella (kaupungit, Tornion seutu ym.)."""
    a, l = vuodet
    kysely = db.execute("""
        SELECT n.*, (SELECT group_concat(a.digihakemisto_url, ' ') FROM astia_nide a WHERE a.niteen_no = n.niteen_no_tulkittu) AS digihakemisto_url,
               (SELECT group_concat(a.astia_url, ' ') FROM astia_nide a WHERE a.niteen_no = n.niteen_no_tulkittu) AS astia_url,
               (SELECT group_concat(a.nimike, '; ') FROM astia_nide a WHERE a.niteen_no = n.niteen_no_tulkittu) AS niteen_nimi FROM nide n
        WHERE %s AND n.vuosi BETWEEN ? AND ? ORDER BY n.vuosi, n.laani, n.rivi""" % ehto, (arvo, a, l)).fetchall()
    if not kysely:
        return set()
    print("=" * 100)
    print(otsikko)
    print()
    rivit, laanit = [], set()
    for r in kysely:
        nide, nide_huom = nide_teksti(r)
        muista_nide(r, r["vuosi"], r["kihlakunta_tulkittu"])
        laanit.add(r["laani"])
        huom = [nide_huom]
        dh = (r["lahde"] or "").startswith("Digihakemisto")
        if dh:
            huom.append(DH_NIDE)
        if r["digihakemisto"]:
            huom.append(r["digihakemisto"])
        if r["sivu_ohjekirjassa"]:
            huom.append("ohjekirjassa sivu %s (painovirhe)" % r["sivu_ohjekirjassa"])
        if r["alaviite"]:
            huom.append("alaviite: " + r["alaviite"])
        if kaikki and r["huom"]:
            huom.append("litt.: " + r["huom"])
        rivit.append({"vuosi": r["vuosi"], "kihlakunta": r["kihlakunta_tulkittu"],
                      "laani": LAANILYH.get(r["laani"], r["laani"]), "nide": nide, "niteen_sivu": r["sivu"] or "",
                      "filmi": r["filmin_no"] or "", "luett": str(r["painettu_sivu"] or ""),
                      "pdf": str(r["pdf_sivu"] or ""), "huom": huom})
        csv_rivit.append({"haku": nimi, "kunta": "", "vuosi": r["vuosi"], "hakemiston_kihlakunta": "", "osa": "",
                          "reitti": "ohjekirjan rivi", "laani": r["laani"], "taulukon_rivi": r["kihlakunta_tulkittu"],
                          "niteen_no_ohjekirjassa": r["niteen_no"], "niteen_no": r["niteen_no_tulkittu"],
                          "niteen_no_varma": "kyllä" if r["niteen_no_varma"] else "ei", "niteen_sivu": r["sivu"],
                          "filmin_no": r["filmin_no"], "lahde": r["lahde"], "korjaus": r["korjaus"],
                          "alaviite": r["alaviite"], "huom": r["huom"], "ohjekirjan_sivu": r["painettu_sivu"],
                          "pdf_sivu": r["pdf_sivu"], "digihakemisto_url": r["digihakemisto_url"] or "",
                          "astia_url": r["astia_url"] or "", "niteen_nimi": r["niteen_nimi"] or "", "sivu_ohjekirjassa": r["sivu_ohjekirjassa"],
                          "peruste": "Digihakemisto" if dh else "ohjekirja",
                          "digihakemiston_jaksot": (r["digihakemisto"] or "").replace("Digihakemisto: ", "")})
    kirjoita_rivit(rivit, kaikki)
    return laanit


def main():
    ap = argparse.ArgumentParser(description="Hae henkikirjojen niteet 1939 kunnan nimellä.")
    ap.add_argument("kunta", nargs="?", help="kunnan nimi (1939 kuntajako) tai kaupunki")
    ap.add_argument("--vuodet", help="esim. 1724 tai 1720-1730")
    ap.add_argument("--rivi", help="hae ohjekirjan taulukkorivejä nimen osalla (esim. Tornio)")
    ap.add_argument("--csv", help="tallenna tulokset myös CSV-tiedostoon")
    ap.add_argument("--kaikki", action="store_true", help="näytä myös litterointihuomautukset ja PDF-sivut")
    args = ap.parse_args()
    if not args.kunta and not args.rivi:
        ap.error("anna kunnan nimi tai --rivi")
    db = avaa()
    vuodet = vuosivali(args.vuodet)
    csv_rivit, laanit = [], set()

    if args.kunta:
        nimi = args.kunta.strip()
        kunnat = db.execute("SELECT * FROM kunta WHERE pienet(kunta)=? ORDER BY jarjestys", (nimi.casefold(),)).fetchall()
        if not kunnat:   # Koski -> Koski Tl, Koski Hl
            kunnat = db.execute("SELECT * FROM kunta WHERE pienet(kunta) LIKE ? ORDER BY jarjestys",
                                (nimi.casefold() + " %",)).fetchall()
        if not kunnat:   # ruotsinkielinen nimi ohjekirjan nimitaulukosta (Borgå, Pedersöre ...)
            sv = db.execute("SELECT * FROM nimi_sv_fi WHERE pienet(ruotsiksi)=?", (nimi.casefold(),)).fetchone()
            if sv:
                print("%s = %s (ohjekirjan nimitaulukko s. %d)%s" % (sv["ruotsiksi"], sv["suomeksi"], sv["painettu_sivu"],
                                                                "; " + sv["huom"] if sv["huom"] else ""))
                for kn in [x.strip() for x in sv["hakemiston_kunta"].split("|") if x.strip()]:
                    kunnat += db.execute("SELECT * FROM kunta WHERE kunta=?", (kn,)).fetchall()
                if not kunnat:
                    nimi = sv["suomeksi"]
        if not kunnat:   # nimitaulukon suomenkielinen nimi, kun hakemisto käyttää toista nimeä (Lapinjärvi -> Lappträsk)
            fi = db.execute("SELECT * FROM nimi_sv_fi WHERE pienet(suomeksi)=? AND hakemiston_kunta<>''",
                            (nimi.casefold(),)).fetchone()
            if fi:
                print("%s = %s (ohjekirjan nimitaulukko s. %d)" % (fi["suomeksi"], fi["hakemiston_kunta"], fi["painettu_sivu"]))
                for kn in [x.strip() for x in fi["hakemiston_kunta"].split("|") if x.strip()]:
                    kunnat += db.execute("SELECT * FROM kunta WHERE kunta=?", (kn,)).fetchall()
        if not kunnat and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='hakusana'").fetchone():
            # lisähakusana tiedostosta hakusanat.csv: kunnan aiempi nimi tai vanha pitäjä (Pidisjärvi -> Nivala)
            hs = db.execute("SELECT * FROM hakusana WHERE pienet(hakusana)=?", (nimi.casefold(),)).fetchone()
            if hs:
                print("%s = %s (%s)" % (hs["hakusana"], hs["kunta"], hs["selite"]))
                kunnat += db.execute("SELECT * FROM kunta WHERE kunta=?", (hs["kunta"],)).fetchall()
        for k in kunnat:
            laanit |= hae_kunta(db, k, vuodet, args.kaikki, csv_rivit, nimi)
        kaupunki = db.execute("SELECT DISTINCT taulukon_nimi FROM taulukkonimi WHERE tyyppi IN ('kaupunki','muu') "
                              "AND pienet(taulukon_nimi)=?", (nimi.casefold(),)).fetchone()
        if kaupunki:
            if kunnat:
                print()
            laanit |= hae_rivit(db, nimi, vuodet, args.kaikki, csv_rivit,
                                "%s   (kaupungin omat rivit ohjekirjan taulukoissa)" % kaupunki[0],
                                "n.kihlakunta_tulkittu = ?", kaupunki[0])
        if not kunnat and not kaupunki:
            ehdotukset = [r[0] for r in db.execute(
                "SELECT kunta FROM kunta WHERE pienet(kunta) LIKE ? ORDER BY kunta", ("%" + nimi.casefold() + "%",))]
            print("Kuntaa '%s' ei löytynyt ohjekirjan kuntahakemistosta." % nimi)
            if ehdotukset:
                print("Tarkoititko: %s" % ", ".join(ehdotukset))
            else:
                print("Kokeile myös: python3 ohjelmat/hae.py --rivi %s" % nimi)
            sys.exit(1)
    if args.rivi:
        laanit |= hae_rivit(db, args.rivi, vuodet, args.kaikki, csv_rivit,
                            "Ohjekirjan rivit, joiden nimessä on '%s'" % args.rivi,
                            "pienet(n.kihlakunta_tulkittu) LIKE ?", "%" + args.rivi.casefold() + "%")
        if not csv_rivit:
            print("Ohjekirjassa ei ole rivejä, joiden nimessä on '%s'." % args.rivi)

    if NAYTETYT_NITEET:
        print("\nNiteet Digihakemistossa ja Astiassa. Kihlakunnan henkikirja alkaa ohjekirjan ilmoittamalta niteen\n"
              "sivulta; sivu ei kerro kunnan tai pitäjän kohtaa. Sivunumerot on merkitty niteen sivuille. Kuvan numero\n"
              "ei ole sama kuin niteen sivunumero, eivätkä Digihakemiston sivunumerot välttämättä pidä paikkaansa,\n"
              "koska monet niteet on kuvattu uudelleen. Selaa nidettä ohjekirjan sivusta eteenpäin pitäjän otsikkoon.")
        for n, kohdat in NAYTETYT_NITEET.items():
            osat = db.execute("SELECT * FROM astia_nide WHERE niteen_no=? ORDER BY nimike", (n,)).fetchall()
            sivut = ", ".join("%s %s" % (v, k) if k == "väestöluettelo" else "%s s. %s (%s)" % (v, s_ or "?", k)
                              for v, s_, k in kohdat[:4])
            if len(kohdat) > 4:
                sivut += " …"
            print("\n  Nide %s: %s" % (n, sivut))
            if not osat:
                print("    ei linkkiä (nide ei ole Digihakemiston läänintilien luetteloissa)")
            for o in osat:
                merkki = ""
                vali = osan_sivuvali(o["nimike"]) if len(osat) > 1 else None
                if vali:
                    osuu = [s_ for _, s_, _ in kohdat if s_.isdigit() and vali[0] <= int(s_) <= vali[1]]
                    if osuu:
                        merkki = "  ← sivu %s tässä osassa" % ", ".join(sorted(set(osuu), key=int))
                lisa = "" if o["kytkenta"] == "tarkka" else "  [%s]" % o["kytkenta"]
                print("    %s%s%s" % (o["nimike"], lisa, merkki))
                print("      Digihakemisto: %s" % o["digihakemisto_url"])
                print("      Astia:         %s" % o["astia_url"])
    if laanit:
        print("\nLäänit: " + ", ".join("%s = %s" % (LAANILYH[x], x) for x in sorted(laanit, key=lambda x: LAANILYH[x])))
        print("Nide = läänintilien niteen numero (Kansallisarkisto), Niteen s. = niteen sivu, jolta kihlakunnan "
              "henkikirja alkaa,\nOhjekirjan s. = vuoden 1989 ohjekirjan sivu.")
        if EPAVARMA_NAYTETTY:
            print("? = todennäköinen korjaus painovirheeseen, tarkista Astiasta.")
    if args.csv and csv_rivit:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CSV_SARAKKEET, delimiter=";")
            w.writeheader()
            w.writerows(csv_rivit)
        print("\nRivejä tallennettu %d: %s" % (len(csv_rivit), args.csv))


if __name__ == "__main__":
    main()
