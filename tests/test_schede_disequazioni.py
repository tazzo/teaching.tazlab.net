"""Disequazioni di 1° grado: la scheda PROCEDURALE — e per questo senza forme.

PERCHÉ QUESTA PROVA È DIVERSA DALLE ALTRE (3/12/2026). L'operatore ha dettato
questa scheda con una frase che vale più di tutte le regole della collana:
«questa non è da fare con uno schema visuale perché questi qua sono solo i
passaggi per risolvere una disequazione di primo grado». Le altre schede
sostituiscono le lettere con le forme colorate e le prove misurano che di
lettere non ne resti nessuna; qui il verso è l'opposto — in una scheda
procedurale la formula è un'istruzione da eseguire, quindi la ``x`` e i numeri
si scrivono come si scrivono, e le forme non devono comparire. Una prova
copiata dalle altre nascerebbe rossa per costruzione, e peggio: certificherebbe
una scheda che l'operatore non ha chiesto.

Le misure, quindi:

1. **UNA PAGINA A4** — la richiesta di sempre, misurata con ``pdfinfo`` su una
   compilazione fresca del sorgente.
2. **I QUATTRO PASSAGGI**, con le parole del suo PDF, **in ordine**, e il passo
   4 con la frase che lui ha dettato: «Dividi ambo i membri per il numero che
   sta davanti alla x» — non la versione generica «dividi il numero a destra».
3. **I DUE ESEMPI** del passo finale, uno con coefficiente positivo (il verso
   resta uguale) e uno con coefficiente negativo (il verso gira), e **i conti
   verificati**: ogni passaggio della catena deve avere lo stesso insieme di
   soluzioni del precedente, controllato su una griglia di valori di ``x``. Un
   esempio sbagliato in una scheda di matematica è peggio di nessun esempio.
4. **LA TABELLA DEI CASI PARTICOLARI** — frase vera / frase falsa, con i suoi
   quattro esempi numerici.
5. **NIENTE FORME, E LA ``x`` SÌ** — nessun ``\\forma*`` nel sorgente, e la
   ``x`` dentro le formule. È la regola di QUESTA scheda, ed è quella che le
   altre schede vietano: la prova che sa fallire lo dimostra in due versi.
6. **IL DISEGNO È QUELLO DELLA COLLANA** — testata, piede «Pagina 1 di 1»,
   dichiarata in ``schede/schede.json`` con l'ordine 50, e il PDF committato
   uguale a quello che il sorgente produce.

L'ordine delle righe si legge dalla GEOMETRIA, non dal dump: le colonne della
libreria sono ``p{}``, e sia il dump normale sia quello con ``-layout`` spostano il
contenuto delle celle (la colonna «Passo» finisce dopo le altre, o una frase si
spezza in mezzo perché nella riga c'è il testo di un'altra colonna). Per le PAROLE
si usa perciò il dump normale, dove ogni cella è un blocco contiguo — una frase
di una cella si legge intera; per l'ORDINE si usano le coordinate delle parole
(``pdftotext -bbox``), che è l'unica cosa che dice davvero dove sta una riga.

Il file si può eseguire anche senza pytest (``python3 tests/test_schede_disequazioni.py``):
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
SORGENTE = SCHEDE / "disequazioni" / "disequazioni.tex"
COMMITTATO = SCHEDE / "disequazioni" / "disequazioni.pdf"
MANIFEST = SCHEDE / "schede.json"
SUO_PDF = RADICE / "tests" / "golden" / "schede" / "disequazioni-operatore.pdf"

# Il PDF dell'operatore (caricato il 3/12/2026, «Disequazioni-di-1-grado-Materiale-
# compensativo.pdf»), identificato: un golden che nessuno identifica può diventare
# una copia di noi stessi senza che nessuno se ne accorga.
SUO_BYTE = 121550
SUO_SHA256 = "f9222c99f49021dcdbbd950b7c8031f52d945858842d1b9cdcbc4f038752965e"

PAGINE = 1
ORDINE = 50

# La prima parola di ognuno dei quattro passaggi: serve a misurarne la POSIZIONE (una
# parola per passo, che nel foglio compare una volta sola). È anche il modo di provare
# che i passaggi si susseguono dall'alto in basso e non sono messi in fila a caso.
PRIME_PAROLE = ("Togli", "Sposta", "Somma", "Trova")

# I quattro passaggi del suo foglio, nell'ordine in cui stanno nella scheda. Sono
# piegati (minuscolo, senza spazi) perché si cercano nel testo estratto dal PDF, dove
# una cella che va a capo spezza le parole in due righe.
PASSI = (
    "togliparentesiedenominatori",
    "spostaitermini",
    "sommaiterminisimili",
    "trovalax",
)

# La frase del passo 4: quella dettata dall'operatore, al posto della generica
# «dividi il numero a destra per il numero davanti alla x» del suo PDF.
FRASE_AMBO = "dividiamboimembriperilnumerochestadavantiallax"
FRASE_GENERICA = "dividiilnumeroadestra"  # la versione del suo PDF che lui non vuole più

# Le parole della regola del segno, come le ha chieste lui nella dettatura.
SEGNO = (
    "ilversorestauguale",
    "girailverso",
    ">diventa<",
    "≥diventa≤",
)

# I DUE ESEMPI — la catena dei passaggi e, per ognuno, la funzione che dice se la
# disequazione di quel passo è vera per un dato valore di x. `catena` è la coppia
# (testo, verità): il testo si cerca nel sorgente e nel PDF piegato, la verità si usa
# per provare che ogni passaggio ha le stesse soluzioni del precedente.
ESEMPI = (
    {
        "nome": "positivo",
        "coefficiente": 2,
        "segno": "+",
        "verso": "resta uguale",
        "catena": (
            ("2x-3>5", lambda x: 2 * x - 3 > 5),
            ("2x>5+3", lambda x: 2 * x > 5 + 3),
            ("2x>8", lambda x: 2 * x > 8),
            ("x>8/2", lambda x: x > 8 / 2),
            ("x>4", lambda x: x > 4),
        ),
        "soluzione": lambda x: x > 4,
        "verifica": (5, True),   # un numero dalla parte giusta: torna vera
        "escluso": (3, False),   # uno dall'altra parte: non torna
    },
    {
        "nome": "negativo",
        "coefficiente": -2,
        "segno": "−",
        "verso": "gira il verso",
        "catena": (
            ("-2x>6", lambda x: -2 * x > 6),
            ("x<6/-2", lambda x: x < 6 / -2),
            ("x<-3", lambda x: x < -3),
        ),
        "soluzione": lambda x: x < -3,
        "verifica": (-4, True),
        "escluso": (-2, False),
    },
    {
        # il terzo caso non è un terzo esempio: è lo stesso esame del verso con il
        # «≥», che nella scheda sta nella riga del coefficiente negativo (≥ gira in ≤)
        "nome": "negativo con ≥",
        "coefficiente": -2,
        "segno": "−",
        "verso": "gira il verso",
        "catena": (
            ("-2x+1≥7", lambda x: -2 * x + 1 >= 7),
            ("-2x≥6", lambda x: -2 * x >= 6),
            ("x≤-3", lambda x: x <= -3),
        ),
        "soluzione": lambda x: x <= -3,
        "verifica": (-3, True),
        "escluso": (0, False),
    },
)

# I CASI PARTICOLARI — la tabella che c'è nel suo foglio e che deve restare.
CASI = {
    "vera": ("sempreverificata", "∀x∈r", ("0>-3", "0≤4")),
    "falsa": ("impossibile", "∄x∈r", ("0>5", "0<-2")),
}

# Quante formule della scheda devono portare la x, come minimo: i passaggi del
# trasporto, i due esempi (cinque + tre passaggi), i casi particolari. Sotto questa
# soglia la scheda non sta più scrivendo le disequazioni con la x.
MINIMO_FORMULE_CON_X = 8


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
    (destinazione / "disequazioni.tex").write_text(sorgente, encoding="utf-8")
    ambiente = {**dict(os.environ), "TEXINPUTS": f".:{SCHEDE}:"}
    for _ in range(2):  # due passate: la seconda serve al «Pagina n di N» del piede
        esito = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "disequazioni.tex"],
            cwd=destinazione,
            env=ambiente,
            capture_output=True,
            text=True,
        )
        if esito.returncode != 0:
            coda = "\n".join(esito.stdout.splitlines()[-15:])
            raise AssertionError(f"pdflatex è uscito {esito.returncode}:\n{coda}")
    return destinazione / "disequazioni.pdf"


def estrai_testo(pdf: Path, layout: bool = False) -> str:
    """Il testo del PDF.

    Di norma il dump normale: dentro una cella il testo resta un blocco unico, così una
    frase che va a capo in mezzo si legge intera. Con ``layout`` le colonne si
    allineano a spazi, e una frase spezzata si ritrova mescolata a quella accanto —
    utile per guardare la pagina, non per cercare le parole.
    """
    _serve("pdftotext")
    comando = ["pdftotext", str(pdf), "-"]
    if layout:
        comando.insert(1, "-layout")
    esito = subprocess.run(comando, capture_output=True, text=True)
    assert esito.returncode == 0, esito.stderr
    return esito.stdout


def parole(pdf: Path) -> list[tuple[str, float, float, float, float]]:
    """Le parole del PDF con la loro posizione: (testo, x0, y0, x1, y1), in punti.

    L'asse y cresce verso il BASSO: una riga più in basso ha una y più grande.
    """
    _serve("pdftotext")
    esito = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True)
    assert esito.returncode == 0, esito.stderr
    return [
        (m.group(5), float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)))
        for m in re.finditer(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',
            esito.stdout,
        )
    ]


def quota(pdf: Path, parola: str) -> float:
    """La y della parola: serve a dire se una riga sta sopra o sotto un'altra."""
    trovate = [y for testo, _x0, y, _x1, _y1 in parole(pdf) if testo == parola]
    assert len(trovate) == 1, f"«{parola}» compare {len(trovate)} volte: la quota non è una sola"
    return trovate[0]


