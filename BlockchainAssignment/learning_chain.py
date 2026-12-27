import copy 
import json 
from datetime import datetime, timezone 
from pathlib import Path 
from sha256 import sha256 
from merkle import merkle_root, merkle_proof, verify_proof 
from BlockchainAssignment.learning_crypto import address, public_key, sign, verify_signature 

REWARD = 5 


def canonical(value): 
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) 


def now(): 
    return datetime.now(timezone.utc).isoformat() 


def body(tx): 
    return {"type": tx["type"], "inputs": [{"id": item["id"], "index": item["index"]} for item in tx["inputs"]], "outputs": tx["outputs"], "note": tx["note"], "timestamp": tx["timestamp"]} 


def tx_id(tx): 
    return sha256(canonical(body(tx))) 


def make_tx(kind, inputs, outputs, note, key=None): 
    tx = {"type": kind, "inputs": copy.deepcopy(inputs), "outputs": copy.deepcopy(outputs), "note": note, "timestamp": now()} 
    tx["id"] = tx_id(tx) 
    if key is not None: 
        for item in tx["inputs"]: 
            item["signature"] = sign(tx["id"], key) 
    return tx 


def output(address, amount, locked=False): 
    return {"address": address, "amount": amount, "locked": locked} 


def new_state(): 
    return {"utxo": {}, "seen": set(), "faucets": set()} 


def apply_tx(state, tx, allowed_reward=None, allow_genesis=False): 
    if tx["id"] != tx_id(tx) or tx["id"] in state["seen"]: 
        raise ValueError("Wrong or duplicate transaction ID") 
    kind, inputs, outputs = tx["type"], tx["inputs"], tx["outputs"] 
    if not isinstance(inputs, list) or not isinstance(outputs, list): 
        raise ValueError("Invalid transaction") 
    if not isinstance(tx["note"], str) or not isinstance(tx["timestamp"], str): 
        raise ValueError("Invalid note or timestamp") 
    for out in outputs: 
        public_key(out["address"]) 
        if type(out["amount"]) is not int or out["amount"] <= 0 or type(out["locked"]) is not bool: 
            raise ValueError("Invalid output") 
    consumed = [] 
    if kind == "genesis": 
        if not allow_genesis or inputs or outputs: 
            raise ValueError("Invalid genesis transaction") 
    elif kind == "faucet": 
        if inputs or len(outputs) != 1 or outputs[0]["amount"] != 100 or outputs[0]["locked"]: 
            raise ValueError("Invalid faucet") 
        if outputs[0]["address"] in state["faucets"]: 
            raise ValueError("Faucet already used") 
    elif kind == "reward": 
        if allowed_reward is None or inputs or len(outputs) != 1 or outputs[0] != output(allowed_reward, REWARD): 
            raise ValueError("Invalid reward") 
    elif kind in ("transfer", "stake", "unstake"): 
        if not inputs or not outputs: 
            raise ValueError("Missing inputs or outputs") 
        for item in inputs: 
            if type(item["index"]) is not int or item["index"] < 0: 
                raise ValueError("Invalid input index") 
            ref = (item["id"], item["index"]) 
            if ref in consumed or ref not in state["utxo"]: 
                raise ValueError("Missing, duplicate or spent input") 
            old = state["utxo"][ref] 
            if old["locked"] != (kind == "unstake"): 
                raise ValueError("Locked/unlocked input mismatch") 
            if not verify_signature(tx["id"], item.get("signature"), old["address"]): 
                raise ValueError("Invalid transaction signature") 
            consumed.append(ref) 
        old_outputs = [state["utxo"][ref] for ref in consumed] 
        owners = {out["address"] for out in old_outputs} 
        if len(owners) != 1: 
            raise ValueError("Inputs must belong to one account") 
        if sum(out["amount"] for out in old_outputs) != sum(out["amount"] for out in outputs): 
            raise ValueError("Inputs and outputs do not balance") 
        owner = next(iter(owners)) 
        if kind == "transfer": 
            if any(out["locked"] for out in outputs): 
                raise ValueError("Transfer cannot lock outputs") 
        elif kind == "stake": 
            if not any(out["locked"] for out in outputs) or any(out["address"] != owner for out in outputs): 
                raise ValueError("Stake must lock own coins") 
        elif any(out["locked"] or out["address"] != owner for out in outputs): 
            raise ValueError("Unstake must return unlocked own coins") 
    else: 
        raise ValueError("Unknown transaction type") 
    for ref in consumed: 
        del state["utxo"][ref] 
    for index, out in enumerate(outputs): 
        state["utxo"][(tx["id"], index)] = copy.deepcopy(out) 
    if kind == "faucet": 
        state["faucets"].add(outputs[0]["address"]) 
    state["seen"].add(tx["id"]) 


def get_balance(state, address): 
    available, locked = 0, 0 
    for out in state["utxo"].values(): 
        if out["address"] == address: 
            if out["locked"]: 
                locked += out["amount"] 
            else: 
                available += out["amount"] 
    return available, locked 


