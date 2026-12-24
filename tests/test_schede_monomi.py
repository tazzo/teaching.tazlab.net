"""I monomi: UNA pagina, quattro operazioni — e le FORME al posto delle lettere.

PERCHÉ QUESTO FILE È STATO RISCRITTO (30/11/2026, secondo giro). L'operatore ha
bocciato il primo giro con una frase sola: «io intendevo che al posto di XY A e b
usasse quadrati cerchio triangolo, un'impostazione visiva come le altre; invece hai
rifatto la scheda praticamente identica». Il primo giro aveva copiato le sue formule
con le lettere, e i test di allora misuravano proprio quello: il multinsieme dei
caratteri del suo PDF, lettere comprese. Quei test erano verdi su una scheda che non
era quella che l'operatore aveva chiesto — il difetto che queste prove devono
prevenire non è più «una formula persa», è «una formula con le lettere».

La misura qui, perciò, è quella della scheda delle potenze (le forme):

1. **NIENTE LETTERE NELLE FORMULE**, in due punti: sul SORGENTE (si estraggono i
   segmenti `$…$` e, tolti i comandi, non deve restare una lettera latina) e sul
   DISEGNO (il testo estratto dalla cella dell'esempio non deve contenere lettere).
   Le lettere restano solo nelle parole della regola, che è prosa.
2. **LE FORME DISEGNATE, NELL'ORDINE DELLA LEGENDA** — una forma per lettera e la
   stessa in tutte e quattro le voci: il quadrato (blu) è *a*, il triangolo (rosso)
   è *b*, il cerchio (verde) è *x*, il rombo (grigio) è *y*. Si legge dai colori
   della palette lungo la riga: ogni formula alterna la sua coppia, mai al
   contrario, e non mescola le due coppie.
3. **I CONTENUTI DEL SUO PDF** — le quattro operazioni, le sue regole parola per
   parola (atomi di testo) e i numeri/segni dei quattro esempi: `3,5,8`, `−6`,
   `10,2,5`, `4` con gli esponenti `6,8`.
4. **IL DISEGNO È QUELLO DELLA COLLANA**: una pagina A4, due sezioni numerate, il
   PDF dichiarato in `schede/schede.json` con l'ordine 40, e le forme che non
   sfondano nella colonna della regola.
5. **LE DUE PROVE CHE SANNO FALLIRE**: tolta una riga, la misura la nomina; girata
   una forma, la firma dei colori se ne accorge.

Il file si può eseguire anche senza pytest (``python3 tests/test_schede_monomi.py``):
ogni prova è una funzione senza argomenti e il ``main`` le chiama tutte.
"""

from __future__ import annotations

import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
SCHEDE = RADICE / "schede"
SORGENTE = SCHEDE / "monomi" / "monomi.tex"
COMMITTATO = SCHEDE / "monomi" / "monomi.pdf"
MANIFEST = SCHEDE / "schede.json"
SUO_PDF = RADICE / "tests" / "golden" / "schede" / "monomi-operatore.pdf"

# Il PDF dell'operatore, identificato: 93449 byte, LuaTeX, «Operazioni con i Monomi»,
# caricato il 30/11/2026. Un golden che nessuno identifica può diventare una copia di
# noi stessi senza che nessuno se ne accorga.
SUO_BYTE = 93449
SUO_SHA256 = "8a0c422c7532cbd78d6ffede13f3645371ca8e8d52c59a2d197f162a793d0750"

PAGINE = 1

# Le due sezioni, nell'ordine in cui stanno nella scheda. Il suo foglio è una lista
# piatta di quattro blocchi: il filo che li divide in due è una scelta nostra (la
# somma ha una condizione che le altre non hanno, «solo monomi simili»).
SEZIONI = (
    "1. La Somma Algebrica",
    "2. Prodotto, Divisione e Potenza",
)

