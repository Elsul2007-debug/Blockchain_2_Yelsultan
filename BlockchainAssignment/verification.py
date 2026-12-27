from storage import block_hash
from merkle import merkle_root 


def check_chain(chain): 
    if not isinstance(chain, dict) or not isinstance(chain.get("blocks"), list) or not chain["blocks"]: 
        return False, "Blockchain has no blocks" 
    previous = "" 
    for index, block in enumerate(chain["blocks"]): 
        prefix = f"Block {index}: " 
        try: 
            header = block["header"] 
            records = block["records"] 
            if not isinstance(records, list) or not records or not all(isinstance(record, str) for record in records): 
                return False, prefix + "invalid records" 
            if header["number"] != index: 
                return False, prefix + "wrong block number" 
            if header["previous_hash"] != previous: 
                return False, prefix + "wrong previous hash" 
            if header["merkle_root"] != merkle_root(records): 
                return False, prefix + "wrong Merkle root" 
            if not isinstance(header["nonce"], int) or header["nonce"] < 0 or not isinstance(header["time"], str) or not isinstance(header["miner"], str): 
                return False, prefix + "invalid header" 
            if block_hash(header) != block["hash"]: 
                return False, prefix + "wrong block hash" 
            if index > 0 and not block["hash"].startswith("00"): 
                return False, prefix + "invalid Proof of Work" 
            previous = block["hash"] 
        except (KeyError, TypeError, ValueError, AttributeError): 
            return False, prefix + "malformed block" 
    return True, "Blockchain is valid" 
