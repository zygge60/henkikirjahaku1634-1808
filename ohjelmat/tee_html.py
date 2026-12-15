#!/usr/bin/env python3
"""
Tekee tietokannasta aineisto/henkikirjat.sqlite yhden itsenäisen hakusivun projektin juureen kahdella nimellä:
index.html (GitHub Pages) ja henkikirjat1634-1808.html (tallennettavaksi omalle koneelle). Tiedostot ovat samat.

Sivu ei tarvitse palvelinta eikä verkkoyhteyttä (vain Astian, Digihakemiston ja ohjekirjan PDF:n linkit
tarvitsevat verkkoa). Koko aineisto upotetaan sivulle JSON-muodossa; päättely (emäpitäjät, läänit,
Vanha Suomi) on tehty valmiiksi ohjelmassa rakenna_kanta.py, joten sivu vain näyttää tulokset.

Ajo projektin juuresta:
  python3 ohjelmat/rakenna_kanta.py
  python3 ohjelmat/tee_html.py
"""
import datetime
import json
import os
import re
import sqlite3
import sys

OHJELMAKANSIO = os.path.dirname(os.path.abspath(__file__))
OCR = os.path.normpath(os.path.join(OHJELMAKANSIO, ".."))
KANTA = os.path.join(OCR, "aineisto", "henkikirjat.sqlite")
POHJA = os.path.join(OHJELMAKANSIO, "hakusivu_pohja.html")
ULOS = [os.path.join(OCR, "index.html"), os.path.join(OCR, "henkikirjat1634-1808.html")]

# Ohjelman ja aineiston versio; näkyy hakusivun alatunnisteessa. Muutokset: README.md, luku Muutokset.
VERSIO = "1.1"

PDF_URL = ("https://portti.kansallisarkisto.fi/__attachments/a_af677dd0b59493e43f36402f9814a32821aa077dd927064efa2d2d9"
           "0e809d297/henkikirjamikrofilmien_kaytt%C3%B6kopiot-compressed.pdf?cb=de046ff8a55d09a07933e5471d3f4bc1")
LAANI_LYH = {"Hl": "Uudenmaan ja Hämeen lääni", "Ml": "Kymenkartanon lääni",
             "Kl": "Kymenkartanon lääni 1776–1793, Savon ja Karjalan lääni 1794–", "Tl": "Turun ja Porin lääni"}
# Tornion seudun ja Lapin rivit, joita ei ole kirjan kuntahakemistossa
TORNIO = {"Ali- ja Yli-Tornio", "Ala-Tornio", "Ali- ja Yli Tornio", "Tornio Ali- ja Yli-Tornio",
          "Tornio, Ali- ja Yli- Tornio", "Tornio, Ali- ja Yli-Tornio"}
LAPPI = {"Kemin ja Tornion Lappi", "Tornion Lappi"}
# Digihakemiston jaksoluettelon perusteella lisätyt tiedot (henkikirjajaksot.csv)
DH_LAUSE = ("Ohjekirjan kuntahakemistossa pitäjää ei mainita tämän kihlakunnan kohdalla. Tieto on lisätty "
            "Digihakemiston jaksoluettelon perusteella.")
DH_NIDE = ("Henkikirjaa ei ole ohjekirjassa. Tieto on lisätty Digihakemiston jaksoluettelon perusteella; niteen sivu on "
           "Digihakemiston numeroinnin mukainen.")