# LE QUATTRO VOCI — il contenuto del suo PDF, con la legenda delle forme.
#
# `anchor`: la parola che apre la cella «voce» e trova la riga nel PDF (sotto
# l'intestazione della sua tabella, così un titolo di sezione non la confonde).
# `coppia`: la coppia di colori che la formula deve alternare — blu/rosso dove
# giocano *a* e *b*, verde/grigio dove giocano *x* e *y*. È la misura di «una
# forma = una lettera, coerente in tutta la scheda».
# `esempio`: i numeri e i segni che la cella dell'esempio DEVE portare.
# `regola`: le parole del suo foglio che la cella della regola DEVE portare.
VOCI = (
    {
        "voce": "Somma algebrica",
        "anchor": "Somma",
        "coppie": ("blu-rosso", "verde-grigio"),
        "esempio": ("3", "5", "8", "7", "2", "+", "−"),
        "passaggio": ("(3+5)", "(7−2)"),
        "regola": ("monomi simili", "coefficienti numerici", "parte letterale"),
        "perche": "addizione e sottrazione: solo monomi simili",
    },
    {
        "voce": "Moltiplicazione",
        "anchor": "Moltiplicazione",
        "coppie": ("blu-rosso",),
        "esempio": ("2", "3", "6", "−", "·"),
        "passaggio": ("2+1", "1+3"),
        "regola": ("attenzione ai segni", "sommano gli esponenti", "«sole»"),
        "perche": "prodotto: gli esponenti si sommano",
    },
    {
        "voce": "Divisione",
        "anchor": "Divisione",
        "coppie": ("verde-grigio",),
        "esempio": ("10", "2", "5", ":"),
        "passaggio": ("5−2", "3−1"),
        "regola": ("sottraggono gli esponenti", "coefficienti numerici"),
        "perche": "quoziente: gli esponenti si sottraggono",
    },
    {
        "voce": "Potenza di monomio",
        "anchor": "Potenza",
        "coppie": ("blu-rosso",),
        "esempio": ("2", "4", "6", "8", "·"),
        "passaggio": ("3·2", "4·2"),
        "regola": ("moltiplicano gli esponenti", "esponente esterno", "dispari", "pari"),
        "perche": "potenza: gli esponenti si moltiplicano",
    },
)

# Il minimo di pixel disegnati (a 200 dpi) sotto il quale una cella dell'esempio è
# VUOTA: le forme e i numeri ne fanno centinaia, una cella svuotata zero.
MINIMO_CELLA = 600

# I COLORI DELLA PALETTE (schede.sty §1), come pixel RGB.
PALETTE = {
    "blu": (0x25, 0x63, 0xEB),    # quadrato — «a»
    "rosso": (0xDC, 0x26, 0x26),  # triangolo — «b»
    "verde": (0x16, 0xA3, 0x4A),  # cerchio — «x»
    "grigio": (0x47, 0x55, 0x69), # rombo — «y», e le frecce
}
ESATTO = {(r << 16) | (g << 8) | b: nome for nome, (r, g, b) in PALETTE.items()}


# ------------------------------------------------------------------ strumenti


def _serve(*programmi: str) -> None:
    mancanti = [p for p in programmi if shutil.which(p) is None]
    if mancanti:
        _salta(f"manca {', '.join(mancanti)} (TeX Live / poppler): la prova non è eseguibile qui")


def _salta(motivo: str) -> None:
    """Salta come farebbe pytest — e senza pytest si ferma dicendo perché."""
    try:
        import pytest  # noqa: F401
    except ImportError:
        raise SystemExit(f"SKIP: {motivo}")
    import pytest

    pytest.skip(motivo)


def costruisci(destinazione: Path, testo: str | None = None) -> Path:
    """Compila la scheda in ``destinazione``; ``testo`` sostituisce il sorgente."""
    _serve("pdflatex")
    destinazione.mkdir(parents=True, exist_ok=True)
    sorgente = testo if testo is not None else SORGENTE.read_text(encoding="utf-8")
    (destinazione / "monomi.tex").write_text(sorgente, encoding="utf-8")
    ambiente = {**dict(os.environ), "TEXINPUTS": f".:{SCHEDE}:"}
    for _ in range(2):  # due passate: la seconda serve al «Pagina n di N» del piede
        esito = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "monomi.tex"],
            cwd=destinazione,
            env=ambiente,
            capture_output=True,
            text=True,
        )
        if esito.returncode != 0:
            coda = "\n".join(esito.stdout.splitlines()[-15:])
            raise AssertionError(f"pdflatex è uscito {esito.returncode}:\n{coda}")
    return destinazione / "monomi.pdf"


def estrai_testo(pdf: Path) -> str:
    _serve("pdftotext")
    esito = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True)
    assert esito.returncode == 0, esito.stderr
    return esito.stdout


def caratteri(contenuto: str) -> collections.Counter[str]:
    """Il contenuto come multinsieme di caratteri: gli spazi (e gli a-capo) fuori."""
    return collections.Counter(c for c in contenuto.replace("\u00a0", " ") if not c.isspace())


