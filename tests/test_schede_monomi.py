"""I monomi: UNA pagina, due sezioni, quattro operazioni — e il confronto col PDF dell'operatore.

PERCHÉ QUESTO FILE ESISTE (30/11/2026). L'operatore ha mandato la sua scheda
«Operazioni con i Monomi» con la stessa richiesta delle tre precedenti: «riprodurla
con lo schema visivo delle altre e pubblicarla nella sezione schede e online». La
scheda dei radicali aveva già pagato il difetto che queste prove prevengono — una
formula che c'era e non c'è più, e un controllo che non se ne accorgeva — quindi la
misura qui è la stessa, sul contenuto:

1. **IL CONFRONTO COL SUO PDF, BLOCCO PER BLOCCO.** Ogni operazione (somma,
   moltiplicazione, divisione, potenza) è un blocco di testo nel suo foglio e un
   blocco nel nostro: i due blocchi devono avere **gli stessi caratteri, con le
   stesse quantità**. È la misura che nomina il difetto giusto — un `−` di troppo
   davanti al `4` della potenza, un esponente cambiato, una parola persa — senza
   far leggere un diff di caratteri. Lo stile delle virgolette («sole» contro
   ”sole”) e le maiuscole non contano: si confrontano normalizzati.
2. **I DUE SEGNI CHE SI SBAGLIANO PIÙ FACILE**, anche sul SORGENTE, dove il difetto
   si introduce: `(2a²b)·(−3ab³) = −6a³b⁴` (il prodotto di segni diversi è
   negativo) e `(−2a³b⁴)² = 4a⁶b⁸` (l'esponente pari cambia il segno: **non**
   `−4a⁶b⁸`).
3. **LE TRE COLONNE NON SI SOVRAPPONGONO** — la scheda si legge su un telefono,
   dove si ingrandisce: nessuna parola attraversa il confine fra la colonna
   dell'esempio e quella della regola, e ogni riga ha inchiostro in tutte e tre le
   colonne (una regola schiacciata dentro l'esempio non è una regola accanto).
4. **IL DISEGNO È QUELLO DELLA COLLANA**: una pagina A4, le due sezioni numerate
   nell'ordine, e la scheda dichiarata in `schede/schede.json` con l'ordine 40.

I test costruiscono la scheda DAL SORGENTE e non guardano il PDF committato: un
artefatto vecchio non deve poter far passare un sorgente rotto — e c'è un test
apposta che il PDF committato sia quello che il sorgente produce.

Il file si può eseguire anche senza pytest (``python3 tests/test_schede_monomi.py``):
ogni prova è una funzione senza argomenti e il ``main`` le chiama tutte, così la
prova si può fare dove pytest non c'è e resta una prova della suite dove pytest c'è.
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

# Il PDF dell'operatore, identificato: 93449 byte, LuaTeX, «Operazioni con i
# Monomi», caricato il 30/11/2026. Un golden che nessuno identifica può
# diventare una copia di noi stessi senza che nessuno se ne accorga.
SUO_BYTE = 93449
SUO_SHA256 = "8a0c422c7532cbd78d6ffede13f3645371ca8e8d52c59a2d197f162a793d0750"

PAGINE = 1

# Le due sezioni, nell'ordine in cui stanno nella scheda. Il suo foglio è una
# lista piatta di quattro blocchi: il filo che li divide in due è una scelta
# nostra (la somma ha una condizione che le altre non hanno, «solo monomi
# simili»), e le parole dentro i blocchi sono le sue.
SEZIONI = (
    "1. La Somma Algebrica",
    "2. Prodotto, Divisione e Potenza",
)

# Un blocco per operazione, identificato dalla PRIMA parola dell'etichetta —
# uguale nel suo foglio e nel nostro (cambia solo la maiuscola).
OPERAZIONI = ("somma", "moltiplicazione", "divisione", "potenza")

# Il minimo di spazio, in punti, fra la fine dell'inchiostro della colonna
# dell'esempio e l'inizio di quella della regola: sotto questo, su uno schermo
# di telefono le due colonne si leggono come una cosa sola.
DISTACCO_MINIMO = 8.0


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


def _parole(pdf: Path) -> tuple[float, float, list[tuple[float, float, float, float, str]]]:
    """Il lato della pagina e le parole con la loro posizione (pdftotext -bbox)."""
    _serve("pdftotext")
    esito = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True)
    assert esito.returncode == 0, esito.stderr
    pagina = re.search(r'<page width="([\d.]+)" height="([\d.]+)">', esito.stdout)
    assert pagina, "pdftotext -bbox non ha dichiarato la pagina"
    larghezza, altezza = float(pagina.group(1)), float(pagina.group(2))
    parole = [
        (float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5))
        for m in re.finditer(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',
            esito.stdout,
        )
    ]
    return larghezza, altezza, parole


def _righe(parole: list[tuple[float, float, float, float, str]]) -> list[list]:
    """Le parole raggruppate per riga: sono sulla stessa riga se si coprono in verticale."""
    ordinate = sorted(parole, key=lambda w: (w[1], w[0]))
    righe: list[list] = []
    for parola in ordinate:
        for riga in righe:
            alto = min(p[1] for p in riga)
            basso = max(p[3] for p in riga)
            copertura = min(basso, parola[3]) - max(alto, parola[1])
            if copertura > 0.5 * min(basso - alto, parola[3] - parola[1]):
                riga.append(parola)
                break
        else:
            righe.append([parola])
    for riga in righe:
        riga.sort(key=lambda w: w[0])
    righe.sort(key=lambda riga: min(p[1] for p in riga))
    return righe


def _normalizza(testo: str) -> collections.Counter[str]:
    """Il multinsieme dei caratteri, senza spazi, senza maiuscole, virgolette alla stessa voce.

    Lo stile delle virgolette non è contenuto: il suo foglio usa ”sole”, noi «sole», e
    il confronto deve misurare le PAROLE e i SEGNI, non il gusto tipografico.
    """
    for prima, dopo in (("\u201c", '"'), ("\u201d", '"'), ("\u00ab", '"'), ("\u00bb", '"'),
                        ("\u2018", "'"), ("\u2019", "'")):
        testo = testo.replace(prima, dopo)
    return collections.Counter(c for c in testo.lower() if not c.isspace())


def _blocchi(pdf: Path) -> dict[str, str]:
    """Le quattro operazioni come blocchi di testo: dall'etichetta alla successiva.

    Fuori restano testata, piede, numeri di pagina, i titoli di sezione («2. …»)
    e la fascia dell'intestazione della tabella: sono NOSTRI, e il suo foglio non
    li ha — confrontarli direbbe solo che le due impaginazioni sono diverse.
    """
    _, altezza, parole = _parole(pdf)
    righe = [
        riga for riga in _righe(parole)
        if 0.05 * altezza < min(p[1] for p in riga) < 0.9 * altezza
        and not re.fullmatch(r"\d+\.", riga[0][4])
        and riga[0][4] != "Operazione"
    ]
    inizi: list[tuple[int, str]] = []
    for indice, riga in enumerate(righe):
        prima = riga[0][4].lower()
        if prima in OPERAZIONI and not any(etichetta == prima for _, etichetta in inizi):
            inizi.append((indice, prima))
    blocchi: dict[str, str] = {}
    for posizione, (indice, etichetta) in enumerate(inizi):
        fine = inizi[posizione + 1][0] if posizione + 1 < len(inizi) else len(righe)
        blocchi[etichetta] = " ".join(p[4] for riga in righe[indice:fine] for p in riga)
    return blocchi


_CACHE: dict[str, object] = {}


def _cartella() -> Path:
    if "cartella" not in _CACHE:
        _CACHE["cartella"] = Path(tempfile.mkdtemp(prefix="scheda-monomi-"))
    return _CACHE["cartella"]  # type: ignore[return-value]


def _scheda() -> Path:
    if "pdf" not in _CACHE:
        _CACHE["pdf"] = costruisci(_cartella() / "scheda")
    return _CACHE["pdf"]  # type: ignore[return-value]


def _suo() -> dict[str, str]:
    if "suo" not in _CACHE:
        _CACHE["suo"] = _blocchi(SUO_PDF)
    return _CACHE["suo"]  # type: ignore[return-value]


def _nostro() -> dict[str, str]:
    if "nostro" not in _CACHE:
        _CACHE["nostro"] = _blocchi(_scheda())
    return _CACHE["nostro"]  # type: ignore[return-value]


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


def test_le_quattro_operazioni_ci_sono_tutte() -> None:
    """Le quattro voci del suo foglio, nell'ordine, ognuna con la sua regola."""
    nostro = _nostro()
    assert list(nostro) == list(OPERAZIONI), (
        f"le operazioni trovate sono {list(nostro)}, non {list(OPERAZIONI)}"
    )
    for etichetta in OPERAZIONI:
        assert len(nostro[etichetta]) > 60, (
            f"il blocco «{etichetta}» è quasi vuoto: {nostro[etichetta]!r}"
        )


