import pandas as pd
import os

# --- CẤU HÌNH ---
# Tỷ giá USD -> VND
EXCHANGE_RATE = 25400 
# Danh sách file cần xử lý
files = [
    'market_indicators.csv',
    'owners.csv',
    'properties.csv',
    'transactions.csv',
    'locations.csv'
]

def clean_standard(filename):
    print(f"\n>>> Đang xử lý file: {filename}")
    
    # 1. UNICODE & LOAD DATA
    # Sử dụng 'utf-8-sig' để đảm bảo hiển thị tốt tiếng Việt trong Excel/CSV
    try:
        df = pd.read_csv(filename, encoding='utf-8-sig')
    except UnicodeDecodeError:
        # Fallback nếu file không phải utf-8
        df = pd.read_csv(filename, encoding='latin1')

    # Lưu lại số lượng dòng ban đầu để so sánh
    original_rows = len(df)

    # 2. EMPTY ROW (Dòng rỗng)
    # Xóa các dòng mà TẤT CẢ các cột đều là NaN (không có dữ liệu)
    df.dropna(how='all', inplace=True)
    
    # 3. DUPLICATE (Trùng lặp)
    # Xóa các dòng trùng nhau hoàn toàn
    df.drop_duplicates(inplace=True)
    
    # In báo cáo nhanh
    deleted_rows = original_rows - len(df)
    if deleted_rows > 0:
        print(f"   - Đã xóa {deleted_rows} dòng (rỗng hoặc trùng lặp).")

    # 4. CURRENCY (Tiền tệ)
    # Chuyển đổi USD -> VND
    currency_cols = ['price_usd', 'transaction_price'] # Các cột có thể chứa tiền USD
    
    for col in currency_cols:
        if col in df.columns:
            # Tạo cột mới có hậu tố _vnd
            new_col = col.replace('usd', 'vnd').replace('price', 'price_vnd')
            if col == 'transaction_price': new_col = 'transaction_price_vnd' # Đặt tên lại cho đẹp
            
            df[new_col] = df[col] * EXCHANGE_RATE
            
            # Xóa cột USD cũ đi (hoặc giữ lại tùy nhu cầu, ở đây tôi xóa cho gọn)
            df.drop(columns=[col], inplace=True)
            print(f"   - Currency: Đã đổi {col} sang {new_col} (Tỷ giá: {EXCHANGE_RATE:,})")

    # 5. TIME (Thời gian)
    # Chuẩn hóa về dd/mm/yyyy
    time_cols = ['listing_date', 'transaction_date', 'date']
    
    for col in time_cols:
        if col in df.columns:
            # Bước quan trọng: Ép kiểu dữ liệu về datetime để máy tính "hiểu"
            # errors='coerce': Nếu có dòng lỗi (vd: "abc"), nó sẽ biến thành NaT (Not a Time) thay vì báo lỗi
            df[col] = pd.to_datetime(df[col], errors='coerce')
            
            # Sau đó format lại thành chuỗi hiển thị ngày/tháng/năm
            df[col] = df[col].dt.strftime('%d/%m/%Y')
            print(f"   - Time: Đã chuẩn hóa cột '{col}' về định dạng dd/mm/yyyy")

    return df

def main():
    print("--- BẮT ĐẦU GIAI ĐOẠN 1: LÀM SẠCH CƠ BẢN ---")
    
    for file_name in files:
        if os.path.exists(file_name):
            # Gọi hàm xử lý
            df_clean = clean_standard(file_name)
            
            # Lưu file tạm thời để dùng cho Giai đoạn 2
            # Đặt tên prefix là 'p1_' (Phase 1)
            output_name = f"p1_{file_name}"
            df_clean.to_csv(output_name, index=False, encoding='utf-8-sig')
            print(f"   -> Hoàn tất. Đã lưu: {output_name}")
        else:
            print(f"Lỗi: Không tìm thấy file {file_name}")

if __name__ == "__main__":
    main()