def caratteri(contenuto: str) -> collections.Counter[str]:
    """Il contenuto come multinsieme di caratteri: gli spazi (e gli a-capo) fuori."""
    return collections.Counter(c for c in contenuto.replace("\u00a0", " ") if not c.isspace())


def piega(contenuto: str) -> str:
    """Il testo ridotto a una forma confrontabile: minuscolo, senza spazi.

    I segni si portano a una voce sola: il meno della matematica è «−» (U+2212), non
    l'hyphen della tastiera, e una virgoletta tipografica non è un apice dritto. Si
    tolgono anche gli spazi, perché una cella che va a capo in mezzo a «da tenere a
    mente» non deve far fallire un confronto sulle parole.
    """
    for prima, dopo in (("\u2212", "-"), ("\u2013", "-"), ("\u2014", "-"),
                        ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
                        ("\u00a0", " ")):
        contenuto = contenuto.replace(prima, dopo)
    return re.sub(r"\s+", "", contenuto).lower()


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


def formule_del_sorgente(testo: str | None = None) -> list[str]:
    """I segmenti in matematica del sorgente, uno per formula scritta.

    Due modi, e vanno presi tutti e due: `$…$` per le disequazioni, `\\(…\\)` per la
    ``x`` e i simboli che stanno dentro una frase. Guardare solo uno dei due lascerebbe
    una porta per cui una formula può sparire senza che nessuno la conti.
    """
    sorgente = testo if testo is not None else SORGENTE.read_text(encoding="utf-8")
    dollari = re.findall(r"\$([^$]+)\$", sorgente, re.DOTALL)
    tonde = re.findall(r"\\\((.+?)\\\)", sorgente, re.DOTALL)
    return dollari + tonde