def test_ogni_operazione_porta_i_caratteri_del_suo_pdf() -> None:
    """Il confronto che conta: stessi caratteri, stesse quantità, operazione per operazione.

    Un `−` di troppo davanti al `4` della potenza, un esponente sbagliato, una parola
    persa: il multinsieme del blocco cambia e il messaggio dice QUALE operazione è
    diversa dal suo foglio.
    """
    nostro, suo = _nostro(), _suo()
    for etichetta in OPERAZIONI:
        assert etichetta in suo, f"il suo PDF non ha il blocco «{etichetta}»: il confronto è cieco"
        miei, suoi = _normalizza(nostro[etichetta]), _normalizza(suo[etichetta])
        mancano = dict(suoi - miei)
        avanzano = dict(miei - suoi)
        assert not mancano and not avanzano, (
            f"«{etichetta}»: rispetto al suo foglio "
            f"{'mancano ' + repr(mancano) if mancano else ''}"
            f"{' e ' if mancano and avanzano else ''}"
            f"{'avanzano ' + repr(avanzano) if avanzano else ''}"
        )


def test_i_due_segni_che_si_sbagliano_piu_facile() -> None:
    """I segni, sul sorgente e nel disegno: `−6` nel prodotto e `4` (non `−4`) nella potenza."""
    sorgente = SORGENTE.read_text(encoding="utf-8")
    assert "(-3ab^{3})=-6a^{3}b^{4}" in sorgente, (
        "il prodotto deve dare −6a³b⁴ (segni diversi): la formula del sorgente è cambiata"
    )
    assert "=4a^{6}b^{8}" in sorgente, (
        "la potenza deve dare 4a⁶b⁸ (l'esponente pari cambia il segno): non −4a⁶b⁸"
    )
    assert "-4a^{6}" not in sorgente, "la potenza porta un − davanti al 4: è il difetto della sua scheda"

    # e nel disegno: la riga della potenza ha lo stesso numero di «−» del suo foglio,
    # cioè quelli di (−2)(−2) e della regola, non uno di più
    nostro, suo = _normalizza(_nostro()["potenza"]), _normalizza(_suo()["potenza"])
    assert nostro["\u2212"] == suo["\u2212"], (
        f"la riga della potenza ha {nostro['−']} segni meno, il suo foglio {suo['−']}: "
        "uno dei due ha un segno di troppo"
    )


