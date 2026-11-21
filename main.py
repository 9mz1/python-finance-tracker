from datetime import datetime
import os
import time
import pandas as pd
import matplotlib.pyplot as plt



def create_account(name):
    if os.path.exists(f"accounts/{name}.csv"):
        print("Account already exists")
        time.sleep(1)
        return
    else:
        df = pd.DataFrame(columns=["Date", "Description", "Amount", "Category"])
        bal = float(input("Enter Starting Balance Or Leave Empty If none: "))
        if bal:
            df.loc[0] = ["", "Opening Balance", bal, "OB"]
        df.to_csv(f"accounts/{name}.csv", index=False)
        print(f"Account created: {name}")
        time.sleep(1)

def delete_account(name):
    try:
        os.remove(f"accounts/{name}.csv")
        print(f"Account deleted: {name}")
    except FileNotFoundError:
        print(f"Account '{name}' does not exist.")
    time.sleep(1)

def read_account(acc):
    df = pd.read_csv(f"accounts/{acc}.csv")
    return df



def add_transaction(df, acc):
    categories = ["Food", "Transport", "Subscription", "Grocery", "Other"]

    print("ADD NEW TRANSACTION")

    date = input("Enter Date (DD-MM-YYYY) Or Leave Empty For Current Date: ")
    if not date:
        date = datetime.now().strftime("%d-%m-%Y")
 

    description = input("Enter Description: ")

    while True:
        try:
            amount = float(input("Enter Amount: "))
            break
        except ValueError:
            print("Enter ONLY NUMBERS.")

    print('Choose a category')
    for x, y in enumerate(categories, start=1):
        print(f"{x}. {y}")
    while True:
        try:
            inp = int(input())
        except ValueError:
            print("Enter ONLY A NUMBER")
        if inp > len(categories) or inp < 0:
            print("Enter ONLY A NUMBER FROM THE FOLLOWING")
        else:
            break
    category = categories[inp-1]
    

    new_row = pd.DataFrame({"Date": [date], "Description": [description], "Amount": [amount], "Category": [category]})
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(f"accounts/{acc}.csv", index=False)
    print("Transaction added")
    time.sleep(2)
    # return df

def remove_transaction(df, acc):
    print("REMOVE TRANSACTION")
    date = input("Enter Date (DD-MM-YYYY) Or Leave Empty For Current Date: ")
    if not date:
        date = datetime.now().strftime("%d-%m-%Y")
 
    description = input("Enter Description: ")
    df = df[~((df["Date"] == date) & (df["Description"] == description))]
    df.to_csv(f"accounts/{acc}.csv", index=False)
    print("Transaction Removed")
    time.sleep(2)

def view_transactions(df):
    if df.empty:
        print("No transactions found.")
        time.sleep(2)
        return
    df = df.copy()
    df["_d"] = pd.to_datetime(df["Date"], format="%d-%m-%Y", errors="coerce")
    df = df.sort_values("_d", na_position="first", kind="stable").drop(columns="_d").reset_index(drop=True)
    total_row = pd.DataFrame({"Date": [""], "Description": ["TOTAL"], "Amount": [df["Amount"].sum()]})
    print(pd.concat([df, total_row], ignore_index=True).fillna("").to_string(index=False, float_format="{:.2f}".format))
    time.sleep(2)

def edit_transaction(df, acc):
    print("EDIT TRANSACTION")
    date = input("Enter Date Of Transaction To Edit (DD-MM-YYYY): ")
    if not date:
        date = datetime.now().strftime("%d-%m-%Y")

    description = input("Enter Description Of Transaction To Edit: ")
    while True:
        try:
            amount = float(input("Enter Amount: "))
            break
        except ValueError:
            print("Enter ONLY NUMBERS.")

    mask = (df["Date"] == date) & (df["Description"] == description) & (df["Amount"] == amount)
    if not mask.any():
        print("Transaction not found.")
        time.sleep(2)
        return

    new_date = input("Enter New Date (DD-MM-YYYY) Or Leave Empty To Keep Current: ") or date
    new_description = input("Enter New Description Or Leave Empty To Keep Current: ") or description
    new_amount_str = input("Enter New Amount Or Leave Empty To Keep Current: ")
    while True:
        try:
            new_amount = float(new_amount_str) if new_amount_str else amount
            break
        except ValueError:
            print("Enter ONLY NUMBERS.")

    df.loc[mask, ["Date", "Description", "Amount"]] = [new_date, new_description, new_amount]
    df.to_csv(f"accounts/{acc}.csv", index=False)
    print("Transaction edited")
    time.sleep(2)