def pagine(pdf: Path) -> int:
    _serve("pdfinfo")
    esito = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    trovato = re.search(r"^Pages:\s+(\d+)$", esito.stdout, re.MULTILINE)
    assert trovato, "pdfinfo non ha detto quante pagine ha il PDF"
    return int(trovato.group(1))


def misure_pagina(pdf: Path) -> tuple[float, float]:
    _serve("pdfinfo")
    esito = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    trovato = re.search(r"^Page size:\s+([\d.]+) x ([\d.]+)", esito.stdout, re.MULTILINE)
    assert trovato, "pdfinfo non ha detto la dimensione della pagina"
    return float(trovato.group(1)), float(trovato.group(2))


def pagine_e_parole(pdf: Path) -> tuple[float, float, list[tuple[str, float, float, float, float]]]:
    """Il lato della pagina e le parole con la loro posizione (pdftotext -bbox)."""
    _serve("pdftotext")
    esito = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True)
    assert esito.returncode == 0, esito.stderr
    pagina = re.search(r'<page width="([\d.]+)" height="([\d.]+)">', esito.stdout)
    assert pagina, "pdftotext -bbox non ha dichiarato la pagina"
    larghezza, altezza = float(pagina.group(1)), float(pagina.group(2))
    parole = [
        (m.group(5), float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)))
        for m in re.finditer(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',
            esito.stdout,
        )
    ]
    return larghezza, altezza, parole


def _ppm(pdf: Path, cartella: Path, dpi: int) -> tuple[int, int, bytes]:
    """La pagina resa in un PPM grezzo (P6): larghezza, altezza e i pixel RGB."""
    _serve("pdftoppm")
    cartella.mkdir(parents=True, exist_ok=True)
    base = cartella / f"scheda-{dpi}"
    esito = subprocess.run(
        ["pdftoppm", "-r", str(dpi), "-singlefile", str(pdf), str(base)],
        capture_output=True,
        text=True,
    )
    assert esito.returncode == 0, esito.stderr
    dati = base.with_suffix(".ppm").read_bytes()
    assert dati[:2] == b"P6", f"pdftoppm ha scritto {dati[:2]!r}, non un PPM grezzo (P6)"
    campi: list[int] = []
    posizione = 2
    while len(campi) < 3:
        while posizione < len(dati) and dati[posizione : posizione + 1].isspace():
            posizione += 1
        if dati[posizione : posizione + 1] == b"#":  # un commento fino a fine riga
            while dati[posizione : posizione + 1] not in (b"\n", b""):
                posizione += 1
            continue
        inizio = posizione
        while dati[posizione : posizione + 1].isdigit():
            posizione += 1
        campi.append(int(dati[inizio:posizione]))
    posizione += 1  # un solo spazio dopo il massimo
    larghezza, altezza, massimo = campi
    assert massimo < 256, f"PPM a {massimo} livelli: atteso 8 bit per canale"
    pixel = dati[posizione : posizione + larghezza * altezza * 3]
    assert len(pixel) == larghezza * altezza * 3, "PPM troncato: i pixel non tornano"
    return larghezza, altezza, pixel


