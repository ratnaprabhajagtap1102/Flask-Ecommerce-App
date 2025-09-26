import pandas as pd

DATA_FILE = "data_new.xlsx"

def read_excel(sheet_name):
    try:
        df = pd.read_excel(DATA_FILE, sheet_name=sheet_name)
        return df
    except FileNotFoundError:
        if sheet_name == "Users":
            df = pd.DataFrame(columns=["UserID","Username","Password","Email","Role"])
        elif sheet_name == "Products":
            df = pd.DataFrame(columns=["ProductID","Name","Price","Stock","SellerID"])
        else:
            df = pd.DataFrame(columns=["OrderID","UserID","ProductID","Quantity","OrderDate"])
        df.to_excel(DATA_FILE, sheet_name=sheet_name, index=False)
        return df

def write_excel(df, sheet_name):
    with pd.ExcelWriter(DATA_FILE, mode='a', if_sheet_exists='replace') as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