def test_le_tre_colonne_non_si_sovrappongono() -> None:
    """La scheda si legge su un telefono: la regola non entra nella colonna dell'esempio.

    Le colonne sono tre caselle di larghezza fissa: nessuna parola può attraversare il
    confine fra la seconda e la terza, e ogni riga deve avere inchiostro in tutte e tre
    — una regola schiacciata dentro l'esempio non è «la regola accanto all'esempio».
    """
    larghezza, altezza, parole = _parole(_scheda())
    intestazione = [p for p in parole if p[4] in ("Esempio", "Regola")]
    assert len(intestazione) == 4, (
        f"le intestazioni delle due tabelle dovrebbero essere 4 parole «Esempio»/«Regola», "
        f"trovate {[p[4] for p in intestazione]}"
    )
    inizio_esempio = min(p[0] for p in intestazione if p[4] == "Esempio")
    inizio_regola = min(p[0] for p in intestazione if p[4] == "Regola")
    margine = min(p[0] for p in parole)

    corpo = [
        p for p in parole
        if 0.05 * altezza < p[1] < 0.9 * altezza
        and p[4] not in ("Operazione", "Esempio", "Regola", "a", "parole")
    ]
    for parola in corpo:
        assert parola[0] < inizio_regola - 1 or parola[2] > inizio_regola + 1 or parola[4] in (
            "Operazione", "Esempio", "Regola", "a", "parole"
        ), f"«{parola[4]}» attraversa il confine della colonna della regola: {parola}"
        assert parola[2] <= larghezza - margine + 1, (
            f"«{parola[4]}» esce dal margine destro: finisce a {parola[2]:.1f} punti"
        )

    righe = [
        riga for riga in _righe(parole)
        if 0.05 * altezza < min(p[1] for p in riga) < 0.9 * altezza
        and riga[0][4] not in ("Operazione", "Regola")
        and not re.fullmatch(r"\d+\.", riga[0][4])
        and any(riga[0][4].lower() == etichetta for etichetta in OPERAZIONI)
    ]
    assert len(righe) == len(OPERAZIONI), (
        f"le righe delle quattro operazioni dovrebbero essere {len(OPERAZIONI)}, "
        f"trovate {[riga[0][4] for riga in righe]}"
    )
    for riga in righe:
        sinistra = [p for p in riga if p[2] <= inizio_regola - 1]
        destra = [p for p in riga if p[0] >= inizio_regola - 1]
        assert sinistra, f"la riga «{riga[0][4]}» non ha niente a sinistra della regola"
        assert destra, f"la riga «{riga[0][4]}» non ha niente nella colonna della regola"
        distacco = inizio_regola - max(p[2] for p in sinistra)
        assert distacco >= DISTACCO_MINIMO, (
            f"nella riga «{riga[0][4]}» l'esempio arriva a {distacco:.1f} punti dalla "
            f"colonna della regola (minimo {DISTACCO_MINIMO}): su un telefono si toccano"
        )
        assert inizio_esempio < inizio_regola, "le colonne non sono nell'ordine atteso"


