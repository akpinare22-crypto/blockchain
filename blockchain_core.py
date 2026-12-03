import hashlib
import time
import json
import os

CHAIN_FILE = "backgammonChain.dat"

class Block:
    """Repräsentiert einen einzelnen Block in der Blockchain."""
    def __init__(self, index, previous_hash, timestamp, data, nonce=0, hash_val=None):
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.data = data
        self.nonce = nonce
        self.hash = hash_val if hash_val else self.calculate_hash()

    def calculate_hash(self):
        """Erzeugt den SHA-256 Hash aus den Blockdaten."""
        block_string = f"{self.index}{self.previous_hash}{self.timestamp}{self.data}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty=1):
        """Proof-of-Work: Sucht eine Nonce, sodass der Hash mit 'difficulty' Nullen beginnt."""
        target = "0" * difficulty
        self.hash = self.calculate_hash()
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()

class MiniBlockchain:
    """Verwaltet die Kette, lädt/speichert JSON und extrahiert Zufallswerte."""
    def __init__(self, filename=CHAIN_FILE, difficulty=1):
        self.filename = filename
        self.difficulty = difficulty
        self.chain = []
        self.load_chain()

    def create_genesis_block(self):
        genesis = Block(0, "0", int(time.time()), "Genesis Block")
        genesis.hash = "0000000000000000000000000000000000000000000000000000000000000000"
        return genesis

    def save_chain(self, filename=None):
        if filename is None:
            filename = self.filename
        """Speichert die Blockchain als lesbares JSON-Format ab."""
        chain_data = [
            {
                "index": b.index,
                "previous_hash": b.previous_hash,
                "timestamp": b.timestamp,
                "data": b.data,
                "nonce": b.nonce,
                "hash": b.hash
            }
            for b in self.chain
        ]
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(chain_data, f, indent=2)

    def load_chain(self):
        """Liest die Blockchain aus der JSON-Datei ein."""
        if os.path.exists(self.filename) and os.path.getsize(self.filename) > 0:
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.chain = [
                        Block(
                            item["index"],
                            item["previous_hash"],
                            item["timestamp"],
                            item["data"],
                            item["nonce"],
                            item["hash"]
                        )
                        for item in data
                    ]
            except Exception:
                self.chain = [self.create_genesis_block()]
                self.save_chain()
        else:
            self.chain = [self.create_genesis_block()]
            self.save_chain()

    def add_block(self, data):
        """Fügt einen neuen Block hinzu und speichert sofort ab."""
        self.load_chain()  # Vor jedem Schreiben frische Daten von der Festplatte holen
        last_block = self.chain[-1]
        new_block = Block(len(self.chain), last_block.hash, int(time.time()), data)
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        self.save_chain()
        return new_block

    @staticmethod
    def get_dice_value_from_hash(hash_string):
        """Extrahiert deterministisch eine Zahl von 1 bis 6 aus dem Hash."""
        decimal_val = int(hash_string[-8:], 16)
        return (decimal_val % 6) + 1
