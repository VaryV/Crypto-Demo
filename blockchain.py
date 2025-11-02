import os
import hashlib
import json
import time

class Block:
    def __init__(self, index, timestamp, changes, previous_hash, previous_block=None, current_hash=None):
        self.index = index
        self.timestamp = timestamp
        self.changes = changes  # Dict of changed files and their hashes
        self.previous_hash = previous_hash
        self.previous_block = previous_block  # Pointer to previous block
        self.hash = current_hash or self.compute_hash()

    def compute_hash(self):
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'changes': self.changes,
            'previous_hash': self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "changes": self.changes,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }

    @staticmethod
    def from_dict(block_dict, previous_block=None):
        return Block(
            block_dict['index'],
            block_dict['timestamp'],
            block_dict['changes'],
            block_dict['previous_hash'],
            previous_block,
            block_dict['hash']
        )

class Blockchain:
    def __init__(self, storage_path='blockchain.json'):
        self.storage_path = storage_path
        self.head = None  # Points to the latest block (linked list head)
        self.monitored_folders = []
        self.load_chain()

    def create_genesis_block(self):
        genesis_block = Block(0, str(time.time()), {}, "0")
        self.head = genesis_block
        self.save_chain()

    def last_block(self):
        return self.head

    def add_block(self, changes):
        new_block = Block(
            self.head.index + 1 if self.head else 0,
            str(time.time()),
            changes,
            self.head.hash if self.head else "0",
            self.head
        )
        self.head = new_block
        self.save_chain()

    def is_chain_valid(self):
        current = self.head
        while current and current.previous_block:
            if current.hash != current.compute_hash():
                return False
            if current.previous_hash != current.previous_block.hash:
                return False
            current = current.previous_block
        return True

    def add_folder(self, folder_path):
        abspath = os.path.abspath(folder_path)
        if os.path.isdir(abspath) and abspath not in self.monitored_folders:
            self.monitored_folders.append(abspath)
            print(f"Folder added for monitoring: {abspath}")
            self.save_chain()
        else:
            print(f"Invalid folder or already monitored: {abspath}")

    def get_file_hashes(self):
        file_hashes = {}
        for folder in self.monitored_folders:
            for root, _, files in os.walk(folder):
                for f in files:
                    path = os.path.join(root, f)
                    try:
                        with open(path, "rb") as file:
                            content = file.read()
                            file_hash = hashlib.sha256(content).hexdigest()
                            file_hashes[path] = file_hash
                    except Exception as e:
                        print(f"Error reading file {path}: {e}")
        return file_hashes

    def commit(self):
        if not self.head:
            print("Blockchain not initialized. Creating genesis block.")
            self.create_genesis_block()

        current_hashes = self.get_file_hashes()
        last_changes = self.head.changes if self.head else {}

        changes = {}
        # Detect add/modify
        for path, h in current_hashes.items():
            if path not in last_changes or last_changes[path] != h:
                changes[path] = h

        # Detect deleted
        for path in last_changes.keys():
            if path not in current_hashes:
                changes[path] = None

        if changes:
            self.add_block(changes)
            print(f"Commit added. Block index: {self.head.index}")
        else:
            print("No changes detected. Nothing to commit.")


    def save_chain(self):
        # Serialize linked list starting from head backward
        blocks = []
        current = self.head
        while current:
            blocks.append(current.to_dict())
            current = current.previous_block
        blocks.reverse()  # To store genesis block first

        data = {
            'chain': blocks,
            'monitored_folders': self.monitored_folders
        }
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=4)

    def load_chain(self):
        if os.path.exists(self.storage_path):
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
                blocks_data = data.get('chain', [])
                self.monitored_folders = data.get('monitored_folders', [])

                prev_block = None
                head_block = None
                for block_dict in blocks_data:
                    block = Block.from_dict(block_dict, prev_block)
                    prev_block = block
                    if head_block is None:
                        head_block = block
                self.head = prev_block  # last block is head

        if not self.head:
            self.create_genesis_block()