def _misura(
    pdf: Path,
    cartella: Path,
    voci: tuple[dict[str, object], ...] = VOCI,
    dpi: int = 200,
    tollera_mancanti: bool = False,
) -> dict[str, dict[str, object]]:
    """Per ogni voce: il testo delle tre celle, l'inchiostro, le forme riga per riga.

    La riga si trova DAL PDF — la posizione della parola che apre la cella «voce»,
    sotto l'intestazione della tabella — e le colonne dalle intestazioni «Esempio»
    ed «Regola». Le forme si leggono dai COLORI della palette: per ogni riga di
    testo della cella, la sequenza dei colori da sinistra è la «firma», cioè la
    parola che la formula scrive con le forme.
    """
    larghezza_pt, altezza_pt, parole = pagine_e_parole(pdf)
    larghezza, altezza, pixel = _ppm(pdf, cartella, dpi)
    per_pt = larghezza / larghezza_pt  # pixel per punto tipografico

    def x_intestazione(parola: str) -> float:
        for testo, x, _y0, _x1, _y1 in parole:
            if testo.startswith(parola):
                return x * per_pt
        raise AssertionError(f"manca l'intestazione «{parola}»: le colonne non si possono misurare")

    c1 = x_intestazione("Esempio")
    c2 = min(x for testo, x, _a, _b, _c in parole if testo == "Regola") * per_pt
    assert c1 < c2, "le colonne non sono nell'ordine atteso (Esempio, Regola)"

    # il bordo della tabella, per non misurare il margine della pagina
    colonne = [
        sum(1 for y in range(0, altezza, 2) if pixel[(y * larghezza + x) * 3] < 200)
        for x in range(larghezza)
    ]
    x0 = min(x for x, quante in enumerate(colonne) if quante > altezza * 0.01)
    x1 = max(x for x, quante in enumerate(colonne) if quante > altezza * 0.01)

    # le righe: l'ancoraggio della voce, cercato SOTTO l'intestazione della sua tabella
    intestazioni = sorted(y for testo, _x, y, _a, _b in parole if testo == "Operazione")
    assert len(intestazioni) == 2, (
        f"le due tabelle dovrebbero avere due intestazioni «Operazione», trovate {len(intestazioni)}"
    )
    ancoraggi: dict[str, float] = {}
    precedente = -1.0
    for voce in voci:
        sotto = intestazioni[0] if voce["voce"] == "Somma algebrica" else intestazioni[1]
        prima = str(voce["anchor"])
        candidate = sorted(
            y for testo, _x, y, _a, _b in parole if testo == prima and max(y, sotto) > min(y, sotto)
            and y > max(sotto, precedente)
        )
        if not candidate:
            assert tollera_mancanti, f"manca la riga «{voce['voce']}» nel testo estratto"
            continue
        precedente = candidate[0]
        ancoraggi[str(voce["voce"])] = candidate[0]
    assert ancoraggi, "nessuna riga dell'elenco è stata trovata nel testo estratto"

    misure: dict[str, dict[str, object]] = {}
    for voce in voci:
        if str(voce["voce"]) not in ancoraggi:
            continue  # la riga manca e `tollera_mancanti` l'ha già ammesso
        y = ancoraggi[str(voce["voce"])]
        indice_riga = [str(v["voce"]) for v in voci].index(str(voce["voce"]))
        a = max(0, int((y - 3) * per_pt))
        # la riga finisce dove comincia la prossima — ma non più in basso del
        # primo ostacolo che non è una riga: un titolo di sezione («2.») o
        # l'intestazione della tabella dopo. L'ultima riga arriva al piede.
        dopo = [
            ay for altro, ay in ancoraggi.items()
            if ay > y and [str(v["voce"]) for v in voci].index(altro) > indice_riga
        ]
        fine = min(dopo) if dopo else altezza_pt - 60
        ostacoli = [
            oy for testo, _ox, oy, _oa, _ob in parole
            if oy > y and (re.fullmatch(r"\d+\.", testo) or testo == "Operazione")
        ]
        if ostacoli:
            fine = min(fine, min(ostacoli))
        b = min(altezza, int((fine - 1) * per_pt))

        def testo_cella(xa: float, xb: float) -> str:
            return " ".join(
                testo
                for testo, px0, py0, px1, py1 in parole
                if xa <= (px0 + px1) / 2 * per_pt < xb and a < (py0 + py1) / 2 * per_pt < b
            )

        def inchiostro(xa: float, xb: float) -> int:
            return sum(
                1
                for riga in range(a + 1, b)
                for k in range(int(xa) * 3, int(xb) * 3, 3)
                if pixel[riga * larghezza * 3 + k] < 200
            )

        def firma(xa: float, xb: float, ya: float, yb: float) -> tuple[str, ...]:
            """L'ORDINE delle forme lungo una riga di testo: la sequenza dei colori.

            Ogni colonna di pixel appartiene al colore che vi ha più pixel (le colonne
            vuote non contano) e le colonne uguali di fila diventano una voce sola: ne
            esce la parola che la riga scrive — per esempio «blu, rosso, blu, rosso».
            """
            etichette: list[str] = []
            for x in range(int(xa), int(xb)):
                conta = {nome: 0 for nome in PALETTE}
                for riga in range(int(ya), int(yb)):
                    base = riga * larghezza * 3 + x * 3
                    rgb = (pixel[base] << 16) | (pixel[base + 1] << 8) | pixel[base + 2]
                    nome = ESATTO.get(rgb)
                    if nome is not None:
                        conta[nome] += 1
                migliore = max(conta, key=lambda chiave: conta[chiave])
                if conta[migliore] >= 2:  # una forma, non un pixel di antialiasing
                    etichette.append(migliore)
            ordine: list[str] = []
            for nome in etichette:
                if not ordine or ordine[-1] != nome:
                    ordine.append(nome)
            return tuple(ordine)

        # le righe di testo DELLA CELLA: si raggruppano per SOVRAPPOSIZIONE verticale,
        # non per altezza del bordo — gli esponenti sono parole più in alto della
        # riga a cui appartengono, e un raggruppamento per y0 ne farebbe righe finte.
        righe_cella: list[list[float]] = []
        for testo, px0, py0, px1, py1 in sorted(parole, key=lambda p: p[2]):
            if not (c1 <= (px0 + px1) / 2 * per_pt < c2 and a < (py0 + py1) / 2 * per_pt < b):
                continue
            for gruppo in righe_cella:
                alto, basso = min(gruppo[0], py0), max(gruppo[1], py1)
                copertura = min(gruppo[1], py1) - max(gruppo[0], py0)
                if copertura > 0.4 * min(gruppo[1] - gruppo[0], py1 - py0):
                    gruppo[0], gruppo[1] = alto, basso
                    break
            else:
                righe_cella.append([py0, py1])
        firme = tuple(
            firma(c1, c2, max(0, (gruppo[0] - 2.5) * per_pt), min(altezza, (gruppo[1] + 2.5) * per_pt))
            for gruppo in sorted(righe_cella)
        )

        # il punto più a destra toccato dalle forme: non deve entrare nella regola
        toccato = 0
        for x in range(int(c1), int(c2)):
            for riga in range(a + 1, b):
                base = riga * larghezza * 3 + x * 3
                rgb = (pixel[base] << 16) | (pixel[base + 1] << 8) | pixel[base + 2]
                if rgb in ESATTO:
                    toccato = max(toccato, x)
                    break

        misure[str(voce["voce"])] = {
            "celle": tuple(testo_cella(xa, xb) for xa, xb in ((x0, c1), (c1, c2), (c2, x1))),
            "inchiostro": (inchiostro(c1, c2), inchiostro(c2, x1)),
            "firme": firme,
            "toccato": (toccato, c2),
        }
    return misure


