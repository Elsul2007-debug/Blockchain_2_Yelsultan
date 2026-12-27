# Blockchain Technologies - Assignment 1

**Learning project only.** The code is simplified, has not been audited and must
never be used with real data or real money.

## Requirements and launch

- Python 3.9 or newer. No pip dependencies.
- Open this folder in VS Code (File > Open Folder).
- Open a terminal in this folder.

Run on Windows:

```powershell
python main.py
```

If the command is not found, try `py main.py`. On macOS/Linux, use
`python3 main.py`.

Run tests:

```powershell
python tests.py
```

Tests use temporary files and do not modify your working blockchain.
Ten tests are included, with known SHA-256 values, the two published Merkle roots,
proofs, genesis, mining, shared storage, and several tamper checks.
The avalanche example changes abc to abd: 122 of the 256 hash bits change.

## Structure

| File | Purpose |
| --- | --- | --- |
| sha256.py | SHA-256 padding, schedule and 64 rounds | 
| merkle.py | Merkle root, proof generation and independent proof verification | 
| storage.py | Block header/body, genesis, load/save shared JSON, add records |
| mining.py | Reward record, nonce search and save mined block |
| verification.py | Verification from genesis through the latest block |
| main.py | Interactive seven-option client | auto |
| tests.py | Automated tests and avalanche demonstration |


Other files:
- GUIDE_RU.md: how to run, demonstrate, publish and study the project.
- PROMPTS.md: requests that led to this reference.
- report/draft.md: an unfinished student report worksheet; fill in your own work.
- verification/: genuine output captured from the automated tests and a two-client
  interactive test in a temporary directory. These are not student screenshots.
- chain.json: created automatically on the first run in the project folder.
  No chain is shipped so the first run starts with a new genesis block.

## Data format

One JSON file contains both `blocks` and `pending` lists. Each block contains:
- header: number, UTC time, previous_hash, merkle_root, miner, nonce;
- records: list of plain transaction strings;
- hash: lowercase hexadecimal SHA-256 of the serialized header.

The header is serialized as compact JSON with sorted keys and UTF-8 text.
Genesis has number 0, an empty previous hash, one message and nonce 0.
Unlike other blocks, genesis does not need a hash starting with 00.

Clients reload the same project-local file before processing every menu command.
Waiting records persist immediately. Mining adds a reward worth 50, then all
waiting records, and clears pending after saving the block. The hash function is
imported everywhere; the header alone is hashed, while the Merkle root commits to
the records. Proof construction supplies a sibling hash and its side at each level.
The proof verifier needs only the selected record, these siblings and the root.

## Demonstration

1. Open two terminals in the same folder and launch the program in each.
2. Use Miner1 and Miner2 (or names you choose).
3. In client 1, add three records using option 1, then choose 3 to mine.
4. In client 2 choose 4. It should see the new block and report validity.
5. Add a record and mine in client 2. Verify in client 1.
6. Mine another block even if there are no waiting records.
7. In option 6 choose block 1 and record index 1 to demonstrate a Merkle proof.
8. Make a backup of chain.json, edit a record in block 1 without changing
   its header, then verify. The program should report a wrong Merkle root.
   Restore the backup after testing.


