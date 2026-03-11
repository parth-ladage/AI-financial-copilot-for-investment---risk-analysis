import pymysql

conn = pymysql.connect(host='localhost', port=3306, user='root', password='#)@))%', database='financial_copilot')
cursor = conn.cursor()

# Check if asset_type column already exists in stock_prices
cursor.execute("SHOW COLUMNS FROM stock_prices LIKE 'asset_type'")
if not cursor.fetchone():
    cursor.execute("ALTER TABLE stock_prices ADD COLUMN asset_type VARCHAR(10) NOT NULL DEFAULT 'stock'")
    print("Added asset_type to stock_prices")
else:
    print("asset_type already exists in stock_prices")

# Check if asset_type column already exists in stock_features
cursor.execute("SHOW COLUMNS FROM stock_features LIKE 'asset_type'")
if not cursor.fetchone():
    cursor.execute("ALTER TABLE stock_features ADD COLUMN asset_type VARCHAR(10) NOT NULL DEFAULT 'stock'")
    print("Added asset_type to stock_features")
else:
    print("asset_type already exists in stock_features")

# Make volume nullable
cursor.execute("ALTER TABLE stock_prices MODIFY volume BIGINT NULL")
print("Made volume nullable")

conn.commit()
conn.close()
print("Migration complete!")