def senza_commenti(testo: str) -> str:
    """Il sorgente senza i commenti LaTeX: quello che il compilatore disegna davvero.

    Un commento che nomina ``\\formaQuadrato`` per spiegare perché NON si usa non è una
    forma disegnata, e non deve far fallire la prova (il commento di testa di questa
    scheda la nomina tutte e quattro, apposta). Si tiene il ``\\%``, che è una
    percentuale vera, e si toglie il resto della riga.
    """
    righe = []
    for riga in testo.splitlines():
        riga = re.sub(r"(?<!\\)%.*", "", riga)
        righe.append(riga)
    return "\n".join(righe)


def forme_usate(testo: str) -> list[str]:
    """I comandi ``\\forma…`` DISEGNATI dal sorgente — qui devono essere ZERO."""
    return sorted(set(re.findall(r"\\forma[A-Za-z]*", senza_commenti(testo))))


def equivalenza(
    catena: tuple[tuple[str, object], ...],
    da: float = -8.0,
    a: float = 8.0,
    passo: float = 0.5,
) -> list[str]:
    """I passi in cui ``catena`` non è più la stessa disequazione del passo prima.

    Ogni anello della catena è una funzione di x che dice se QUEL passo è vero: se due
    anelli consecutivi non hanno le stesse risposte su tutta la griglia, fra i due è
    cambiato qualcosa che non si poteva cambiare (un verso girato a sproposito, un
    numero sbagliato, un segno perso). Una lista vuota è una catena giusta.
    """
    grid: list[float] = []
    valore = da
    while valore <= a + 1e-9:
        grid.append(round(valore, 6))
        valore += passo
    guasti: list[str] = []
    for (prima, verita_prima), (dopo, verita_dopo) in zip(catena, catena[1:]):
        diversi = [x for x in grid if verita_prima(x) != verita_dopo(x)]  # type: ignore[operator]
        if diversi:
            guasti.append(
                f"«{prima}» e «{dopo}» non dicono la stessa cosa "
                f"(differiscono su x = {diversi[:3]})"
            )
    return guasti


