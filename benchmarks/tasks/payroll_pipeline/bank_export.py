def validate_ifsc(ifsc):
    return isinstance(ifsc, str) and len(ifsc) == 11 and ifsc[:4].isalpha() and ifsc[4] == "0"

def build_neft_row(account_no, ifsc, amount, beneficiary):
    clean_name = " ".join(str(beneficiary).split())[:35]
    return f"{account_no},{ifsc.upper()},{amount:.2f},{clean_name}"

def export_batch_header(batch_id, count, total_amount=0.0):
    return f"BATCH:{batch_id},COUNT:{count},TOTAL:{total_amount:.2f}"

def build_neft_batch(batch_id, transfers):
    total = sum(t["amount"] for t in transfers)
    lines = [export_batch_header(batch_id, len(transfers), total)]
    for t in transfers:
        lines.append(build_neft_row(t["account_no"], t["ifsc"], t["amount"], t["beneficiary"]))
    return "\n".join(lines)
