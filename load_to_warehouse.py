import pandas as pd
from sqlalchemy import create_engine
import os

# --- CẤU HÌNH KẾT NỐI POSTGRESQL ---
# Thay đổi thông tin dưới đây cho đúng với máy của bạn
DB_USER = 'postgres'       # Thường mặc định là postgres
DB_PASSWORD = '123' # <--- NHẬP MẬT KHẨU CỦA BẠN VÀO ĐÂY
DB_HOST = 'localhost'      # Máy cá nhân thì để localhost
DB_PORT = '5432'           # Cổng mặc định của Postgres
DB_NAME = 'batdongsan_db'  # Tên database bạn vừa tạo trong pgAdmin

# Chuỗi kết nối (Connection String)
connection_str = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

# Danh sách các file đã làm sạch (kết quả từ Phase 2)
files = {
    'final_properties.csv': 'fact_properties',       # Tên file -> Tên bảng trong DB
    'final_transactions.csv': 'fact_transactions',
    'final_owners.csv': 'dim_owners',
    'final_locations.csv': 'dim_locations',
    'final_market_indicators.csv': 'dim_market'
}

def load_data_to_postgres():
    print("--- BẮT ĐẦU ĐẨY DỮ LIỆU LÊN DATA WAREHOUSE ---\n")
    
    # 1. Tạo kết nối (Engine)
    try:
        engine = create_engine(connection_str)
        # Thử kết nối
        connection = engine.connect()
        print(f"-> Kết nối thành công đến database: {DB_NAME}")
        connection.close()
    except Exception as e:
        print(f"LỖI KẾT NỐI: {e}")
        print("Gợi ý: Kiểm tra lại mật khẩu hoặc tên database trong code.")
        return

    # 2. Duyệt qua từng file và đẩy lên
    for csv_file, table_name in files.items():
        if os.path.exists(csv_file):
            print(f">>> Đang xử lý: {csv_file} -> Bảng: {table_name}")
            
            # Đọc file CSV
            df = pd.read_csv(csv_file)
            
            # Đẩy vào SQL
            # if_exists='replace': Nếu bảng đã có thì xóa đi tạo lại (làm mới)
            # index=False: Không thêm cột số thứ tự (index) của pandas vào
            try:
                df.to_sql(name=table_name, con=engine, if_exists='replace', index=False)
                print(f"   - Thành công! Đã thêm {len(df)} dòng vào bảng '{table_name}'.")
            except Exception as e:
                print(f"   - Lỗi khi đẩy dữ liệu: {e}")
        else:
            print(f"   - Bỏ qua: Không tìm thấy file {csv_file}")

    print("\n--- HOÀN TẤT QUÁ TRÌNH ETL (Extract - Transform - Load) ---")

if __name__ == "__main__":
    load_data_to_postgres()