def operatore(testo: str) -> str:
    """Il simbolo di relazione di un passo: ``>``, ``<``, ``≥`` o ``≤``."""
    trovato = re.search(r"[<>≥≤]", testo)
    assert trovato, f"«{testo}» non ha un simbolo di relazione"
    return trovato.group(0)


def _frazione_in_latex(passo: str) -> str:
    """«x>8/2» → «x>\\dfrac{8}{2}»: come la scheda scrive il passo della divisione."""
    simbolo = operatore(passo)
    sinistra, destra = passo.split(simbolo, 1)
    numeratore, denominatore = destra.split("/", 1)
    return f"{sinistra}{simbolo}\\dfrac{{{numeratore}}}{{{denominatore}}}"


# ------------------------------------------------------------------ il PDF nostro

_CACHE: dict[str, object] = {}


def _cartella() -> Path:
    if "cartella" not in _CACHE:
        _CACHE["cartella"] = Path(tempfile.mkdtemp(prefix="scheda-disequazioni-"))
    return _CACHE["cartella"]  # type: ignore[return-value]


def _scheda() -> Path:
    if "pdf" not in _CACHE:
        _CACHE["pdf"] = costruisci(_cartella() / "scheda")
    return _CACHE["pdf"]  # type: ignore[return-value]


def _testo() -> str:
    if "testo" not in _CACHE:
        _CACHE["testo"] = piega(estrai_testo(_scheda()))
    return _CACHE["testo"]  # type: ignore[return-value]


# --------------------------------------------------------------------- le prove