# Pitäjien genetiivit lisätietoon "Kylät voivat olla henkikirjassa X:n otsikon alla".
# Jos tietokantaan tulee uusi viitattu pitäjä, ohjelma pysähtyy ja nimi lisätään tähän.
GENETIIVI = dict((pari.split(" ")[0].replace("_", " "), pari.split(" ")[1].replace("_", " "))
                 for pari in """Akaa Akaan|Alajärvi Alajärven|Alavus Alavuden|Antrea Antrean|Asikkala Asikkalan|Elimäki Elimäen|Eura Euran|Eurajoki Eurajoen|Finström Finströmin|Föglö Föglön|Halikko Halikon|Hammarland Hammarlandin|Helsinki Helsingin|Hollola Hollolan|Huittinen Huittisten|Hyrynsalmi Hyrynsalmen|Hämeenkyrö Hämeenkyrön|Ii Iin|Iisalmi Iisalmen|Iitti Iitin|Ikaalinen Ikaalisten|Ilmajoki Ilmajoen|Ilomantsi Ilomantsin|Inkoo Inkoon|Isokyrö Isonkyrön|Janakkala Janakkalan|Joroinen Joroisten|Joutseno Joutsenon|Juva Juvan|Jämsä Jämsän|Jääski Jääsken|Kaarina Kaarinan|Kaarlepyy Kaarlepyyn|Kalajoki Kalajoen|Kalanti Kalannin|Kalvola Kalvolan|Kangasala Kangasalan|Kangasniemi Kangasniemen|Karjaa Karjaan|Karjalohja Karjalohjan|Karkku Karkun|Kemi Kemin|Kemiö Kemiön|Kerimäki Kerimäen|Keuruu Keuruun|Kisko Kiskon|Kitee Kiteen|Kivennapa Kivennavan|Koivisto Koiviston|Kokemäki Kokemäen|Kokkola Kokkolan|Korppoo Korppoon|Kruunupyy Kruunupyyn|Kumlinge Kumlingen|Kuopio Kuopion|Kuorevesi Kuoreveden|Kuortane Kuortaneen|Kuusjärvi Kuusjärven|Kymi Kymin|Kälviä Kälviän|Laihia Laihian|Laitila Laitilan|Lammi Lammin|Lappee Lappeen|Lappi Lapin|Lapua Lapuan|Lapväärtti Lapväärtin|Laukaa Laukaan|Lemland Lemlandin|Lempäälä Lempäälän|Lemu Lemun|Leppävirta Leppävirran|Lieto Liedon|Liminka Limingan|Liperi Liperin|Lohja Lohjan|Lohtaja Lohtajan|Loimaa Loimaan|Loppi Lopen|Maalahti Maalahden|Maaria Maarian|Marttila Marttilan|Masku Maskun|Merikarvia Merikarvian|Messukylä Messukylän|Mikkeli Mikkelin|Mouhijärvi Mouhijärven|Muhos Muhoksen|Muolaa Muolaan|Mustasaari Mustasaaren|Mynämäki Mynämäen|Mäntyharju Mäntyharjun|Mäskälä Mäskälän|Nyby Nybyn|Närpiö Närpiön|Orivesi Oriveden|Oulu Oulun|Oulujoki Oulujoen|Padasjoki Padasjoen|Paltamo Paltamon|Pellosniemi Pellosniemen|Pernaja Pernajan|Pieksämäki Pieksämäen|Pielisjärvi Pielisjärven|Pietarsaari Pietarsaaren|Piikkiö Piikkiön|Pirkkala Pirkkalan|Pohja Pohjan|Porvoo Porvoon|Pudasjärvi Pudasjärven|Puumala Puumalan|Pyhtää Pyhtään|Pyhäjoki Pyhäjoen|Pöytyä Pöytyän|Raisio Raision|Rantasalmi Rantasalmen|Rautalampi Rautalammin|Renko Rengon|Ristiina Ristiinan|Rovaniemi Rovaniemen|Ruokolahti Ruokolahden|Ruovesi Ruoveden|Saarijärvi Saarijärven|Saarioinen Saarioisten|Sakkola Sakkolan|Salo Salon|Saloinen Saloisten|Sauvo Sauvon|Savitaipale Savitaipaleen|Siikajoki Siikajoen|Sipoo Sipoon|Somero Someron|Sotkamo Sotkamon|Sysmä Sysmän|Säkkijärvi Säkkijärven|Sääminki Säämingin|Taipalsaari Taipalsaaren|Taivassalo Taivassalon|Tammela Tammelan|Tenhola Tenholan|Tennilä Tennilän|Tohmajärvi Tohmajärven|Tuulos Tuuloksen|Tyrvää Tyrvään|Ulvila Ulvilan|Urjala Urjalan|Uskela Uskelan|Uusikaarlepyy Uudenkaarlepyyn|Uusikirkko_Tl Uudenkirkon_Tl|Uusikirkko_Vl Uudenkirkon_Vl|Uusikylä Uudenkylän|Valkeala Valkealan|Valkjärvi Valkjärven|Vanaja Vanajan|Vehkalahti Vehkalahden|Vehmaa Vehmaan|Vesilahti Vesilahden|Vihti Vihdin|Viipuri Viipurin|Viitasaari Viitasaaren|Virolahti Virolahden|Virrat Virtain|Vöyri Vöyrin""".split("|"))


