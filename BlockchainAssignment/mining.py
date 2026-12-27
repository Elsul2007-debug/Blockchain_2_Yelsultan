from storage import CHAIN_PATH, load_chain, save_chain, create_block, block_hash  
from verification import check_chain  


def gen_mine(gen_miner, gen_path=CHAIN_PATH):  
    gen_chain = load_chain(gen_path)  
    gen_valid, gen_message = check_chain(gen_chain)  
    if not gen_valid:  
        raise ValueError(gen_message)  
    gen_records = ["reward (generated) -> " + gen_miner + ": 50"] + gen_chain["pending"]  
    gen_previous = gen_chain["blocks"][-1]  
    gen_block = create_block(len(gen_chain["blocks"]), gen_previous["hash"], gen_records, gen_miner)  

    while not gen_block["hash"].startswith("00"):  
        gen_block["header"]["nonce"] += 1  
        gen_block["hash"] = block_hash(gen_block["header"])  

    gen_chain["blocks"].append(gen_block)  
    gen_chain["pending"] = []  
    save_chain(gen_chain, gen_path)
    return gen_block  