def test_il_golden_e_il_pdf_dell_operatore() -> None:
    """Il metro del contenuto è il suo foglio, e si sa quale file è."""
    assert SUO_PDF.is_file(), f"manca {SUO_PDF}"
    dati = SUO_PDF.read_bytes()
    assert len(dati) == SUO_BYTE, f"il suo PDF è di {len(dati)} byte, non {SUO_BYTE}: è un altro file"
    assert hashlib.sha256(dati).hexdigest() == SUO_SHA256, "il suo PDF non ha lo sha256 atteso"
    # e il suo foglio è una pagina A4 anche lui: il confronto è fra due cose uguali
    assert pagine(SUO_PDF) == PAGINE


def test_la_scheda_sta_in_una_pagina() -> None:
    """Una pagina A4: la richiesta dell'operatore, e il vincolo della collana."""
    pdf = _scheda()
    assert pagine(pdf) == PAGINE, f"la scheda ha {pagine(pdf)} pagine, non {PAGINE}"
    larghezza, altezza = misure_pagina(pdf)
    assert abs(larghezza - 595.276) < 1 and abs(altezza - 841.89) < 1, (
        f"la pagina è {larghezza} × {altezza} punti: non è A4"
    )


def test_la_testata_e_il_piede_sono_quelli_della_collana() -> None:
    """Lo stile resta quello della casa anche quando il linguaggio visivo cambia."""
    testo = _testo()
    assert "disequazionidi1°grado" in testo, "manca il titolo della scheda nella testata"
    assert "materialecompensativo·algebra" in testo, "manca l'occhiello «Materiale compensativo · Algebra»"
    assert "schedaprocedurale-disequazionidiprimogrado" in testo, "manca la riga del piede"
    assert "pagina1di1" in testo, "il piede non dice «Pagina 1 di 1»"


def test_i_quattro_passi_ci_sono_e_in_ordine() -> None:
    """I quattro passaggi del suo foglio, nell'ordine in cui si eseguono.

    La presenza si legge nel testo, l'ordine nella GEOMETRIA: la prima parola di ogni
    passo (che nel foglio è unica) deve stare più in basso di quella del passo prima.
    """
    testo = _testo()
    for passo in PASSI:
        assert passo in testo, f"manca il passo «{passo}»"
    quote = [quota(_scheda(), prima) for prima in PRIME_PAROLE]
    assert quote == sorted(quote), (
        "i quattro passaggi non sono nell'ordine, dall'alto in basso: "
        + ", ".join(f"{parola}@{y:.0f}" for parola, y in zip(PRIME_PAROLE, quote))
    )
    # e ognuno porta la sua spiegazione, non solo il titolo
    assert "eseguieventualimoltiplicazionipereliminareleparentesi" in testo
    assert "minimocomunemultiplo" in testo
    assert "chiattraversailsimbolocambiasegno" in testo
    assert "calcolainsiemetuttel" in testo


def test_il_passo_4_dice_dividi_ambo_i_membri() -> None:
    """La frase dettata dall'operatore, al posto di quella generica del suo PDF."""
    testo = _testo()
    assert FRASE_AMBO in testo, (
        "il passo 4 non dice «Dividi ambo i membri per il numero che sta davanti alla x»"
    )
    assert "attenzionealsegno" in testo, "il passo 4 ha perso l'avvertimento sul segno"
    messaggio = (
        "il passo 4 è tornato alla frase generica: l'operatore vuole «dividi ambo i "
        "membri», non «dividi il numero a destra»"
    )
    assert FRASE_GENERICA not in testo, messaggio


def test_la_regola_del_segno_e_scritta() -> None:
    """Positivo: il verso resta. Negativo: il verso gira, con i due simboli."""
    testo = _testo()
    for parola in SEGNO:
        assert parola in testo, f"manca «{parola}» nella regola del segno"
    assert "positivo(+)" in testo and "negativo(-)" in testo, (
        "i due casi del segno non sono nominati nella scheda"
    )


