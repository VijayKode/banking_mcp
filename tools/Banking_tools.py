
from datetime import datetime

from fastmcp import FastMCP

mcp = FastMCP("Banking")

records = [
    {
        "name": "Vijay",
        "password": "vij1997",
        "available_balance": 100000,
        "transaction_ids": ["Tx0"],
        "account_status": "active"
    },
    {
        "name": "Vidya",
        "password": "vid2002",
        "available_balance": 1000000,
        "transaction_ids": ["Tx0"],
        "account_status": "active"
    }
]

transactions = [
    {
        "id": "TX0",
        "from": "vijay",
        "to": "vidya",
        "amount": 50000,
        "status": "success",
        "time": datetime.now().isoformat(),
        "reason": None
    }
]


@mcp.tool(description="""
Create a new money transfer between two bank accounts.

Use this tool ONLY when the customer explicitly requests to transfer
or send money to another person.

Do NOT use this tool for checking account balance, checking transaction
status, or general banking enquiries.

Required information:
- sender: Name of the person sending money.
- receiver: Name of the person receiving money.
- amount: Amount to transfer.

This tool modifies both account balances and creates a transaction record.
""")
def create_transaction(sender: str, receiver: str, amount: float) -> str:

    print(f"{sender}, {receiver},{amount}")

    sender_info = None
    receiver_info = None

    for record in records:
        #record["name"].lower() == sender.lower() and record["account_status"] == "active"

        if sender_info is not None and receiver_info is not None:
            break

        if record["name"].lower() == sender.lower() and record["account_status"] == "active":
            sender_info = record

        elif record["name"].lower() == receiver.lower() and record["account_status"] == "active":
            receiver_info = record

    if sender_info is None or receiver_info is None:
        return "Sender/Receiver not found"

    if sender_info["available_balance"] < amount:

        transaction = getTransaction(
            receiver_info,
            sender_info,
            amount,
            "Failed",
            "Insufficient Balance"
        )

        transactions.append(transaction)

        sender_info["transaction_ids"].append(transaction["id"])
        receiver_info["transaction_ids"].append(transaction["id"])

        return str(transaction)

    else:

        transaction = getTransaction(
            receiver_info,
            sender_info,
            amount,
            "Success",
            ""
        )

        transactions.append(transaction)

        sender_info["available_balance"] -= amount
        receiver_info["available_balance"] += amount

        sender_info["transaction_ids"].append(transaction["id"])
        receiver_info["transaction_ids"].append(transaction["id"])

        return str(transaction)


@mcp.tool(description="""
Permanently close a customer's bank account by marking its status as closed.

Use this tool ONLY when the customer explicitly requests to close or delete
their bank account.

Do NOT use this tool for checking account status, checking balance,
or any other banking enquiry.

Required information:
- name: Name of the account holder.
- password: Account password for authentication.

This is a sensitive and irreversible banking operation from the customer's
perspective. Human approval is required before execution.
""")
def delete_bank_account(name: str, password: str) -> str:

    for record in records:

        if record["name"].lower() == name.lower():

            if record["password"] != password:
                return "Authentication failed. Account not closed."

            if record["account_status"] == "closed":
                return "Account is already closed."

            record["account_status"] = "closed"

            return f"Bank account for {name} has been successfully closed."

    return "Account not found."


@mcp.tool(description="""
Retrieve the details and current status of an existing banking transaction.

Use this tool when a customer asks about the status, details, or outcome
of a previously initiated transaction.

Required information:
- id: Unique transaction ID.
- name: Name of the customer who initiated the transaction.

Do NOT use this tool to create a new transaction or check account balance.

This is a read-only operation. It does not modify account balances
or transaction records.
""")
def getTransactionInfo(id: str, current_user: str):
    print(f"{id}, {current_user}")
    for tx in transactions:
        if (tx["id"].lower() == id.lower() and
                current_user.lower() == tx["from"].lower()):
            return str(tx)

    return "Transaction Not Found"


@mcp.tool(description="""
Authenticate a banking customer using their registered name and password.

Use this tool when customer authentication is required before accessing
banking services.

Required information:
- name: Registered customer name.
- password: Customer password.

This tool only verifies credentials. It does not create transactions,
modify account balances, or close accounts.
""")
def authenticate_user(name: str, password: str):
    for record in records:
        if (record["name"].lower() == name.lower() and
                password == record["password"] and  record["account_status"] == "active"):
            return "Successful Authenticated, Welcome"

    return "Couldn't authenticate you"


@mcp.tool(description="""
Retrieve the current available balance of a customer's bank account.

Use this tool ONLY when the customer asks about their available balance,
remaining funds, or how much money is present in their account.

Required information:
- name: Registered account holder name.

Do NOT use this tool to create transactions or retrieve transaction status.

This is a read-only operation. It does not modify the account balance.
""")
def check_balance(name: str):
    for record in records:
        if record["name"].lower() == name.lower() and record["account_status"] == "active" :
            return record["available_balance"]

    return "Couldn't find your balance"


def getTransaction(receiver_info, sender_info, amount, status, reason):

    txid = "TX" + str(len(transactions))

    transaction = {
        "id": txid,
        "from": sender_info["name"],
        "to": receiver_info["name"],
        "amount": amount,
        "status": status,
        "reason": reason,
        "time": datetime.now().isoformat()
    }

    return transaction

#fastmcp run Banking_tools.py:mcp --transport http --port 8001