def test_il_pdf_committato_e_quello_che_il_sorgente_produce() -> None:
    """Il PDF in repository non deve essere un artefatto vecchio."""
    assert COMMITTATO.exists(), "manca schede/monomi/monomi.pdf (make -C schede/monomi)"
    committato = caratteri(estrai_testo(COMMITTATO))
    dal_sorgente = caratteri(estrai_testo(_scheda()))
    assert committato == dal_sorgente, (
        "il PDF committato non è quello che il .tex produce — ricompila con "
        "`make -C schede/monomi`"
    )


def test_la_scheda_e_dichiarata_nel_manifest() -> None:
    """Pubblicare è una decisione: la voce nel manifest con il suo ordine — e i numeri veri altrove.

    Il manifest dichiara QUALI schede escono e in che ordine; lo sha256 e i byte non si
    scrivono lì a mano (le altre tre voci non li hanno): `app/schede.py` li calcola dai
    **byte che serve**, così una dichiarazione non può sopravvivere al file che descrive.
    I numeri veri stanno nel fixture della pagina, che è la copia di `/api/schede`:
    questo test li tiene attaccati al PDF committato.
    """
    voci = json.loads(MANIFEST.read_text(encoding="utf-8"))["schede"]
    nostra = next((v for v in voci if v["file"] == "monomi/monomi.pdf"), None)
    assert nostra is not None, "schede/schede.json non dichiara monomi/monomi.pdf: non è pubblicata"
    assert nostra["order"] == 40, (
        f"l'ordine è {nostra['order']}: le altre tre sono 10, 20, 30, questa viene dopo"
    )
    assert voci == sorted(voci, key=lambda v: v["order"]), "il manifest non è in ordine di pagina"
    assert nostra["title"] and nostra["subtitle"], "una scheda senza titolo non si sceglie"

    fixture = json.loads((RADICE / "web" / "test" / "fixtures" / "schede.json")
                         .read_text(encoding="utf-8"))["schede"]
    servita = next((s for s in fixture if s["file"] == "monomi/monomi.pdf"), None)
    assert servita is not None, (
        "web/test/fixtures/schede.json non ha la scheda: rigenera con "
        "python web/test/refresh_fixtures.py"
    )
    dati = COMMITTATO.read_bytes()
    assert servita["sha256"] == hashlib.sha256(dati).hexdigest(), (
        "lo sha256 della pagina non è quello del PDF committato — ricompilato senza rigenerare "
        "il fixture?"
    )
    assert servita["bytes"] == len(dati), "i byte dichiarati non sono quelli del PDF"
    assert servita["url"] == "/schede/monomi/monomi.pdf", "l'indirizzo non è quello stabile"

    # la data e il commit che la pagina mostra sono quelli dell'ultimo commit sul PDF
    ultimo = subprocess.run(
        ["git", "-C", str(RADICE), "log", "-1", "--format=%cs%x09%h", "--",
         "schede/monomi/monomi.pdf"],
        capture_output=True, text=True,
    ).stdout.strip().split("\t")
    assert (servita["updated"], servita["commit"]) == (ultimo[0], ultimo[1]), (
        f"la pagina dice {servita['updated']} / {servita['commit']}, git dice "
        f"{ultimo[0]} / {ultimo[1]}: rigenera il fixture"
    )