def test_i_due_esempi_hanno_i_loro_passaggi() -> None:
    """I due esempi sono nella scheda, passaggio per passaggio — e uno per caso.

    Il passo della divisione è scritto come frazione (``x > 8/2`` si disegna in due
    righe), quindi non si cerca nel testo estratto: si cerca nel SORGENTE, dove sta
    scritto per intero — e il conto lo verifica comunque ``test_gli_esempi_dicono_il_vero``.
    """
    testo = _testo()
    sorgente = SORGENTE.read_text(encoding="utf-8")
    for esempio in ESEMPI:
        for passo, _verita in esempio["catena"]:
            if "/" in passo:
                assert _frazione_in_latex(passo) in sorgente, (
                    f"l'esempio «{esempio['nome']}» non ha la frazione «{passo}» nel sorgente"
                )
                continue
            assert piega(passo) in testo, (
                f"l'esempio «{esempio['nome']}» non ha il passaggio «{passo}» disegnato"
            )
        assert piega(esempio["verso"]) in testo, (
            f"l'esempio «{esempio['nome']}» non dice che il verso {esempio['verso']}"
        )
        _, atteso = esempio["verifica"]
        assert atteso is True, "la verifica dichiarata non è un caso che deve tornare"


def test_gli_esempi_dicono_il_vero() -> None:
    """OGNI PASSAGGIO È LA STESSA DISEQUAZIONE DEL PRECEDENTE.

    Un esempio sbagliato in una scheda di matematica è peggio di nessun esempio: si
    controlla che ogni anello della catena abbia le stesse soluzioni del precedente su
    una griglia di valori di x, che la soluzione dichiarata sia quella della partenza,
    e che il verso sia rimasto uguale o girato secondo il segno del coefficiente.
    """
    for esempio in ESEMPI:
        catena = esempio["catena"]
        guasti = equivalenza(catena)
        assert not guasti, f"esempio «{esempio['nome']}»:\n" + "\n".join(guasti)

        primo = catena[0][1]
        for x in [i / 2 for i in range(-16, 17)]:  # da -8 a 8, mezzo punto per volta
            assert primo(x) == esempio["soluzione"](x), (  # type: ignore[operator]
                f"esempio «{esempio['nome']}»: la soluzione dichiarata non è quella "
                f"della disequazione di partenza (x = {x})"
            )

        # il verso: col coefficiente positivo resta lo stesso, col negativo gira
        verso_prima = operatore(catena[0][0])
        verso_dopo = operatore(catena[-1][0])
        if esempio["coefficiente"] > 0:
            assert verso_prima == verso_dopo, (
                f"esempio «{esempio['nome']}»: coefficiente positivo, il verso doveva "
                f"restare «{verso_prima}» ed è diventato «{verso_dopo}»"
            )
        else:
            assert verso_prima != verso_dopo, (
                f"esempio «{esempio['nome']}»: coefficiente negativo, il verso doveva "
                f"girare e è rimasto «{verso_prima}»"
            )
            assert {verso_prima, verso_dopo} in ({"<", ">"}, {"≤", "≥"}), (
                f"esempio «{esempio['nome']}»: il verso è girato fra «{verso_prima}» e "
                f"«{verso_dopo}», che non sono la coppia giusta"
            )

        # il numero scelto per il controllo torna vera la disequazione, l'altro no
        punto, atteso = esempio["verifica"]
        assert bool(primo(punto)) is atteso, (  # type: ignore[operator]
            f"esempio «{esempio['nome']}»: x = {punto} dovrebbe dare {atteso}"
        )
        punto, atteso = esempio["escluso"]
        assert bool(primo(punto)) is atteso, (  # type: ignore[operator]
            f"esempio «{esempio['nome']}»: x = {punto} dovrebbe dare {atteso}"
        )