# I prodotti una volta sola: compilare e misurare costa qualche secondo, e ogni
# prova li vuole uguali. (Senza pytest non ci sono fixture: la cache è qui.)
_CACHE: dict[str, object] = {}


def _cartella() -> Path:
    if "cartella" not in _CACHE:
        _CACHE["cartella"] = Path(tempfile.mkdtemp(prefix="scheda-monomi-"))
    return _CACHE["cartella"]  # type: ignore[return-value]


def _scheda() -> Path:
    if "pdf" not in _CACHE:
        _CACHE["pdf"] = costruisci(_cartella() / "scheda")
    return _CACHE["pdf"]  # type: ignore[return-value]


def _nostro() -> dict[str, dict[str, object]]:
    if "nostro" not in _CACHE:
        _CACHE["nostro"] = _misura(_scheda(), _cartella() / "misura")
    return _CACHE["nostro"]  # type: ignore[return-value]


def _piega(testo: str) -> str:
    """Per confrontare le parole: spazi compattati, minuscolo, virgolette alla stessa voce."""
    for prima, dopo in (("\u201c", '"'), ("\u201d", '"'), ("\u00ab", '"'), ("\u00bb", '"')):
        testo = testo.replace(prima, dopo)
    return re.sub(r"\s+", " ", testo).strip().lower()


def _formule_del_sorgente() -> list[str]:
    """I segmenti in matematica del sorgente: `$…$`, uno per formula scritta."""
    sorgente = SORGENTE.read_text(encoding="utf-8")
    return re.findall(r"\$([^$]+)\$", sorgente, re.DOTALL)


# --------------------------------------------------------------------- le prove


def test_il_golden_e_il_pdf_dell_operatore() -> None:
    """Il metro del confronto è il suo foglio, e si sa quale file è."""
    assert SUO_PDF.is_file(), f"manca {SUO_PDF}"
    dati = SUO_PDF.read_bytes()
    assert len(dati) == SUO_BYTE, f"il suo PDF è di {len(dati)} byte, non {SUO_BYTE}: è un altro file"
    assert hashlib.sha256(dati).hexdigest() == SUO_SHA256, "il suo PDF non ha lo sha256 atteso"


