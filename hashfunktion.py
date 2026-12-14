# aufgabe1.py  –  Meine eigene Hashfunktion
# Team: Edmond und Erkam      Datum: 16.10.2026
from pruefstand import pruefstand, pruefstand_alle

def meinhash( text: str, bits: int = 16, ) -> int:
    """Gibt einen Hashwert mit 'bits' Bit zurück (0 ... 2**bits - 1)."""
    h = 5381                                                  # TODO: besserer Startwert?
    for zeichen in text.encode("utf-8"):                             # jedes Byte des Textes (Zahl von 0 bis 255)
        h = ((h << 5) + h) ^ zeichen                     # TODO: das ist noch SCHLECHT (Anagramme!)
    h = (h >> 2) + (h << 4) 
    return h & ((1 << bits) - 1)                                       # auf n Bit begrenzen



if __name__ == "__main__":
  
    for t in ["rot", "Pferd", "Hallo Welt", "Hallo Welt","Hallo Welr", "Hllao Wetl", "listen", "silent", "SILENT", "Dis!r=c§", "GELB", "GEL!", "Höhle"]:
        h = meinhash(t, 16)
        print(f"{t!r:14} -> {h:3}   {h:08b}")
    print()

pruefstand(meinhash, 16)
#Niveau Standard (12 Bit): pruefstand(meinhash, 12)
#Niveau Experte (8, 12, 16 Bit): die nächste Zeile aktivieren (# am Anfang löschen)
pruefstand_alle(meinhash)  