def test_la_verifica_degli_esempi_sa_fallire() -> None:
    """Girato un verso in fondo alla catena, la misura lo nomina.

    Se questa prova passasse, la verifica dei conti sarebbe cieca: si prende la catena
    giusta dell'esempio positivo e si scambia l'ultimo passo con «x < 4».
    """
    positiva = ESEMPI[0]["catena"]
    sbagliata = positiva[:-1] + (("x<4", lambda x: x < 4),)
    assert not equivalenza(positiva), "la catena di partenza doveva essere giusta"
    guasti = equivalenza(sbagliata)
    assert guasti, "la misura non si è accorta di un verso girato: è cieca"
    assert "x<4" in " ".join(guasti)


def test_i_casi_particolari_ci_sono() -> None:
    """La tabella che resta: frase vera / frase falsa, con i suoi quattro esempi."""
    testo = _testo()
    for nome, (soluzione, quantificatore, espressioni) in CASI.items():
        assert nome in testo, f"manca la riga «{nome}» dei casi particolari"
        assert soluzione in testo, f"manca «{soluzione}» per la frase {nome}"
        assert quantificatore in testo, f"manca «{quantificatore}» per la frase {nome}"
        for espressione in espressioni:
            assert piega(espressione) in testo, f"manca l'esempio «{espressione}» ({nome})"
    # i due quantificatori si scrivono in matematica, non a parole
    sorgente = SORGENTE.read_text(encoding="utf-8")
    assert "\\forall x\\in\\mathbb{R}" in sorgente, "manca ∀x ∈ ℝ nel sorgente"
    assert "\\nexists x\\in\\mathbb{R}" in sorgente, "manca ∄x ∈ ℝ nel sorgente"


def test_niente_forme_geometriche() -> None:
    """L'ECCEZIONE DELL'OPERATORE: questa scheda è procedurale, le forme non c'entrano.

    «Questa non è da fare con uno schema visuale perché questi qua sono solo i passaggi
    per risolvere una disequazione di primo grado». Quindi zero ``\\forma*`` nel
    sorgente — nemmeno nella legenda, che qui non c'è.
    """
    sorgente = SORGENTE.read_text(encoding="utf-8")
    usate = forme_usate(sorgente)
    assert not usate, (
        "la scheda delle disequazioni non deve usare le forme geometriche "
        f"(trovate: {', '.join(usate)}): è una scheda procedurale, le formule si "
        "scrivono con la x e i numeri"
    )
    # e nemmeno il disegno ne ha: il testo estratto non nomina le forme
    for parola in ("quadrato", "triangolo", "cerchio", "rombo"):
        assert parola not in _testo(), f"il disegno della scheda parla di «{parola}»"


def test_il_controllo_delle_forme_sa_fallire() -> None:
    """Messa una forma nel sorgente, il controllo la nomina.

    Una prova che non può fallire non è una prova, e qui il rischio è doppio: la regola
    di questa scheda è l'opposto di quella delle altre, e un controllo copiato dalle
    altre sarebbe rosso per costruzione. Questo dimostra che il nostro è vivo in
    entrambi i versi.
    """
    sorgente = SORGENTE.read_text(encoding="utf-8")
    assert not forme_usate(sorgente), "il sorgente di partenza doveva essere senza forme"
    mutato = sorgente.replace("$2x-3>5$", "$2\\,\\formaCerchio-3>5$", 1)
    assert mutato != sorgente, "il sorgente è cambiato: la prova non sa più girarlo"
    assert forme_usate(mutato) == ["\\formaCerchio"], "il controllo non ha visto la forma messa"


def test_le_formule_hanno_la_x() -> None:
    """Il linguaggio visivo qui è procedurale: la x si scrive, e i numeri pure."""
    formule = formule_del_sorgente()
    assert formule, "il sorgente non ha formule in matematica"
    con_x = [formula for formula in formule if re.search(r"(?<![A-Za-z\\])x(?![A-Za-z])", formula)]
    assert len(con_x) >= MINIMO_FORMULE_CON_X, (
        f"le formule con la x sono {len(con_x)}, meno di {MINIMO_FORMULE_CON_X}: la "
        "scheda non sta più scrivendo le disequazioni con la x"
    )
    # la x c'è anche nel DISEGNO, non solo nel sorgente: le due disequazioni di partenza
    # dei due esempi si leggono nel PDF, con il loro segno
    assert "2x-3>5" in _testo(), "la prima disequazione d'esempio non si legge nel PDF"
    assert "-2x>6" in _testo(), "la disequazione con il coefficiente negativo non si legge nel PDF"