def test_la_scheda_sta_in_una_pagina() -> None:
    """Una pagina A4: la richiesta dell'operatore, e il vincolo della collana."""
    pdf = _scheda()
    assert pagine(pdf) == PAGINE, f"la scheda ha {pagine(pdf)} pagine, non {PAGINE}"
    larghezza, altezza = misure_pagina(pdf)
    assert abs(larghezza - 595.276) < 1 and abs(altezza - 841.89) < 1, (
        f"la pagina è {larghezza} × {altezza} punti: non è A4"
    )


def test_le_due_sezioni_ci_sono_e_in_ordine() -> None:
    """Le due sezioni, con la barretta blu e il numero: lo schema delle altre schede."""
    contenuto = estrai_testo(_scheda())
    posizioni = []
    for sezione in SEZIONI:
        assert sezione in contenuto, f"manca la sezione «{sezione}»"
        posizioni.append(contenuto.index(sezione))
    assert posizioni == sorted(posizioni), "le due sezioni non sono nell'ordine"


def test_le_formule_non_hanno_lettere() -> None:
    """LA RICHIESTA DELL'OPERATORE: le lettere restano nelle parole della regola.

    Due misure, perché il difetto può stare in due posti: nel SORGENTE (una formula
    scritta con le lettere, com'era il primo giro) e nel DISEGNO (una lettera che
    arriva in una cella dell'esempio per un'altra strada). Si tolgono i comandi
    (`\\formaQuadrato`, `\\cdot`, …) e non deve restare una lettera latina.
    """
    senza_comandi = [re.sub(r"\\[a-zA-Z]+", "", formula) for formula in _formule_del_sorgente()]
    lettere = [
        (formula, trovata.group(0))
        for formula, testo in zip(_formule_del_sorgente(), senza_comandi, strict=True)
        for trovata in re.finditer(r"[A-Za-z]", testo)
    ]
    assert not lettere, (
        "il sorgente ha lettere dentro una formula (devono essere forme):\n"
        + "\n".join(f"  {formula.strip()!r} → «{lettera}»" for formula, lettera in lettere)
    )

    nostro = _nostro()
    guasti = [
        f"riga «{voce['voce']}»: la cella dell'esempio dice {nostro[str(voce['voce'])]['celle'][1]!r}"
        for voce in VOCI
        if re.search(r"[A-Za-z]", str(nostro[str(voce["voce"])]["celle"][1]))
    ]
    assert not guasti, "lettere nel DISEGNO delle formule:\n" + "\n".join(guasti)


def test_le_quattro_voci_ci_sono_tutte_e_in_ordine() -> None:
    """Le quattro operazioni del suo foglio, nell'ordine, ognuna con la sua regola."""
    nostro = _nostro()
    assert list(nostro) == [voce["voce"] for voce in VOCI], (
        f"le voci trovate sono {list(nostro)}, non {[v['voce'] for v in VOCI]}"
    )
    for voce in VOCI:
        cella = str(nostro[str(voce["voce"])]["celle"][2])
        assert len(cella) > 60, f"la regola di «{voce['voce']}» è quasi vuota: {cella!r}"


def test_ogni_regola_porta_le_parole_del_suo_pdf() -> None:
    """Le regole sono le sue, parola per parola: gli atomi che la cella deve portare."""
    nostro = _nostro()
    guasti = []
    for voce in VOCI:
        cella = _piega(str(nostro[str(voce["voce"])]["celle"][2]))
        for atomo in voce["regola"]:
            if _piega(str(atomo)) not in cella:
                guasti.append(
                    f"riga «{voce['voce']}» ({voce['perche']}): manca «{atomo}» — "
                    f"la regola dice {cella!r}"
                )
    assert not guasti, "regole monche rispetto al suo foglio:\n" + "\n".join(guasti)


def test_ogni_esempio_porta_i_suoi_numeri_e_segni() -> None:
    """I numeri e i segni dei quattro esempi: il contenuto del suo foglio, senza le lettere."""
    nostro = _nostro()
    guasti = []
    for voce in VOCI:
        cella = str(nostro[str(voce["voce"])]["celle"][1])
        for atomo in voce["esempio"]:
            if atomo not in cella:
                guasti.append(
                    f"riga «{voce['voce']}» ({voce['perche']}): manca «{atomo}» — "
                    f"l'esempio dice {cella!r}"
                )
    assert not guasti, "esempi monchi:\n" + "\n".join(guasti)