def otsikkolause(ketjut):
    """Reitit (esim. ["Kuopio", "Hyrynsalmi (kirjassa Kyrynsalmi) → Paltamo", "Oulu (= Oulujoki, aik. nimi)"])
    -> "Kylät voivat olla henkikirjassa Kuopion, Hyrynsalmen tai Paltamon otsikon alla." """
    nimet = []
    for ketju in ketjut:
        for el in ketju.split(" → "):
            m = re.match(r"^(.*?)(?: \((.*)\))?$", el)
            nimi, lisa = m.group(1), m.group(2) or ""
            if nimi not in GENETIIVI:
                raise SystemExit("Genetiivi puuttuu pitäjältä %r (lisää GENETIIVI-taulukkoon)" % nimi)
            g = GENETIIVI[nimi]
            if lisa.startswith("= "):
                vast = lisa[2:].split(",")[0].strip()
                if vast not in GENETIIVI:
                    raise SystemExit("Genetiivi puuttuu pitäjältä %r (lisää GENETIIVI-taulukkoon)" % vast)
                g += " (" + GENETIIVI[vast] + ")"
            if g not in nimet:
                nimet.append(g)
    if not nimet:
        return ""
    lista = nimet[0] if len(nimet) == 1 else ", ".join(nimet[:-1]) + " tai " + nimet[-1]
    return "Kylät voivat olla henkikirjassa %s otsikon alla." % lista


def jakso(a, b):
    if a and b:
        return "%d" % a if a == b else "%d–%d" % (a, b)
    if b:
        return "vuoteen %d" % b
    if a:
        return "vuodesta %d" % a
    return ""


