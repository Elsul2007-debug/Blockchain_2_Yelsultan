from datetime import datetime, timezone 
import json
from pathlib import Path  
from sha256 import sha256  
from merkle import merkle_root 

CHAIN_PATH = Path(__file__).resolve().parent / "chain.json" 


def block_hash(header):  
    text = json.dumps(header, sort_keys=True, separators=(",", ":"), ensure_ascii=False) 
    return sha256(text)  


def create_block(number, previous_hash, records, miner): 
    header = {  
        "number": number,  
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"), 
        "previous_hash": previous_hash,  
        "merkle_root": merkle_root(records),  
        "miner": miner,  
        "nonce": 0,  
    }  
    return {"header": header, "records": list(records), "hash": block_hash(header)}  


def save_chain(chain, path=CHAIN_PATH):  
    path = Path(path)  
    temporary = path.with_suffix(".tmp")  
    temporary.write_text(json.dumps(chain, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")  
    temporary.replace(path)  


def load_chain(path=CHAIN_PATH):  
    path = Path(path)  
    if not path.exists():  
        genesis = create_block(0, "", ["Genesis block"], "genesis")  
        save_chain({"blocks": [genesis], "pending": []}, path)  
    with path.open("r", encoding="utf-8") as file:  
        return json.load(file)  


def add_record(record, path=CHAIN_PATH):  
    if not isinstance(record, str) or not record.strip():  
        raise ValueError("Record cannot be empty.")  
    chain = load_chain(path)  
    chain["pending"].append(record.strip())  
    save_chain(chain, path)  