def test_i_passaggi_scrivono_il_conto_degli_esponenti() -> None:
    """L'AGGIUNTA DELL'OPERATORE (30/11/2026): fra il primo e l'ultimo, il conto.

    «Serve un passaggio in più che mostri quale operazione si fa sugli esponenti —
    l'esponente che si somma, si sottrae, si moltiplica, scritto esplicitamente fra
    il primo e il risultato». Quindi nella cella dell'esempio la somma `2+1`, la
    sottrazione `5−2` e il prodotto `3·2` devono esserci come OPERAZIONE, non solo
    il risultato: un esponente già calcolato (un `3` al posto di `2+1`) è il difetto
    che questa prova nomina. Nella somma l'operazione è fra i coefficienti, perché
    gli esponenti non si toccano.
    """
    nostro = _nostro()
    guasti = []
    for voce in VOCI:
        cella = re.sub(r"\s+", "", str(nostro[str(voce["voce"])]["celle"][1]))
        for atomo in voce["passaggio"]:
            if atomo not in cella:
                guasti.append(
                    f"riga «{voce['voce']}» ({voce['perche']}): manca il passaggio «{atomo}» — "
                    f"l'esempio dice {cella!r}"
                )
    assert not guasti, "passaggi degli esponenti mancanti (il conto non si vede):\n" + "\n".join(guasti)


def test_ogni_esempio_e_disegnato() -> None:
    """Le forme sono TikZ: si contano i pixel a 200 dpi, non le parole.

    Una formula che c'è nel sorgente ma non viene disegnata (colonna troppo stretta,
    pagina che trabocca) qui si vede: la cella disegnata ne ha centinaia, una
    svuotata zero.
    """
    nostro = _nostro()
    vuote = [
        f"riga «{voce['voce']}»: {nostro[str(voce['voce'])]['inchiostro'][0]} pixel disegnati "
        "nella cella dell'esempio"
        for voce in VOCI
        if int(nostro[str(voce["voce"])]["inchiostro"][0]) < MINIMO_CELLA
    ]
    assert not vuote, "esempi senza disegno:\n" + "\n".join(vuote)


def test_le_forme_seguono_la_legenda_una_forma_una_lettera() -> None:
    """LA COERENZA: ogni formula alterna la sua coppia di forme, nell'ordine della legenda.

    Il quadrato (blu) è *a*, il triangolo (rosso) è *b*, il cerchio (verde) è *x*, il
    rombo (grigio) è *y*. Quindi la firma di ogni riga di formula dev'essere fatta di
    coppie uguali: (blu, rosso) o (verde, grigio), ripetute — mai al contrario, mai le
    due coppie mescolate nella stessa formula. È la misura che né il testo né
    l'inchiostro sanno fare: le stesse forme in ordine diverso hanno gli stessi numeri
    e lo stesso inchiostro.
    """
    nostro = _nostro()
    guasti = []
    for voce in VOCI:
        ammesse = {tuple(str(c).split("-")) for c in voce["coppie"]}  # type: ignore[union-attr]
        firme = nostro[str(voce["voce"])]["firme"]
        assert firme, f"riga «{voce['voce']}»: nessuna forma trovata nel disegno"
        for firma in firme:  # type: ignore[union-attr]
            if len(firma) % 2 != 0:
                guasti.append(f"riga «{voce['voce']}»: forme dispari «{', '.join(firma)}»")
                continue
            trovate = [tuple(firma[i : i + 2]) for i in range(0, len(firma), 2)]
            # UNA coppia per formula: mai le due coppie mescolate sulla stessa riga
            if len(set(trovate)) != 1 or trovate[0] not in ammesse:
                guasti.append(
                    f"riga «{voce['voce']}»: le forme sono «{', '.join(firma)}», "
                    f"la legenda ammette {sorted(ammesse)}"
                )
    assert not guasti, "l'ordine delle forme non segue la legenda:\n" + "\n".join(guasti)


def test_le_forme_non_sfondano_nella_regola() -> None:
    """Le forme stanno nella colonna dell'esempio: la regola non si legge sopra il disegno."""
    nostro = _nostro()
    guasti = [
        f"riga «{voce['voce']}»: la forma più a destra arriva al pixel {int(nostro[str(voce['voce'])]['toccato'][0])}, "
        f"la colonna della regola comincia al pixel {int(nostro[str(voce['voce'])]['toccato'][1])}"
        for voce in VOCI
        if int(nostro[str(voce["voce"])]["toccato"][0]) >= int(nostro[str(voce["voce"])]["toccato"][1]) - 4
    ]
    assert not guasti, "forme che entrano nella colonna della regola:\n" + "\n".join(guasti)