def main():
    if not os.path.exists(KANTA):
        sys.exit("Tietokantaa ei ole. Aja ensin: python3 ohjelmat/rakenna_kanta.py")
    db = sqlite3.connect(KANTA)
    db.row_factory = sqlite3.Row

    # --- selkonimet
    selko = {}
    for r in db.execute("SELECT * FROM selkonimi"):
        selko[(r["laji"], r["kirjan_nimi"], r["arkisto_tai_laani"] if r["laji"] == "taulukon rivi" else "")] = r

    def hk_selko(nimi):
        r = selko.get(("hakemiston kihlakunta", nimi, ""))
        return (r["selkonimi"], r["ruotsiksi"], r["huom"]) if r else (nimi.replace(" khlk", " kihlakunta"), "", "")

    # --- läänit
    laanit, laani_idx = [], {}
    for (ln,) in db.execute("SELECT DISTINCT laani FROM nide ORDER BY laani"):
        r = selko.get(("lääni", ln, ""))
        laani_idx[ln] = len(laanit)
        laanit.append({"s": r["selkonimi"] if r else ln, "sv": r["ruotsiksi"] if r else "",
                       "a": r["arkisto_tai_laani"] if r else "", "h": r["huom"] if r else ""})

    # --- taulukon rivit
    rivit, rivi_idx = [], {}
    for r in db.execute("SELECT * FROM taulukkonimi ORDER BY laani, taulukon_nimi"):
        s = selko.get(("taulukon rivi", r["taulukon_nimi"], r["laani"]))
        rivi_idx[(r["laani"], r["taulukon_nimi"])] = len(rivit)
        rivit.append({"l": laani_idx[r["laani"]], "k": r["taulukon_nimi"], "t": r["tyyppi"],
                      "s": s["selkonimi"] if s else r["taulukon_nimi"], "sv": s["ruotsiksi"] if s else ""})

    # --- lisätietotekstit (Digihakemiston jaksot ym.), viitataan indeksillä
    huomiot, huomio_idx = [], {}

    def huomio_i(t):
        if t not in huomio_idx:
            huomio_idx[t] = len(huomiot)
            huomiot.append(t)
        return huomio_idx[t]

    # --- niteet: [rivi, vuosi, nro kirjassa, nro tulkittu, varma, sivu, filmi, alaviite, ohjekirjan sivu, pdf-sivu,
    #     (sivu ohjekirjassa, jos korjattu), (lisätieto-indeksi)]
    nide, nide_idx, sama_nide, ensimmainen = [], {}, {}, {}
    for r in db.execute("SELECT * FROM nide ORDER BY id"):
        tunnus = (r["vuosi"], r["niteen_no_tulkittu"] or "", r["sivu"] or "", r["filmin_no"] or "", r["alaviite"] or "")
        sama_nide[r["id"]] = ensimmainen.setdefault(tunnus, r["id"])
        nide_idx[r["id"]] = len(nide)
        rivi = [rivi_idx[(r["laani"], r["kihlakunta_tulkittu"])], r["vuosi"], r["niteen_no"] or "",
                r["niteen_no_tulkittu"] or "", r["niteen_no_varma"], r["sivu"] or "", r["filmin_no"] or "",
                r["alaviite"] or "", r["painettu_sivu"] or 0, r["pdf_sivu"]]
        lisa = ([DH_NIDE] if (r["lahde"] or "").startswith("Digihakemisto") else []) + \
            ([r["digihakemisto"]] if r["digihakemisto"] else [])
        if r["sivu_ohjekirjassa"] or lisa:
            rivi.append(r["sivu_ohjekirjassa"] or "")
        if lisa:
            rivi.append(huomio_i("\n".join(lisa)))
        nide.append(rivi)
    linkit = {}
    for r in db.execute("SELECT * FROM astia_nide ORDER BY niteen_no, nimike"):
        linkit.setdefault(r["niteen_no"], []).append([r["aineistoId"], r["nimike"], r["kytkenta"]])

    # --- hakemiston kihlakunnat
    hk_lista, hk_idx = [], {}

    def hk_i(nimi):
        if nimi not in hk_idx:
            s, sv, h = hk_selko(nimi)
            hk_idx[nimi] = len(hk_lista)
            hk_lista.append({"k": nimi, "s": s, "sv": sv, "h": h})
        return hk_idx[nimi]

    # --- ruotsinkieliset nimet kunnittain
    sv_nimet = {}
    for r in db.execute("SELECT * FROM nimi_sv_fi"):
        for kn in [x.strip() for x in (r["hakemiston_kunta"] or "").split("|") if x.strip()]:
            sv_nimet.setdefault(kn, []).append(r["ruotsiksi"])

    # --- kunnat
    reitit, reitti_idx = [""], {"": 0}

    def reitti_i(t):
        if t not in reitti_idx:
            reitti_idx[t] = len(reitit)
            reitit.append(t)
        return reitti_idx[t]

    kunnat, kunta_idx, jarj_idx = [], {}, {}
    for k in db.execute("SELECT * FROM kunta ORDER BY jarjestys").fetchall():
        kuvaus = []
        suhteet = db.execute("SELECT * FROM hakemisto WHERE jarjestys=? ORDER BY suhde DESC, "
                             "COALESCE(alkuvuosi, 0)", (k["jarjestys"],)).fetchall()
        for s in suhteet:
            if s["suhde"] != "kihlakunta":
                continue
            nimi, _, _ = hk_selko(s["kohde"])
            t = "%s %s" % (nimi, jakso(s["alkuvuosi"], s["loppuvuosi"]))
            lisat = []
            if s["osa"]:
                lisat.append("osa pitäjästä")
            for lyh in re.findall(r"\b(Hl|Ml|Kl|Tl)\b", s["laani"] or ""):
                lisat.append(LAANI_LYH[lyh])
            if s["tarkenne"]:
                tk = s["tarkenne"].replace("Vanha-Suomi", "Vanha Suomi").replace("-", "–")
                for lyh, kok in LAANI_LYH.items():
                    tk = re.sub(r"\b%s\b" % lyh, kok, tk)
                lisat.append(tk)
            if k["lahde"] == "lisätty" and s["huom"]:
                lisat.append("peruste: " + s["huom"])
            kuvaus.append(t.strip() + (" (" + "; ".join(lisat) + ")" if lisat else ""))
        emat = [s for s in suhteet if s["suhde"] in ("emapitaja", "viittaus")]
        if emat:
            osat = []
            for s in emat:
                t = s["kohde"]
                j = jakso(s["alkuvuosi"], s["loppuvuosi"])
                lisa = [x for x in [j, s["tarkenne"] if s["tarkenne"] not in ("ks. myös",) else "",
                                    "osa" if s["osa"] and not s["tarkenne"] else ""] if x]
                osat.append(t + (" (" + ", ".join(lisa) + ")" if lisa else ""))
            kuvaus.append(("Muodostettu pitäjistä: " if len(osat) > 1 else "Emäpitäjä: ") + ", ".join(osat))
        for s in suhteet:
            if s["suhde"] == "aiempi_nimi":
                kuvaus.append("Aiempi nimi: " + s["kohde"])
        for h in db.execute("SELECT teksti FROM kunta_huomautus WHERE kunta_jarjestys=?", (k["jarjestys"],)):
            kuvaus.append("Huomautus: " + h[0])
        if k["huom"] and k["lahde"] not in ("lisätty", "väestöluettelo"):
            kuvaus.append("Huomautus: " + re.sub(r",? ?vastine tiedostossa \w+\.csv", "", k["huom"]))

        # vuosirivit: sama nide samana vuonna usean emäpitäjän kautta -> yksi rivi. Myös taulukon eri rivit,
        # jotka ovat samassa niteessä samalla sivulla (esim. Savon kihlakunnat 1635 niteessä 8549), yhdistetään.
        ryhmat = {}
        # Ryhmän edustajaksi tulee kunnan oma taulukkorivi (pienin id), ei toisen kihlakunnan rivi samassa niteessä.
        for r in db.execute("SELECT * FROM kunta_nide WHERE kunta_jarjestys=? ORDER BY vuosi, nide_id",
                            (k["jarjestys"],)):
            avain = (r["vuosi"], r["hakemiston_kihlakunta"], sama_nide.get(r["nide_id"], r["nide_id"]))
            g = ryhmat.setdefault(avain, {"osa": False, "oma": False, "reitit": [], "nide": r["nide_id"], "muut": [],
                                          "dh": None, "dj": [], "pn": [], "rajat": set()})
            g["rajat"].add(r["laanirajaus"] or "")
            g["dh"] = g["dh"] in (None, True) and r["peruste"] == "Digihakemisto"
            if r["peruste"] not in ("", None, "Digihakemisto") and r["peruste"] not in g["pn"]:
                g["pn"].append(r["peruste"])   # huomautus tiedostosta vuosivastaavuudet.csv
            for x in (r["digihakemisto"] or "").replace("Digihakemisto: ", "").split(", "):
                if x and x not in g["dj"]:
                    g["dj"].append(x)
            if r["nide_id"] is not None and r["nide_id"] != g["nide"] and r["nide_id"] not in g["muut"]:
                g["muut"].append(r["nide_id"])
            osat = r["reitti"].split(" → ")
            if len(osat) > 1:
                rt = " → ".join(osat[1:])
                if rt not in g["reitit"]:
                    g["reitit"].append(rt)
            else:
                g["oma"] = True
            g["osa"] = g["osa"] or bool(r["osa"])
        rows, aukot = [], {}
        for (vuosi, hk, nid), g in sorted(ryhmat.items(), key=lambda x: (x[0][0], x[0][1])):
            rt = DH_LAUSE if g["dh"] else "" if g["oma"] else otsikkolause(g["reitit"])
            if nid is None:
                # lääni näkyviin, jos jakso on rajattu lääniin (sama kihlakunta voi olla kahdessa läänissä)
                raja = g["rajat"].pop() if len(g["rajat"]) == 1 else ""
                ll = tuple(laani_idx[x] for x in raja.split(", ") if x in laani_idx)
                aukot.setdefault((hk_i(hk), int(g["osa"]), reitti_i(rt), ll), []).append(vuosi)
            else:
                # 6. kenttä: kunnan muut taulukkorivit samassa niteessä ja sivulla (niteen näkymää varten), 0 = ei muita;
                # 7. kenttä: vuosivastaavuuden huomautus ja Digihakemiston jaksot (lisätieto-indeksi)
                rivi = [vuosi, hk_i(hk), int(g["osa"]), reitti_i(rt), nide_idx[g["nide"]]]
                muut = [nide_idx[x] for x in g["muut"]]
                lisatieto = g["pn"] + (["Digihakemisto: " + ", ".join(g["dj"])] if g["dj"] else [])
                if muut or lisatieto:
                    rivi.append(muut or 0)
                if lisatieto:
                    rivi.append(huomio_i(" ".join(lisatieto)))
                rows.append(rivi)
        aukkorivit = []
        for (h, o, rt, ll), vv in aukot.items():
            vv.sort()
            alku = edell = vv[0]
            for v in vv[1:] + [None]:
                if v is not None and v == edell + 1:
                    edell = v
                    continue
                aukkorivit.append([alku, edell, h, o, rt] + ([list(ll)] if ll else []))
                if v is not None:
                    alku = edell = v
        kunta_idx[k["kunta"]] = len(kunnat)
        jarj_idx[k["jarjestys"]] = len(kunnat)
        kirja = " ".join(x for x in [k["emapitaja_teksti"], k["kihlakunta_teksti"]] if x).replace(" / ", " ")
        kunnat.append({"n": k["kunta"], "l": k["lahde"], "sv": sv_nimet.get(k["kunta"], []), "d": kuvaus,
                       "b": kirja, "ps": k["painettu_sivu"] or 0, "pdf": k["pdf_sivu"] or 0, "r": rows,
                       "g": aukkorivit, "v": []})

    # --- samannimiset kunnat (kirjan hakemistossa kolme Pyhäjärveä): näyttönimeen läänin lyhenne
    LAANITUNNUS = {"Uudenmaan": "Ul", "Oulun": "Ol", "Viipurin": "Vl", "Hämeen": "Hl", "Turun": "Tl", "Vaasan": "Vaas",
                   "Kuopion": "Kl", "Mikkelin": "Ml"}
    nimilaskuri = {}
    for k in kunnat:
        nimilaskuri[k["n"]] = nimilaskuri.get(k["n"], 0) + 1
    for k, kr in zip(kunnat, db.execute("SELECT huom FROM kunta ORDER BY jarjestys").fetchall()):
        if nimilaskuri[k["n"]] > 1:
            m = re.search(r"\b(%s)\b" % "|".join(LAANITUNNUS), kr["huom"] or "")
            if m:
                selite = re.search(r"tämä on (.*?)\.?$", kr["huom"] or "")
                k["haku"] = {"sana": k["n"], "selite": selite.group(1) if selite else ""}
                k["n"] = "%s %s" % (k["n"], LAANITUNNUS[m.group(1)])

    # --- Vanhan Suomen väestöluettelot (kirjan s. 269):
    # [ryhmä, vuosi, nide, filmi, pitäjä kirjassa, osa, kunta-indeksi, huom, painettu sivu, pdf-sivu]
    vl = []
    for r in db.execute("SELECT * FROM vaestoluettelo ORDER BY id"):
        ki = jarj_idx[r["kunta_jarjestys"]]
        kunnat[ki]["v"].append(len(vl))
        vl.append([r["ryhma"], r["vuosi"], r["niteen_no"], r["filmin_no"], r["pitaja_kirjassa"], 1 if r["osa"] else 0,
                   ki, r["huom"] or "", r["painettu_sivu"], r["pdf_sivu"]])

    # --- Digihakemiston jaksot niteittäin (niteen näkymää varten):
    # [vuosi, nide, rivi, nimi, nimi niteessä, jakso alku, jakso loppu, sivu alku, sivu loppu, osa, huom, kunta-indeksi,
    #  kaupungin nimi, lisätty (1 = kunnan yhteys, 2 = niterivi)]
    dj = []
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='henkikirjajakso'").fetchone():
        for r in db.execute("SELECT h.*, n.laani AS nlaani FROM henkikirjajakso h LEFT JOIN nide n ON n.id = h.nide_id "
                            "ORDER BY h.niteen_no, h.vuosi, h.jakso_alku, h.id"):
            ki = jarj_idx.get(r["kunta_jarjestys"], -1) if r["kunta_jarjestys"] else -1
            dj.append([r["vuosi"], r["niteen_no"], rivi_idx[(r["nlaani"], r["kihlakunta"])], r["nimi"], r["nimi_niteessa"],
                       r["jakso_alku"], r["jakso_loppu"], r["sivu_alku"], r["sivu_loppu"], 1 if r["osa"] else 0,
                       r["huom"] or "", ki, r["kunta_1939"] if ki < 0 else "", r["lisatty"]])

    # --- rivikokonaisuudet: kaupungit ja muut rivit, joita haetaan nimellä
    ryhmat, ryhma_idx = [], {}

    def lisaa_ryhma(otsikko, sv, selitys, ri):
        if otsikko not in ryhma_idx:
            ryhma_idx[otsikko] = len(ryhmat)
            ryhmat.append({"n": otsikko, "sv": sv, "d": selitys, "r": []})
        ryhmat[ryhma_idx[otsikko]]["r"].append(ri)

    for i, r in enumerate(rivit):
        if r["t"] == "kaupunki":
            lisaa_ryhma(r["k"], r["sv"], "Kaupungin omat rivit ohjekirjan taulukoissa.", i)
        elif r["t"] == "muu":
            lisaa_ryhma(r["s"], r["sv"], "Erillinen rivi ohjekirjan taulukoissa.", i)
        elif r["k"] in TORNIO:
            lisaa_ryhma("Tornion seutu", "", "Tornio, Alatornio ja Ylitornio. Seutu ei ole ohjekirjan kuntahakemistossa; "
                        "rivit ovat Pohjanmaan ja Oulun läänin taulukoista.", i)
        elif r["k"] in LAPPI:
            lisaa_ryhma("Kemin ja Tornion Lappi", "", "Lapin kunnat eivät ole ohjekirjan kuntahakemistossa; rivit ovat "
                        "Pohjanmaan läänin taulukoista.", i)

    # --- hakukohteet: [näytettävä nimi, selite, [kunnat], ryhmä tai -1, lisähakusanat]
    haku = []
    for i, k in enumerate(kunnat):
        ryh = ryhma_idx.get(k["n"], -1)
        selite = "vanha pitäjä" if k["l"] == "lisätty" else "vain Vanhan Suomen väestöluettelo" if \
            k["l"] == "väestöluettelo" else ("ruots. " + ", ".join(k["sv"]) if k["sv"] and k["sv"][0] != k["n"] else "")
        if "haku" in k:   # samannimiset kunnat: alkuperäinen nimi hakusanaksi, selitteeksi lääni
            selite = k["haku"]["selite"] or selite
        haku.append([k["n"], selite, [i], ryh, " ".join(k["sv"] + ([k.pop("haku")["sana"]] if "haku" in k else []))])
    for nimi, i in ryhma_idx.items():
        if nimi in kunta_idx:
            continue
        lisa = "Alatornio Ylitornio Karunki" if nimi == "Tornion seutu" else ""
        haku.append([nimi, "kaupunki" if nimi in {r["k"] for r in rivit if r["t"] == "kaupunki"} else "ohjekirjan rivi",
                     [], i, (ryhmat[i]["sv"] + " " + lisa).strip()])
    olemassa = {h[0] for h in haku}   # kuntien ja ohjekirjan rivien nimet
    for r in db.execute("SELECT * FROM nimi_sv_fi ORDER BY ruotsiksi"):
        kk = [kunta_idx[x.strip()] for x in (r["hakemiston_kunta"] or "").split("|") if x.strip() in kunta_idx]
        ryh = ryhma_idx.get(r["suomeksi"], ryhma_idx.get("Kristiina" if r["suomeksi"] == "Kristiinankaupunki" else "", -1))
        # nimitaulukon suomenkielinen nimi lisähakusanaksi, jos se ei ole hakukohteen nimi (Lapinjärvi, Maksamaa);
        # ei nimille, joita ohjekirjan hakemistossa ei ole (Karunki löytyy Tornion seudun hakusanana)
        lisa = r["suomeksi"] if r["suomeksi"] not in olemassa and (kk or ryh >= 0) else ""
        if len(kk) == 1 and kunnat[kk[0]]["n"] == r["ruotsiksi"]:
            # hakemisto käyttää ruotsinkielistä nimeä (Lappträsk, Larsmo): suomenkielinen nimi kunnan omaan
            # hakukohteeseen, ei toista samannimistä ehdotusta
            h = haku[kk[0]]
            assert h[0] == r["ruotsiksi"] and h[2] == [kk[0]]
            h[1] = h[1] or "= " + r["suomeksi"]
            h[4] = (h[4] + " " + lisa).strip()
            continue
        if not kk and ryh < 0:
            haku.append([r["ruotsiksi"], "= " + r["suomeksi"] + " (ei ohjekirjan hakemistossa)", [], -1, lisa])
        else:
            haku.append([r["ruotsiksi"], "= " + r["suomeksi"], kk, ryh, lisa])
    # --- lisähakusanat (hakusanat.csv): kunnan aiempi nimi, vanha pitäjä, kaupungin ruotsinkielinen nimi
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='hakusana'").fetchone():
        olemassa = {h[0] for h in haku}
        for r in db.execute("SELECT * FROM hakusana ORDER BY hakusana"):
            if r["hakusana"] in olemassa:
                sys.exit("hakusanat.csv: %s on jo hakukohteen nimi" % r["hakusana"])
            if r["kunta"] not in kunta_idx:
                sys.exit("hakusanat.csv: kuntaa %s ei ole hakusivulla" % r["kunta"])
            i = kunta_idx[r["kunta"]]
            haku.append([r["hakusana"], "= %s (%s)" % (kunnat[i]["n"], r["selite"]), [i], ryhma_idx.get(kunnat[i]["n"], -1), ""])

    nyt = datetime.date.today()
    data = {
        "meta": {"versio": VERSIO, "luotu": "%d.%d.%d" % (nyt.day, nyt.month, nyt.year), "pdf": PDF_URL,
                 "niteita": len({n[3] for n in nide if n[3]}), "kuntia": sum(1 for k in kunnat if k["l"] == "hakemisto"),
                 "dh": reitti_idx.get(DH_LAUSE, -1)},
        "laanit": laanit, "rivit": rivit, "nide": nide, "linkit": linkit, "hk": hk_lista, "reitit": reitit,
        "kunnat": kunnat, "ryhmat": ryhmat, "haku": haku, "vl": vl, "huom": huomiot, "dj": dj,
    }
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    pohja = open(POHJA, encoding="utf-8").read()
    html = pohja.replace("/*__DATA__*/null", js)
    for polku in ULOS:
        with open(polku, "w", encoding="utf-8") as f:
            f.write(html)
    print("Hakusivu %s (%.0f kt): %d kuntaa, %d hakukohdetta, %d nidettä" % (
        " ja ".join(os.path.relpath(p, OCR) for p in ULOS), os.path.getsize(ULOS[0]) / 1024,
        len(kunnat), len(haku), len(nide)))


if __name__ == "__main__":
    main()
