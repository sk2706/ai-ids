import hashlib
import datetime

class Block:
    def __init__(self, index, data, previous_hash):
        self.index = index
        self.timestamp = str(datetime.datetime.now())
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = (
            str(self.index)
            + self.timestamp
            + self.data
            + self.previous_hash
        )
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, "Genesis Block", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        latest_block = self.get_latest_block()
        new_block = Block(
            len(self.chain),
            data,
            latest_block.hash
        )
        self.chain.append(new_block)

    def export_logs(self):
        logs = ""
        for block in self.chain:
            logs += f"Index: {block.index}\n"
            logs += f"Data: {block.data}\n"
            logs += f"Hash: {block.hash}\n"
            logs += "-" * 40 + "\n"
        return logs