def test_la_scheda_e_dichiarata_nel_manifest() -> None:
    """Pubblicare è una decisione: la voce con l'ordine 40, e il PDF c'è."""
    dichiarate = json.loads(MANIFEST.read_text(encoding="utf-8"))["schede"]
    voce = next((s for s in dichiarate if s["file"] == "monomi/monomi.pdf"), None)
    assert voce is not None, "manca la voce «monomi/monomi.pdf» in schede/schede.json"
    assert voce["order"] == 40, f"l'ordine della scheda dei monomi è {voce['order']}, non 40"
    assert (SCHEDE / voce["file"]).is_file(), f"dichiarata ma assente: {voce['file']}"


def test_il_pdf_committato_e_quello_che_il_sorgente_produce() -> None:
    """Il PDF in repository non deve essere un artefatto vecchio."""
    assert COMMITTATO.exists(), "manca schede/monomi/monomi.pdf (make -C schede/monomi)"
    committato = caratteri(estrai_testo(COMMITTATO))
    dal_sorgente = caratteri(estrai_testo(_scheda()))
    assert committato == dal_sorgente, (
        "il PDF committato non è quello che il .tex produce — ricompila con "
        "`make -C schede/monomi`"
    )


def test_il_confronto_sa_fallire_senza_una_riga() -> None:
    """Tolta una riga dal sorgente, la misura la nomina.

    Una prova che non può fallire non è una prova: si toglie «Divisione» e si
    ricompila. La misura non deve più trovare quella riga, e una sola.
    """
    sorgente = SORGENTE.read_text(encoding="utf-8")
    inizio = sorgente.index("\\riga{\\voce{Divisione}")
    fine = sorgente.index("\\riga{", inizio + 10)
    mutato = sorgente[:inizio] + sorgente[fine:]
    assert "\\voce{Divisione}" not in mutato

    cartella = Path(tempfile.mkdtemp(prefix="scheda-monomi-senza-"))
    pdf = costruisci(cartella / "senza", mutato)
    misure = _misura(pdf, cartella / "misura", tollera_mancanti=True)
    mancanti = [voce["voce"] for voce in VOCI if voce["voce"] not in misure]
    assert mancanti == ["Divisione"], (
        "tolto il blocco della Divisione, la misura dovrebbe perdere quella riga e una "
        f"sola: ha perso {mancanti}"
    )


def test_l_ordine_delle_forme_sa_fallire() -> None:
    """Girata una forma, la firma dei colori se ne accorge.

    Si ricompila la scheda col triangolo al posto del quadrato nella moltiplicazione:
    la firma comincia col rosso e le coppie non sono più quelle della legenda. Se
    questa prova passasse, la misura dell'ordine sarebbe cieca.
    """
    sorgente = SORGENTE.read_text(encoding="utf-8")
    prima = "$(2\\,\\formaQuadrato^{2}\\formaTriangolo)"
    assert prima in sorgente, "il sorgente è cambiato di forma: la prova d'ordine non sa più girarlo"
    mutato = sorgente.replace(prima, "$(2\\,\\formaTriangolo^{2}\\formaTriangolo)", 1)

    cartella = Path(tempfile.mkdtemp(prefix="scheda-monomi-girata-"))
    pdf = costruisci(cartella / "girata", mutato)
    misure = _misura(pdf, cartella / "misura")
    firma = misure["Moltiplicazione"]["firme"][0]  # type: ignore[index]
    assert firma[0] == "rosso", (
        "girato il quadrato in triangolo, la firma dovrebbe cominciare col rosso: "
        f"comincia con «{firma[0]}» — la misura dell'ordine non se n'è accorta"
    )


# ------------------------------------------------------------ senza pytest


def main() -> int:
    """Tutte le prove, una dopo l'altra, senza pytest (dove pytest non c'è)."""
    prove = [
        (nome, oggetto)
        for nome, oggetto in sorted(globals().items())
        if nome.startswith("test_") and callable(oggetto)
    ]
    rossi = 0
    for nome, prova in prove:
        try:
            prova()
        except SystemExit as uscita:
            print(f"SKIP {nome}: {uscita}")
            continue
        except AssertionError as guasto:
            rossi += 1
            print(f"ROSSO {nome}\n{guasto}\n")
        else:
            print(f"VERDE {nome}")
    print(f"\n{len(prove) - rossi}/{len(prove)} verdi" if rossi else f"\n{len(prove)}/{len(prove)} verdi")
    return 1 if rossi else 0


if __name__ == "__main__":
    raise SystemExit(main())