def make_spend(state, key, kind, amount, receiver=None): 
    owner = address(key) 
    if kind not in ("transfer", "stake", "unstake"): 
        raise ValueError("Invalid spend type") 
    if type(amount) is not int or amount <= 0: 
        raise ValueError("Amount must be a positive integer") 
    refs, total = [], 0 
    for ref, out in state["utxo"].items(): 
        if out["address"] == owner and out["locked"] == (kind == "unstake"): 
            refs.append({"id": ref[0], "index": ref[1]}) 
            total += out["amount"] 
            if total >= amount: 
                break 
    if total < amount: 
        raise ValueError("Not enough coins") 
    if kind == "transfer": 
        public_key(receiver) 
        outputs = [output(receiver, amount)] 
    else: 
        outputs = [output(owner, amount, kind == "stake")] 
    if total > amount: 
        if kind == "unstake": 
            raise ValueError("For this demo, unstake exactly the selected locked outputs") 
        outputs.append(output(owner, total - amount)) 
    return make_tx(kind, refs, outputs, "machine-made", key) 


def root(transactions): 
    return merkle_root([canonical(tx) for tx in transactions]) 


def header_hash(header): 
    return sha256(canonical(header)) 


def signed_header(header): 
    return canonical({key: value for key, value in header.items() if key != "signature"}) 


def genesis(): 
    tx = make_tx("genesis", [], [], "AI learning reference genesis") 
    header = {"number": 0, "time": now(), "previous_hash": "", "merkle_root": root([tx]), "validator": "", "signature": None} 
    return {"header": header, "transactions": [tx], "hash": header_hash(header)} 


def select_validator(state, previous_hash, transactions): 
    weights = {} 
    for out in state["utxo"].values(): 
        if out["locked"]: 
            address = out["address"] 
            weights[address] = weights.get(address, 0) + out["amount"] 
    if not weights: 
        for out in state["utxo"].values(): 
            weights[out["address"]] = 1 
        for tx in transactions: 
            if tx["type"] == "faucet": 
                weights[tx["outputs"][0]["address"]] = 1 
    if not weights: 
        raise ValueError("No validator candidates") 
    ticket = int(sha256(previous_hash + ":educational-pos"), 16) % sum(weights.values()) 
    for address, weight in sorted(weights.items()): 
        if ticket < weight: 
            return address 
        ticket -= weight 
    raise ValueError("Validator selection failed") 


def rebuild(chain): 
    state = new_state() 
    previous = "" 
    if not chain["blocks"]: 
        raise ValueError("Missing genesis") 
    for number, block in enumerate(chain["blocks"]): 
        header, transactions = block["header"], block["transactions"] 
        try: 
            if header["number"] != number or header["previous_hash"] != previous: 
                raise ValueError("Wrong number or previous hash") 
            if not transactions or header["merkle_root"] != root(transactions): 
                raise ValueError("Wrong Merkle root") 
            if block["hash"] != header_hash(header): 
                raise ValueError("Wrong block hash") 
            if number == 0: 
                if len(transactions) != 1 or transactions[0]["type"] != "genesis" or header["validator"] != "" or header["signature"] is not None: 
                    raise ValueError("Invalid genesis") 
                apply_tx(state, transactions[0], allow_genesis=True) 
            else: 
                if transactions[0]["type"] != "reward": 
                    raise ValueError("Missing validator reward") 
                validator = select_validator(state, previous, transactions[1:]) 
                if header["validator"] != validator or not verify_signature(signed_header(header), header["signature"], validator): 
                    raise ValueError("Wrong validator or block signature") 
                for tx in transactions[1:]: 
                    apply_tx(state, tx) 
                apply_tx(state, transactions[0], allowed_reward=validator) 
            previous = block["hash"] 
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as error: 
            raise ValueError(f"Block {number}: {error}") from error 
    return state 


def verify_chain(chain): 
    try: 
        rebuild(chain) 
        return True, "Blockchain is valid" 
    except (ValueError, KeyError, TypeError, IndexError, AttributeError) as error: 
        return False, str(error) 


def pending_state(chain): 
    state = rebuild(chain) 
    for tx in chain["pending"]: 
        apply_tx(state, tx) 
    return state 


def add_pending(chain, tx): 
    state = pending_state(chain) 
    apply_tx(state, tx) 
    chain["pending"].append(tx) 


def forge(chain, key): 
    state = rebuild(chain) 
    previous = chain["blocks"][-1]["hash"] 
    validator = select_validator(state, previous, chain["pending"]) 
    if address(key) != validator: 
        raise ValueError("Selected validator is " + validator) 
    transactions = list(chain["pending"]) 
    for tx in transactions: 
        apply_tx(state, tx) 
    reward = make_tx("reward", [], [output(validator, REWARD)], "reward") 
    apply_tx(state, reward, allowed_reward=validator) 
    transactions.insert(0, reward) 
    header = {"number": len(chain["blocks"]), "time": now(), "previous_hash": previous, "merkle_root": root(transactions), "validator": validator} 
    header["signature"] = sign(signed_header(header), key) 
    block = {"header": header, "transactions": transactions, "hash": header_hash(header)} 
    chain["blocks"].append(block) 
    chain["pending"] = [] 
    return block 


def save(path, chain): 
    path = Path(path) 
    temporary = path.with_suffix(".tmp") 
    temporary.write_text(json.dumps(chain, indent=2, ensure_ascii=False), encoding="utf-8") 
    temporary.replace(path) 


def load(path): 
    path = Path(path) 
    if not path.exists(): 
        save(path, {"blocks": [genesis()], "pending": []}) 
    return json.loads(path.read_text(encoding="utf-8")) 


def proof(block, index): 
    records = [canonical(tx) for tx in block["transactions"]] 
    proof = merkle_proof(records, index) 
    return proof, verify_proof(records[index], proof, block["header"]["merkle_root"]) 
