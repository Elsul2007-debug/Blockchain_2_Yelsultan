import copy 
import tempfile 
import unittest 
from pathlib import Path 
import sha256 
from merkle import merkle_root, merkle_proof, verify_proof 
from storage import load_chain, add_record, save_chain, block_hash 
from mining import gen_mine 
from verification import check_chain


class HashTests(unittest.TestCase): 
    def test_vectors(self): 
        self.assertEqual(sha256.sha256(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855") 
        self.assertEqual(sha256.sha256("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad") 
        self.assertEqual(sha256.sha256(b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"), "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1") 

    def test_avalanche(self): 
        first = sha256.sha256("abc") 
        second = sha256.sha256("abd") 
        different = bin(int(first, 16) ^ int(second, 16)).count("1") 
        print(f"\nAvalanche: abc -> abd: {different}/256 bits changed") 
        self.assertGreater(different, 0) 


class MerkleTests(unittest.TestCase): 
    def test_known_roots(self): 
        self.assertEqual(merkle_root(["a", "b"]), "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da") 
        self.assertEqual(merkle_root(["a", "b", "c"]), "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38") 

    def test_single_record(self): 
        root = merkle_root(["a"]) 
        self.assertEqual(root, sha256.sha256("a")) 
        self.assertTrue(verify_proof("a", [], root)) 

    def test_all_proofs(self): 
        records = ["a", "b", "c", "d", "e"] 
        root = merkle_root(records) 
        for i, record in enumerate(records): 
            proof = merkle_proof(records, i) 
            self.assertTrue(verify_proof(record, proof, root)) 
            self.assertFalse(verify_proof("changed", proof, root)) 


class BlockchainTests(unittest.TestCase): 
    def setUp(self): 
        self.temp = tempfile.TemporaryDirectory() 
        self.path = Path(self.temp.name) / "chain.json" 
        self.addCleanup(self.temp.cleanup) 

    def test_genesis(self): 
        chain = load_chain(self.path) 
        self.assertEqual(len(chain["blocks"]), 1) 
        self.assertEqual(chain["blocks"][0]["header"]["previous_hash"], "") 
        self.assertEqual(len(chain["blocks"][0]["records"]), 1) 
        self.assertTrue(check_chain(chain)[0]) 

    def test_mining_and_shared_file(self): 
        add_record("Alice -> Bob: 30", self.path) 
        add_record("Bob -> Carol: 10", self.path) 
        add_record("Carol -> Alice: 5", self.path) 
        block = gen_mine("Miner1", self.path) 
        self.assertEqual(len(block["records"]), 4) 
        self.assertTrue(block["hash"].startswith("00")) 
        self.assertEqual(block["hash"], block_hash(block["header"])) 
        chain = load_chain(self.path) 
        self.assertEqual(chain["pending"], []) 
        self.assertEqual(chain["blocks"][-1], block) 
        second = gen_mine("Miner2", self.path) 
        self.assertEqual(len(second["records"]), 1) 
        self.assertEqual(second["header"]["previous_hash"], block["hash"]) 
        self.assertTrue(check_chain(load_chain(self.path))[0]) 

    def test_changed_record(self): 
        add_record("A -> B: 30", self.path) 
        gen_mine("Miner1", self.path) 
        gen_mine("Miner2", self.path) 
        chain = load_chain(self.path) 
        chain["blocks"][1]["records"][1] = "A -> B: 999" 
        save_chain(chain, self.path) 
        self.assertEqual(check_chain(load_chain(self.path)), (False, "Block 1: wrong Merkle root")) 

    def test_header_and_link(self): 
        gen_mine("Miner1", self.path) 
        chain = load_chain(self.path) 
        changed = copy.deepcopy(chain) 
        changed["blocks"][1]["header"]["previous_hash"] = "0" * 64 
        self.assertIn("wrong previous hash", check_chain(changed)[1]) 
        chain["blocks"][1]["header"]["miner"] = "changed" 
        self.assertIn("wrong block hash", check_chain(chain)[1]) 

    def test_pow_and_number(self): 
        gen_mine("Miner1", self.path) 
        chain = load_chain(self.path) 
        block = chain["blocks"][1] 
        while block["hash"].startswith("00"): 
            block["header"]["nonce"] += 1 
            block["hash"] = block_hash(block["header"]) 
        self.assertIn("invalid Proof of Work", check_chain(chain)[1]) 
        block["header"]["number"] = 5 
        self.assertIn("wrong block number", check_chain(chain)[1]) 


if __name__ == "__main__": 
    unittest.main(verbosity=2) 
