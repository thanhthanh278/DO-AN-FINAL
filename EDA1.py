#Bước 1: Load dữ liệu & Làm sạch hiển thị
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Cấu hình hiển thị: Số thực có dấu phẩy ngăn cách, không hiện 'e+', hiển thị tối đa cột
pd.options.display.float_format = '{:,.0f}'.format
pd.set_option('display.max_columns', None)

# 1. Đọc file Master
# encoding='utf-8-sig' để đọc tốt tiếng Việt nếu có
try:
    df = pd.read_csv('master_data_sample.csv', encoding='utf-8-sig')
except:
    df = pd.read_csv('master_data_sample.csv', encoding='latin-1')

# 2. Ép kiểu dữ liệu (nếu cần)
# Đảm bảo giá tiền là số nguyên (Int) cho đẹp
if 'price_vnd' in df.columns:
    df['price_vnd'] = df['price_vnd'].fillna(0).astype('int64')
    
if 'transaction_price_vnd' in df.columns:
    df['transaction_price_vnd'] = df['transaction_price_vnd'].fillna(0).astype('int64')

print("--- ĐÃ LOAD DỮ LIỆU THÀNH CÔNG ---")
print(f"Kích thước bảng: {df.shape[0]} dòng, {df.shape[1]} cột")
df.head(3)

#Bước 2: Kiểm tra cấu trúc (Data Structure)
# Xem thông tin các cột và số lượng Non-Null
df.info()

# Kiểm tra nhanh số lượng giá trị bị thiếu (Null)
print("\n--- SỐ LƯỢNG DỮ LIỆU MISSING ---")
print(df.isnull().sum()[df.isnull().sum() > 0])

#Bước 3: Thống kê mô tả (Descriptive Statistics)
# Chỉ lấy các cột quan trọng để xem thống kê
stats_cols = ['size_m2', 'price_vnd', 'price_per_m2', 'days_on_market', 'transaction_price_vnd']

# .T để chuyển hàng thành cột cho dễ nhìn
df[stats_cols].describe().T

#Bước 4: Phân tích đơn biến - Định tính (Categorical)
fig, ax = plt.subplots(1, 2, figsize=(16, 6))

# 1. Biểu đồ tròn: Tỷ lệ phân bố theo Thành phố
city_counts = df['city'].value_counts()
ax[0].pie(city_counts, labels=city_counts.index, autopct='%1.1f%%', startangle=140, colors=sns.color_palette('pastel'))
ax[0].set_title('Tỷ lệ Bất động sản theo Thành phố')

# 2. Biểu đồ cột: Số lượng theo Loại nhà
sns.countplot(data=df, x='property_type', ax=ax[1], palette='viridis', order=df['property_type'].value_counts().index)
ax[1].set_title('Số lượng theo Loại hình BĐS')
ax[1].bar_label(ax[1].containers[0]) # Hiện số trên đầu cột

plt.tight_layout()
plt.show()

#Bước 5: Phân tích đơn biến - Định lượng (Numerical)
plt.figure(figsize=(14, 5))

# Vẽ Histogram cho Giá Niêm Yết
# bins=50: chia làm 50 khoảng giá
sns.histplot(df['price_vnd'], bins=50, kde=True, color='skyblue')

plt.title('Phân phối Giá Niêm Yết (VND)')
plt.xlabel('Giá (VND)')
plt.ylabel('Tần suất')

# Tắt hiển thị e+10 ở trục X cho dễ nhìn
plt.ticklabel_format(style='plain', axis='x') 
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.show()

#Bước 6: Phát hiện ngoại lai (Outliers Detection)
plt.figure(figsize=(14, 6))

# So sánh Giá/m2 giữa các Thành phố
sns.boxplot(data=df, x='city', y='price_per_m2', palette='Set2')

plt.title('Phân bố Đơn giá/m2 theo từng Thành phố')
plt.ylabel('Đơn giá (VND/m2)')
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.show()