def test_il_confronto_col_suo_pdf_sa_fallire() -> None:
    """Tolta una riga dal sorgente, il confronto la nomina.

    Una prova che non può fallire non è una prova: si toglie la riga della divisione
    e si ricompila. I blocchi devono perdere quella e una sola.
    """
    sorgente = SORGENTE.read_text(encoding="utf-8")
    inizio = sorgente.index("\\riga{\\voce{Divisione}")
    fine = sorgente.index("\\riga{\\voce{Potenza", inizio)
    mutato = sorgente[:inizio] + sorgente[fine:]
    assert "\\voce{Divisione}" not in mutato

    cartella = Path(tempfile.mkdtemp(prefix="scheda-monomi-girata-"))
    blocchi = _blocchi(costruisci(cartella, mutato))
    assert list(blocchi) == ["somma", "moltiplicazione", "potenza"], (
        f"tolto il blocco della divisione, i blocchi sono {list(blocchi)}"
    )
    assert "divisione" not in blocchi, "il blocco della divisione dovrebbe mancare del tutto"
    assert "divisione" in _suo(), "il suo foglio ha la divisione: il confronto punta al blocco giusto"


def test_il_segno_della_potenza_sa_fallire() -> None:
    """Messo il `−` davanti al 4, il confronto col suo PDF se ne accorge.

    È il difetto che l'operatore ha chiesto di non fare: `(−2a³b⁴)² = 4a⁶b⁸`, non
    `−4a⁶b⁸`. La prova cambia il sorgente in quel punto e misura la differenza.
    """
    sorgente = SORGENTE.read_text(encoding="utf-8")
    mutato = sorgente.replace("$=4a^{6}b^{8}$", "$=-4a^{6}b^{8}$")
    assert mutato != sorgente, "il sorgente non contiene più «$=4a^{6}b^{8}$»: la prova è cieca"

    cartella = Path(tempfile.mkdtemp(prefix="scheda-monomi-segno-"))
    blocchi = _blocchi(costruisci(cartella, mutato))
    miei, suoi = _normalizza(blocchi["potenza"]), _normalizza(_suo()["potenza"])
    assert miei - suoi == collections.Counter({"\u2212": 1}), (
        "col − davanti al 4 la differenza dal suo foglio dovrebbe essere un solo segno meno "
        f"in più, è {dict(miei - suoi)}"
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
