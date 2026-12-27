import copy
import tempfile
import unittest
from pathlib import Path
from BlockchainAssignment.learning_crypto import modexp, gcd, inverse, is_prime, key, address, encrypt_number, decrypt_number, sign, verify_signature
from BlockchainAssignment.learning_chain import load, save, make_tx, output, add_pending, forge, rebuild, get_balance, pending_state, make_spend, verify_chain, select_validator, proof, tx_id, root, header_hash
from BlockchainAssignment.wallet_storage import load_wallet, save_wallet


class LearningTests_generated(unittest.TestCase):
    def test_math(self):
        key = {"n": 3233, "e": 17, "d": 2753}
        self.assertEqual(gcd(17, 3120), 1)
        self.assertEqual(inverse(17, 3120), 2753)
        self.assertTrue(is_prime(61))
        self.assertFalse(is_prime(561))
        self.assertEqual(modexp(65, 17, 3233), 2790)
        self.assertEqual(encrypt_number(65, address(key)), 2790)
        self.assertEqual(decrypt_number(2790, key), 65)

    def test_signatures(self):
        key, other = key(), key()
        signature = sign("hello", key)
        self.assertTrue(verify_signature("hello", signature, address(key)))
        self.assertFalse(verify_signature("changed", signature, address(key)))
        self.assertFalse(verify_signature("hello", signature, address(other)))

    def test_full_demo(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "learning_chain.json"
            chain = load(path)
            alice, bob = key(), key()
            a, b = address(alice), address(bob)
            for address in (a, b):
                add_pending(chain, make_tx("faucet", [], [output(address, 100)], "faucet"))
            with self.assertRaises(ValueError):
                add_pending(chain, make_tx("faucet", [], [output(a, 100)], "second faucet"))
            state = pending_state(chain)
            transfer = make_spend(state, alice, "transfer", 30, b)
            add_pending(chain, transfer)
            with self.assertRaises(ValueError):
                add_pending(chain, transfer)
            add_pending(chain, make_spend(pending_state(chain), bob, "stake", 50))
            validator = select_validator(rebuild(chain), chain["blocks"][-1]["hash"], chain["pending"])
            selected = alice if validator == a else bob
            wrong = bob if validator == a else alice
            with self.assertRaises(ValueError):
                forge(chain, wrong)
            block = forge(chain, selected)
            save(path, chain)
            chain = load(path)
            self.assertEqual(verify_chain(chain), (True, "Blockchain is valid"))
            self.assertTrue(proof(block, 1)[1])
            state = rebuild(chain)
            self.assertEqual(get_balance(state, a)[0], 70 + (5 if validator == a else 0))
            self.assertEqual(get_balance(state, b), (80 + (5 if validator == b else 0), 50))
            self.assertEqual(select_validator(state, chain["blocks"][-1]["hash"], []), b)
            with self.assertRaises(ValueError):
                forge(chain, alice)
            altered = copy.deepcopy(chain)
            altered["blocks"][1]["transactions"][2]["note"] = "tampered"
            self.assertFalse(verify_chain(altered)[0])
            add_pending(chain, make_spend(state, bob, "unstake", 50))
            forge(chain, bob)
            self.assertTrue(verify_chain(chain)[0])
            self.assertEqual(get_balance(rebuild(chain), b)[1], 0)

    def test_reject_wrong_signature(self):
        with tempfile.TemporaryDirectory() as folder:
            chain = load(Path(folder) / "chain.json")
            alice, attacker = key(), key()
            a = address(alice)
            add_pending(chain, make_tx("faucet", [], [output(a, 100)], "faucet"))
            tx = make_spend(pending_state(chain), alice, "transfer", 30, address(attacker))
            tx["inputs"][0]["signature"] = sign(tx["id"], attacker)
            with self.assertRaises(ValueError):
                add_pending(chain, tx)

    def test_wallet(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "wallets" / "demo.json"
            self.assertEqual(load_wallet(path), {})
            wallet = {"demo": key()}
            save_wallet(path, wallet)
            self.assertEqual(load_wallet(path), wallet)


if __name__ == "__main__":
    unittest.main(verbosity=2)
