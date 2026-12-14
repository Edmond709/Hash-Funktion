#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pruefstand.py  –  Prüfstand für eigene Hashfunktionen
Lernmodul MIT · Berufskolleg Platz der Republik · C. Büssing

DIESE DATEI NICHT VERÄNDERN.
Lege sie in denselben Ordner wie deine eigene Datei (z. B. aufgabe1.py).
Deine eigene Datei darf nicht "pruefstand.py" heißen.

Benutzung in deiner Datei:
    from pruefstand import pruefstand, pruefstand_alle, pruefe_faelschung

    pruefstand(meinhash, 8)        # testet deine Funktion mit 8 Bit
    pruefstand_alle(meinhash)      # testet mit 8, 12 und 16 Bit
    pruefe_faelschung(meinhash, 8, original, kandidat)    # Aufgabe 2

Deine Funktion muss so aufgebaut sein:   def meinhash(text, bits):  ...  return <int>
"""
import random
from collections import Counter

_ZEICHEN = "abcdefghijklmnopqrstuvwxyz ABCDEFGHIJ0123456789"
_KLEIN = "abcdefghijklmnopqrstuvwxyz"


class _Abbruch(Exception):
    """Interner Fehler: Die Funktion der SuS lässt sich nicht testen."""


def _z(zahl, stellen=1):
    """Zahl mit deutschem Dezimalkomma."""
    return f"{zahl:.{stellen}f}".replace(".", ",")


def _zufallstext(rng, laenge=None):
    laenge = laenge or rng.randint(8, 20)
    return "".join(rng.choice(_ZEICHEN) for _ in range(laenge))


def _verpacken(hashfunktion, bits, statistik):
    """Ruft deine Funktion auf und prüft dabei Fehler, Typ und Wertebereich."""
    grenze = 2 ** bits

    def f(text):
        try:
            wert = hashfunktion(text, bits)
        except Exception as fehler:
            raise _Abbruch(f"Deine Funktion hat bei {text!r} einen Fehler ausgelöst:\n"
                           f"         {type(fehler).__name__}: {fehler}")
        if isinstance(wert, bool) or not isinstance(wert, int):
            tipp = "  Fehlt ein return?" if wert is None else ""
            raise _Abbruch(f"Der Rückgabewert {wert!r} hat den Typ {type(wert).__name__}. "
                           f"Erwartet wird eine ganze Zahl (int).{tipp}")
        if not 0 <= wert < grenze:
            statistik["ausserhalb"] += 1
            statistik.setdefault("beispiel", (text, wert))
        return wert

    return f


def pruefstand(hashfunktion, bits=8, ausgabe=True):
    """Prüft hashfunktion(text, bits) mit 5 Tests. Gibt die Zahl bestandener Tests zurück."""
    if not isinstance(bits, int) or not 4 <= bits <= 16:
        print("Der Prüfstand testet 4 bis 16 Bit. Du hast", bits, "angegeben.")
        return 0

    rng = random.Random(42)                       # fester Startwert: Ergebnis ist wiederholbar
    statistik = {"ausserhalb": 0}
    f = _verpacken(hashfunktion, bits, statistik)
    ergebnisse = []

    def melde(name, ok, info):
        ergebnisse.append(ok)
        if ausgabe:
            print(f"  [{'OK' if ok else 'FEHLER'}]".ljust(12) + f"{name:<18}{info}")

    if ausgabe:
        print(f"Prüfstand für {bits} Bit" + ("  (das dauert einen Moment ...)" if bits >= 14 else ""))

    try:
        # 1) Deterministisch: gleicher Text -> immer gleicher Hash, auch nach anderen Aufrufen
        text = "Hallo Welt"
        h1 = f(text)
        f("irgendein anderer Text")
        h2 = f("".join(["Hallo", " ", "Welt"]))
        melde("Deterministisch", h1 == h2 == f(text),
              "gleicher Text ergibt immer den gleichen Hash" if h1 == h2
              else f"derselbe Text ergab {h1} und {h2}. Hängt dein Ergebnis von einer globalen Variablen ab?")

        # 2) Wertebereich: 0 ... 2**bits - 1, auch beim leeren Text
        werte = [f(_zufallstext(rng)) for _ in range(500)] + [f(""), f("a")]
        raus = statistik["ausserhalb"]
        if raus:
            t, w = statistik["beispiel"]
            info = f"{raus} Werte außerhalb, z. B. {w} bei {t!r}. Mit  % (2 ** bits)  begrenzen."
        else:
            info = f"alle Werte liegen zwischen 0 und {2 ** bits - 1}"
        melde("Wertebereich", raus == 0, info)

        # 3) Anagramme müssen verschiedene Hashwerte haben
        paare = [("listen", "silent"), ("abc", "cba"), ("ab", "ba"), ("Anna", "naAn")]
        gleich = sum(f(a) == f(b) for a, b in paare)
        info = f"{gleich} von {len(paare)} Anagramm-Paaren haben denselben Hash"
        if gleich == len(paare):
            info += "  (Die Position der Zeichen spielt noch keine Rolle.)"
        melde("Anagramme", gleich <= (1 if bits <= 8 else 0), info)

        # 4) Gleichverteilung: alle Hashwerte kommen etwa gleich oft vor
        n = 2 ** bits
        proben = Counter(f(_zufallstext(rng)) for _ in range(4 * n))
        belegt = sum(1 for w in proben if 0 <= w < n) / n   # ideal: 1 - e^-4 = ca. 98 %
        erwartet = 4.0
        chi2 = sum((proben.get(w, 0) - erwartet) ** 2 / erwartet for w in range(n))
        streuung = chi2 / (n - 1)                     # ideal: ca. 1,00
        grenze = 1 + 4 * (2 / (n - 1)) ** 0.5
        melde("Gleichverteilung", belegt >= 0.90 and streuung <= grenze,
              f"{belegt:.0%} aller Hashwerte kommen vor (ideal ca. 98 %), "
              f"Streuung {_z(streuung, 2)} (ideal ca. 1,00)")

        # 5) Lawineneffekt: 1 geändertes Zeichen kippt etwa die Hälfte der Bits
        kippt = []
        for _ in range(600):
            s = _zufallstext(rng)
            i = rng.randrange(len(s))
            neu = rng.choice([c for c in _KLEIN if c != s[i]])
            s2 = s[:i] + neu + s[i + 1:]
            kippt.append(bin(f(s) ^ f(s2)).count("1"))
        mittel = sum(kippt) / len(kippt)
        melde("Lawineneffekt", 0.35 * bits <= mittel <= 0.65 * bits,
              f"im Mittel kippen {_z(mittel)} von {bits} Bit (ideal ca. {_z(bits / 2)})")

    except _Abbruch as fehler:
        if ausgabe:
            print(f"  [FEHLER] Test abgebrochen: {fehler}")
        return 0

    bestanden = sum(ergebnisse)
    if ausgabe:
        print(f"\n  Ergebnis: {bestanden} von {len(ergebnisse)} Tests bestanden"
              + ("  -> geschafft!" if bestanden == len(ergebnisse) else ""))
    return bestanden


def pruefstand_alle(hashfunktion):
    """Testet 8, 12 und 16 Bit nacheinander (Niveau 'Experte')."""
    gesamt = 0
    for bits in (8, 12, 16):
        gesamt += pruefstand(hashfunktion, bits)
        print()
    print(f"Gesamt: {gesamt} von 15 Tests bestanden")
    return gesamt


def _lesbar(text):
    """Grobe Schätzung, ob ein Text wie ein normaler Satz aussieht."""
    if len(text) < 8 or " " not in text:
        return False
    buchstaben = [c for c in text if c.isalpha()]
    vokale = [c for c in buchstaben if c.lower() in "aeiouäöü"]
    seltsam = [c for c in text if not (c.isalnum() or c in " .,!?€:;'\"()-")]
    anteil = len(vokale) / max(len(buchstaben), 1)
    return (len(buchstaben) / len(text) >= 0.5 and 0.2 <= anteil <= 0.6
            and len(seltsam) / len(text) < 0.05)


def pruefe_faelschung(hashfunktion, bits, original, kandidat, ausgabe=True):
    """Aufgabe 2: Ist 'kandidat' eine gültige Fälschung von 'original'?
    Gibt True zurück, wenn der Hash gleich und der Text verschieden ist."""
    try:
        ziel = hashfunktion(original, bits)
        wert = hashfunktion(kandidat, bits)
    except Exception as fehler:
        print(f"Deine Funktion hat einen Fehler ausgelöst: {type(fehler).__name__}: {fehler}")
        return False
    gleich, anders, lesbar = ziel == wert, kandidat != original, _lesbar(kandidat)
    if ausgabe:
        print(f"  Original : {original!r}")
        print(f"  Hash     : {ziel}  ({ziel:0{bits}b})")
        print(f"  Fälschung: {kandidat!r}")
        print(f"  Hash     : {wert}  ({wert:0{bits}b})")
        print(f"  [{'OK' if gleich else 'FEHLER'}]".ljust(12) + "gleicher Hashwert")
        print(f"  [{'OK' if anders else 'FEHLER'}]".ljust(12) + "anderer Text als das Original")
        print(f"  [{'OK' if lesbar else 'ACHTUNG'}]".ljust(12)
              + ("Text wirkt lesbar" if lesbar else "Text wirkt nicht wie ein lesbarer Satz (Lehrkraft entscheidet)"))
        if gleich and anders:
            print("\n  Geschafft! Zweites Urbild gefunden. Trage deine Versuche ins Messprotokoll ein.")
    return gleich and anders


if __name__ == "__main__":
    print(__doc__)