from storage import CHAIN_PATH, load_chain, add_record 
from mining import gen_mine 
from verification import check_chain 
from merkle import merkle_proof, verify_proof 


def auto_print_block(auto_block): 
    auto_header = auto_block["header"] 
    print(f"Block {auto_header['number']} | Miner: {auto_header['miner']} | Records: {len(auto_block['records'])}") 
    print("Time:        ", auto_header["time"]) 
    print("Previous hash:", auto_header["previous_hash"] or "(none - genesis)") 
    print("Merkle root: ", auto_header["merkle_root"]) 
    print("Nonce:       ", auto_header["nonce"]) 
    print("Block hash:  ", auto_block["hash"]) 
    for auto_i, auto_record in enumerate(auto_block["records"]): 
        print(f"  [{auto_i}] {auto_record}") 


def auto_proof(auto_chain): 
    print("Available blocks:", ", ".join(str(auto_b["header"]["number"]) for auto_b in auto_chain["blocks"])) 
    auto_number = int(input("Block number: ")) 
    if not 0 <= auto_number < len(auto_chain["blocks"]): 
        raise ValueError("Invalid block number.") 
    auto_block = auto_chain["blocks"][auto_number] 
    for auto_i, auto_record in enumerate(auto_block["records"]): 
        print(f"[{auto_i}] {auto_record}") 
    auto_index = int(input("Record index: ")) 
    auto_path = merkle_proof(auto_block["records"], auto_index) 
    auto_record = auto_block["records"][auto_index] 
    auto_root = auto_block["header"]["merkle_root"] 
    print("Record:", auto_record) 
    print("Merkle proof (neighbour hashes):") 
    if not auto_path: 
        print("  Empty proof (single record).") 
    for auto_side, auto_hash in auto_path: 
        print(f"  {auto_side}: {auto_hash}") 
    print("Merkle root:", auto_root) 
    print("Proof is valid" if verify_proof(auto_record, auto_path, auto_root) else "Proof is invalid") 


def auto_main(): 
    auto_miner = input("Miner name: ").strip() 
    if not auto_miner: 
        print("Miner name is required.") 
        return 
    while True: 
        try: 
            auto_chain = load_chain() 
            print("\n=== My Blockchain === author: Yelsultan Tashkarayev | interface: automatic") 
            print(f"Miner: {auto_miner} | file: {CHAIN_PATH.name} | blocks: {len(auto_chain['blocks'])}") 
            print("1. Add a record\n2. Show waiting records\n3. Mine\n4. Verify\n5. Show blocks and block details\n6. Check a record with a Merkle proof\n7. Exit") 
            auto_choice = input("Choose: ").strip() 
            auto_chain = load_chain() 
            if auto_choice == "1": 
                add_record(input("Record: ")) 
                print("Record added.") 
            elif auto_choice == "2": 
                if auto_chain["pending"]: 
                    for auto_record in auto_chain["pending"]: 
                        print(auto_record) 
                else: 
                    print("No waiting records.") 
            elif auto_choice == "3": 
                print("Mining...") 
                auto_block = gen_mine(auto_miner) 
                print("Block mined!") 
                auto_print_block(auto_block) 
            elif auto_choice == "4": 
                print(check_chain(auto_chain)[1]) 
            elif auto_choice == "5": 
                for auto_block in auto_chain["blocks"]: 
                    auto_print_block(auto_block) 
                    print() 
            elif auto_choice == "6": 
                auto_proof(auto_chain) 
            elif auto_choice == "7": 
                print("Goodbye!") 
                break 
            else: 
                print("Choose a number from 1 to 7.") 
        except (EOFError, KeyboardInterrupt): 
            print("\nClient closed.") 
            break 
        except (ValueError, IndexError, KeyError, TypeError, OSError) as auto_error: 
            print("Error:", auto_error) 
            if input("Press Enter to continue, or type q to exit: ").strip().lower() == "q": 
                break 


if __name__ == "__main__": 
    auto_main() 