def test_la_scheda_e_dichiarata_nel_manifest() -> None:
    """Pubblicare è una decisione: la voce con l'ordine 50, e il PDF c'è.

    La voce porta anche l'impronta e i byte della versione pubblicata: sono una
    DICHIARAZIONE, non la sorgente del dato (il sito ricalcola sempre lo sha256 dai byte
    che serve — la dichiarazione non può sopravvivere al file che descrive). Qui si
    controlla che dica il vero, così una ricompilazione senza aggiornare il manifest si
    vede subito invece di lasciare in giro due impronte diverse.
    """
    dichiarate = json.loads(MANIFEST.read_text(encoding="utf-8"))["schede"]
    voce = next((s for s in dichiarate if s["file"] == "disequazioni/disequazioni.pdf"), None)
    assert voce is not None, "manca la voce «disequazioni/disequazioni.pdf» in schede/schede.json"
    assert voce["order"] == ORDINE, f"l'ordine della scheda è {voce['order']}, non {ORDINE}"
    assert voce["title"], "la voce del manifest non ha un titolo"
    assert voce["subtitle"], "la voce del manifest non ha un sottotitolo"
    percorso = SCHEDE / voce["file"]
    assert percorso.is_file(), f"dichiarata ma assente: {voce['file']}"
    byte = percorso.read_bytes()
    assert voce.get("sha256") == hashlib.sha256(byte).hexdigest(), (
        "il manifest dichiara uno sha256 che non è quello del PDF: la ricompilazione non è "
        "stata dichiarata (aggiorna sha256 e bytes in schede/schede.json)"
    )
    assert voce.get("bytes") == len(byte), f"il manifest dichiara {voce.get('bytes')} byte, il PDF ne ha {len(byte)}"


def test_il_pdf_committato_e_quello_che_il_sorgente_produce() -> None:
    """Il PDF in repository non deve essere un artefatto vecchio."""
    assert COMMITTATO.exists(), "manca schede/disequazioni/disequazioni.pdf (make -C schede/disequazioni)"
    committato = caratteri(estrai_testo(COMMITTATO))
    dal_sorgente = caratteri(estrai_testo(_scheda()))
    assert committato == dal_sorgente, (
        "il PDF committato non è quello che il .tex produce — ricompila con "
        "`make -C schede/disequazioni`"
    )


def test_il_confronto_sa_fallire_senza_un_passo() -> None:
    """Tolto un passo dal sorgente, il testo estratto non lo porta più.

    Si toglie il passo 3 («Somma i termini simili») e si ricompila: la scheda resta una
    pagina, ma quel passo non c'è più e la misura lo dice.
    """
    sorgente = SORGENTE.read_text(encoding="utf-8")
    inizio = sorgente.index("\\riga{\\voce{Somma i termini simili}")
    fine = sorgente.index("\\riga{", inizio + 10)
    mutato = sorgente[:inizio] + sorgente[fine:]
    assert "Somma i termini simili" not in mutato

    cartella = Path(tempfile.mkdtemp(prefix="scheda-disequazioni-senza-"))
    pdf = costruisci(cartella / "senza", mutato)
    testo = piega(estrai_testo(pdf))
    mancanti = [passo for passo in PASSI if passo not in testo]
    assert mancanti == ["sommaiterminisimili"], (
        "tolto il passo 3, il testo dovrebbe perdere quel passo e uno solo: "
        f"ha perso {mancanti}"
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
