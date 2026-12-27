from pathlib import Path 
from BlockchainAssignment.learning_crypto import key, address 
from BlockchainAssignment.wallet_storage import load_wallet, save_wallet 
from BlockchainAssignment.learning_chain import load, save, make_tx, output, add_pending, pending_state, rebuild, get_balance, make_spend, select_validator, forge, verify_chain, proof 

CHAIN = Path(__file__).resolve().parent / "learning_chain.json" 


def choose_account(wallet): 
    name = input("Account name: ").strip() 
    if name not in wallet: 
        raise ValueError("Unknown account") 
    return wallet[name] 


def show_accounts(wallet, state): 
    for name, key in wallet.items(): 
        address = address(key) 
        available, locked = get_balance(state, address) 
        print(name, "| address:", address, "| available:", available, "| locked:", locked) 


def run(): 
    print("AI LEARNING REFERENCE - not a submission") 
    name = input("Wallet filename (e.g. wallet1): ").strip() 
    if not name or not name.replace("_", "").replace("-", "").isalnum(): 
        raise ValueError("Use letters, numbers, hyphens or underscores") 
    wallet_path = Path(__file__).resolve().parent / "wallets" / (name + ".json") 
    while True: 
        try: 
            chain = load(CHAIN) 
            wallet = load_wallet(wallet_path) 
            print("\n=== AI Blockchain Learning Demo ===") 
            print("Wallet:", name, "| blocks:", len(chain["blocks"]), "| pending:", len(chain["pending"])) 
            print("1. Create account + faucet\n2. Accounts and balances\n3. Transfer\n4. Stake\n5. Unstake\n6. Forge PoS block\n7. Verify chain\n8. Block details\n9. Merkle proof\n0. Exit") 
            choice = input("Choose: ").strip() 
            chain = load(CHAIN) 
            wallet = load_wallet(wallet_path) 
            if choice == "0": 
                break 
            if choice == "1": 
                account = input("New account name: ").strip() + "" 
                if account == "" or account in wallet: 
                    raise ValueError("Missing or duplicate name") 
                key = key() 
                address = address(key) 
                tx = make_tx("faucet", [], [output(address, 100)], "faucet") 
                add_pending(chain, tx) 
                wallet[account] = key 
                save_wallet(wallet_path, wallet) 
                save(CHAIN, chain) 
                print("Created", account, "| address:", address, "| waiting faucet:", tx["id"]) 
            elif choice == "2": 
                print("Confirmed balances:") 
                show_accounts(wallet, rebuild(chain)) 
                print("Including pending transactions:") 
                show_accounts(wallet, pending_state(chain)) 
            elif choice in ("3", "4", "5"): 
                key = choose_account(wallet) 
                kind = {"3": "transfer", "4": "stake", "5": "unstake"}[choice] 
                receiver = input("Full receiver address: ").strip() if kind == "transfer" else None 
                amount = int(input("Amount: ")) 
                tx = make_spend(pending_state(chain), key, kind, amount, receiver) 
                add_pending(chain, tx) 
                save(CHAIN, chain) 
                print("Queued transaction:", tx["id"]) 
            elif choice == "6": 
                validator = select_validator(rebuild(chain), chain["blocks"][-1]["hash"], chain["pending"]) 
                print("Selected validator:", validator) 
                key = next((key for key in wallet.values() if address(key) == validator), None) 
                if key is None: 
                    print("Open the wallet that owns the selected validator.") 
                else: 
                    block = forge(chain, key) 
                    save(CHAIN, chain) 
                    print("Forged block", block["header"]["number"], "| hash:", block["hash"], "| Merkle root:", block["header"]["merkle_root"]) 
            elif choice == "7": 
                print(verify_chain(chain)[1]) 
            elif choice == "8": 
                for block in chain["blocks"]: 
                    print("\nBlock", block["header"]["number"], "| validator:", block["header"]["validator"]) 
                    print("Merkle root:", block["header"]["merkle_root"], "| hash:", block["hash"]) 
                    for index, tx in enumerate(block["transactions"]): 
                        print(index, tx["type"], tx["id"], tx["outputs"]) 
            elif choice == "9": 
                block_index = int(input("Block number: ")) 
                if not 0 <= block_index < len(chain["blocks"]): 
                    raise ValueError("Invalid block number") 
                index = int(input("Transaction index: ")) 
                proof, valid = proof(chain["blocks"][block_index], index) 
                print("Proof:", proof) 
                print("Merkle proof valid" if valid else "Merkle proof invalid") 
            else: 
                print("Unknown command") 
        except (ValueError, KeyError, IndexError, TypeError, OSError) as error: 
            print("Error:", error) 
        except (KeyboardInterrupt, EOFError): 
            print("Client closed") 
            break 


if __name__ == "__main__": 
    run() 
