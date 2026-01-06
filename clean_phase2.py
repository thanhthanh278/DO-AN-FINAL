import pandas as pd
import numpy as np
import os

# --- CẤU HÌNH ---
EXCHANGE_RATE = 25400
files = {
    'properties': 'p1_properties.csv',
    'transactions': 'p1_transactions.csv',
    'owners': 'p1_owners.csv',
    'market': 'p1_market_indicators.csv',
    'locations': 'p1_locations.csv'
}

def clean_advanced():
    print("--- BẮT ĐẦU GIAI ĐOẠN 2: XỬ LÝ CHI TIẾT (BẢN FIX LỖI TÊN CỘT) ---\n")

    # 1. LOAD DỮ LIỆU
    dfs = {}
    for key, filename in files.items():
        if os.path.exists(filename):
            dfs[key] = pd.read_csv(filename)
            # a. Xóa khoảng trắng thừa ở tên cột
            dfs[key].columns = dfs[key].columns.str.strip()
            
            # b. FIX LỖI "price_vnd_vnd": Đổi tên cột về lại chuẩn
            # Nếu lỡ có cột price_vnd_vnd thì đổi ngay về price_vnd
            dfs[key].rename(columns={'price_vnd_vnd': 'price_vnd'}, inplace=True)
            
        else:
            print(f"Lỗi: Không tìm thấy file {filename}. Hãy chạy Phase 1 trước.")
            return

    # === FILE PROPERTIES ===
    print(">>> Xử lý: Properties")
    df_prop = dfs['properties']

    # --- FAILSAFE: KIỂM TRA CỘT GIÁ ---
    # Kiểm tra xem có cột price_vnd chưa
    if 'price_vnd' not in df_prop.columns:
        # Nếu không có price_vnd, thử tìm price_usd để cứu vãn
        if 'price_usd' in df_prop.columns:
             print("   ! Cảnh báo: Đang chuyển đổi price_usd -> price_vnd")
             df_prop['price_vnd'] = df_prop['price_usd'] * EXCHANGE_RATE
             df_prop.drop(columns=['price_usd'], inplace=True)
        else:
             print("   ! LỖI: Không tìm thấy cột giá (price_vnd hoặc price_usd).")
             # In ra danh sách cột hiện có để bạn dễ debug
             print(f"     Các cột hiện có: {list(df_prop.columns)}")

    # A. ERROR LOGIC: Xử lý dữ liệu <= 0
    cols_check = ['size_m2', 'price_vnd', 'days_on_market']
    for col in cols_check:
        if col in df_prop.columns:
            count_error = df_prop[df_prop[col] <= 0].shape[0]
            if count_error > 0:
                print(f"   - Phát hiện {count_error} dòng lỗi cột '{col}' -> Chuyển thành NaN")
                df_prop.loc[df_prop[col] <= 0, col] = np.nan

    # B. MISSING VALUES (IMPUTE)
    for col in cols_check:
        if col in df_prop.columns:
            if df_prop[col].isnull().sum() > 0:
                median_val = df_prop[col].median()
                df_prop[col] = df_prop[col].fillna(median_val)
                print(f"   - Đã điền khuyết cột '{col}' bằng Median: {median_val:,.2f}")

    # C. EXPAND DATA
    if 'listing_date' in df_prop.columns:
        df_prop['listing_date'] = pd.to_datetime(df_prop['listing_date'], format='%d/%m/%Y', errors='coerce')
        df_prop['listing_year'] = df_prop['listing_date'].dt.year
        df_prop['listing_month'] = df_prop['listing_date'].dt.month
        df_prop['listing_quarter'] = df_prop['listing_date'].dt.quarter
        print("   - Expand: Đã tách listing_date")
        df_prop['listing_date'] = df_prop['listing_date'].dt.strftime('%d/%m/%Y')

    # Tạo cột Đơn giá (Price per m2)
    if 'price_vnd' in df_prop.columns and 'size_m2' in df_prop.columns:
        df_prop['price_per_m2'] = df_prop['price_vnd'] / df_prop['size_m2']
        print("   - Expand: Đã tạo cột 'price_per_m2'")

    # === FILE OWNERS ===
    print("\n>>> Xử lý: Owners")
    df_own = dfs['owners']
    if 'owner_type' in df_own.columns:
        df_own['owner_type'] = df_own['owner_type'].str.strip().str.title()
        print("   - Normalize: Đã chuẩn hóa owner_type")

    # === FILE TRANSACTIONS ===
    print("\n>>> Xử lý: Transactions")
    df_trans = dfs['transactions']
    
    # Fix lỗi tương tự cho file transactions nếu có
    if 'transaction_price_vnd_vnd' in df_trans.columns:
         df_trans.rename(columns={'transaction_price_vnd_vnd': 'transaction_price_vnd'}, inplace=True)

    if 'transaction_price_vnd' not in df_trans.columns and 'transaction_price' in df_trans.columns:
         df_trans['transaction_price_vnd'] = df_trans['transaction_price'] * EXCHANGE_RATE
         df_trans.drop(columns=['transaction_price'], inplace=True)

    if 'transaction_date' in df_trans.columns:
        df_trans['transaction_date'] = pd.to_datetime(df_trans['transaction_date'], format='%d/%m/%Y', errors='coerce')
        df_trans['trans_year'] = df_trans['transaction_date'].dt.year
        df_trans['trans_month'] = df_trans['transaction_date'].dt.month
        print("   - Expand: Đã tách transaction_date")
        df_trans['transaction_date'] = df_trans['transaction_date'].dt.strftime('%d/%m/%Y')

    # --- LƯU KẾT QUẢ ---
    print("\n--- LƯU KẾT QUẢ CUỐI CÙNG ---")
    df_prop.to_csv('final_properties.csv', index=False, encoding='utf-8-sig')
    df_own.to_csv('final_owners.csv', index=False, encoding='utf-8-sig')
    df_trans.to_csv('final_transactions.csv', index=False, encoding='utf-8-sig')
    dfs['market'].to_csv('final_market_indicators.csv', index=False, encoding='utf-8-sig')
    dfs['locations'].to_csv('final_locations.csv', index=False, encoding='utf-8-sig')
    print("-> Đã lưu tất cả các file 'final_...'. Xong!")

if __name__ == "__main__":
    clean_advanced()