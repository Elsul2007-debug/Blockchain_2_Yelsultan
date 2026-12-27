# Assignment 2 setup

Prepared by ChatGPT/Codex. This is repository setup, not a completed
Assignment 2 implementation. The original assignment-1 branch is intact.

## Start

Open the repository folder in VS Code. Check the current branch:

    git branch --show-current
    py tests.py

The original Assignment 1 tests should pass. There are pre-existing,
uncommitted changes in PROMPTS.md and an untracked BlockchainAssign1.py.
Review these separately before committing. They were not changed by this setup.

After confirming the repository's remote is correct, publish the new branch:

    git push -u origin assignment-2

Do not create another repository or rewrite the Assignment 1 hash or
Merkle library. Keep the old chain and the new chain in separate files.
The suggested new local chain filename is chain_pos.json. Private wallet
files must stay outside Git; the ignore rules cover the wallet names above,
but check git status before every commit.

## First student work: RSA

The assignment requires the student to write the cryptographic mathematics
and signature implementation. This setup contains no RSA or signature code.

As a small mathematical practice case, use p = 61 and q = 53:
- n = 3233; Euler totient = 3120.
- Public exponent e = 17; private exponent d = 2753.
- Message integer 65 encrypts to 2790 and decrypts back to 65.

This toy example is for learning only; it is insecure for real use.
Implement modular exponentiation, the Euclidean algorithm, prime checks,
and key generation yourself under your course requirements. Then test your
functions against the small example. Keep accurate records of tool help and
commit provenance.

The original project currently uses text records, not signed transactions.
Later work must replace the data model while reusing the existing SHA-256
and Merkle functions, and separately implement accounts, wallet storage,
transaction validation, UTXO, staking, block signatures, and the revised
console. These features have NOT been implemented by this setup.

## Generated Task 3 component

wallet_storage_generated.py now contains two generic JSON file helpers.
They are marked artificial and committed under the agent's name. Keep
private wallet files in the ignored wallets/ directory. This helper does
not generate keys, create accounts, validate transactions, create faucet
transactions, calculate balances, or implement encryption. Plain JSON
wallet storage is suitable only for this classroom exercise, not real keys.

It contains 11 generated code lines. To meet the documented 40% limit,
the student must write at least 17 additional original code lines for Task 3
(and must complete all required functionality). Check the final line ratio.
The student's wallet/account structure is not decided by this helper.
