"""Prüft die Blockchain in backgammonChain.dat und korrigiert fehlerhafte Blöcke.

Das Original bleibt unverändert, das Ergebnis kommt in eine neue Datei.
blockchain_core.py muss im selben Ordner liegen.
"""
import json

from blockchain_core import Block, CHAIN_FILE

AUSGABE = "backgammonChain_korrigiert.dat"
DIFFICULTY = 1  # wie in blockchain_core.py


def lade_kette(datei):
    with open(datei, "r", encoding="utf-8") as f:
        return [
            Block(b["index"], b["previous_hash"], b["timestamp"],
                  b["data"], b["nonce"], b["hash"])
            for b in json.load(f)
        ]


def repariere(kette):
    """Korrigiert die Kette von vorne nach hinten und gibt die Anzahl der Fehler zurück."""
    fehler = 0
    # Block 0 (Genesis) hat absichtlich einen Hash aus lauter Nullen -> nicht prüfen
    for i in range(1, len(kette)):
        block = kette[i]
        vorgaenger = kette[i - 1]

        # 1. Stimmt die Nummer des Blocks?
        if block.index != i:
            print(f"Position {i}: index {block.index} -> {i}")
            block.index = i
            fehler += 1

        # 2. Zeigt der Block auf seinen Vorgänger?
        if block.previous_hash != vorgaenger.hash:
            print(f"Position {i}: previous_hash falsch\n"
                  f"   alt: {block.previous_hash}\n   neu: {vorgaenger.hash}")
            block.previous_hash = vorgaenger.hash
            fehler += 1

        # 3. Passt der Hash zum Inhalt und erfüllt er den Proof-of-Work?
        richtig = block.calculate_hash()
        if block.hash != richtig or not richtig.startswith("0" * DIFFICULTY):
            alt = block.hash
            if not richtig.startswith("0" * DIFFICULTY):
                block.nonce = 0
                block.mine_block(DIFFICULTY)  # neu minen
            else:
                block.hash = richtig          # alte Nonce passt noch
            print(f"Position {i}: hash falsch\n"
                  f"   alt: {alt}\n   neu: {block.hash}")
            fehler += 1
    return fehler


def speichere(kette, datei):
    with open(datei, "w", encoding="utf-8") as f:
        json.dump([vars(b) for b in kette], f, indent=2)


if __name__ == "__main__":
    kette = lade_kette(CHAIN_FILE)
    anzahl = repariere(kette)
    speichere(kette, AUSGABE)
    print(f"\n{len(kette)} Blöcke geprüft, {anzahl} Fehler korrigiert.")
    print(f"Gespeichert in: {AUSGABE}")