def transfer(acc):
    print("TRANSFER")
    to_acc = input("Enter Account To Transfer To: ").lower()
    if to_acc == acc:
        print("Can't transfer to the same account.")
        time.sleep(2)
        return
    if not os.path.exists(f"accounts/{to_acc}.csv"):
        print(f"Account '{to_acc}' does not exist.")
        time.sleep(2)
        return

    amount = float(input("Enter Amount: "))
    date = input("Enter Date (DD-MM-YYYY) Or Leave Empty For Current Date: ")
    if not date:
        date = datetime.now().strftime("%d-%m-%Y")

    from_df = read_account(acc)
    to_df = read_account(to_acc)

    out_row = pd.DataFrame({"Date": [date], "Description": [f"Transfer to {to_acc}"], "Amount": [-amount], "Category": ["Transfer"]})
    in_row = pd.DataFrame({"Date": [date], "Description": [f"Transfer from {acc}"], "Amount": [amount], "Category": ["Transfer"]})

    pd.concat([from_df, out_row], ignore_index=True).to_csv(f"accounts/{acc}.csv", index=False)
    pd.concat([to_df, in_row], ignore_index=True).to_csv(f"accounts/{to_acc}.csv", index=False)

    print(f"Transferred {amount:.2f} from {acc} to {to_acc}")
    time.sleep(2)

def balance(df):
    return df["Amount"].sum()

def main():
    accounts_list = []

    if not os.path.exists("accounts"):
        os.makedirs("accounts")
    for file in os.listdir("accounts"):
        if file.endswith(".csv"):
            accounts_list.append(file[:-4])

    print("ACCOUNT MENU")

    for i in accounts_list:
        print(f"- {i}: {balance(read_account(i)):>10.2f}")
    print('-------------------')

    print("1. Create Account \n2. Delete Account \n-- Enter Account name to choose account \n-- 'Q' to quit")
    print('-------------------')
    inp = input("Enter your choice (1-2): ").lower()

    if inp == "1":
        name = input("Enter Account Name: ").lower()
        if not name:
            print("Enter A Name")
            time.sleep(1)
        else:
            create_account(name)
    elif inp == "2":
        name = input("Enter Account Name: ").lower()
        if not name:
            print("Enter A Name")
            time.sleep(1)
            return
        inp = input("Are you sure you want to delete this account? (y/n): ").lower()
        if inp == "y":
            delete_account(name)
        else:
            print("Account deletion canceled.")
    elif inp in accounts_list:
        account_func(inp)
    elif inp == "q":
        print("Quitting...")
        exit()
    else:
        print("Invalid choice")

    print(accounts_list)

def account_func(acc):
    while True:
        df = read_account(acc)
        print('-------------------')
        print(acc)
        print('-------------------')
        print(f"Balance: {balance(df):.2f}")
        print('-------------------')
        print("1. Add Transaction \n2. Remove Transaction \n3. View Transactions \n4. Edit Transaction \n5. Transfer Amount \n6. Back to Account Menu")
        print('-------------------')
        inp = input("Enter your choice (1-5): ").lower()
        print('-------------------')

        if inp == "1":
            add_transaction(df, acc)
        elif inp == "2":
            remove_transaction(df, acc)
        elif inp == "3":
            view_transactions(df)
        elif inp == "4":
            edit_transaction(df, acc)
        elif inp == "5":
            transfer(acc)
        elif inp == "6":
            return
        else:
            print("Invalid choice")

while True:
    main()
    