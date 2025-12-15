import mysql.connector

# Veritabanı bilgilerin
db_config = {
    'user': 'root',
    'password': '',
    'host': 'localhost',
    'database': 'kayip_esya_db'
}

print("\n--- VERİTABANI SÜTUN İSİMLERİ ---")

try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    # Sadece 1 tane ilan getir bakalım içinde ne var
    cursor.execute("SELECT * FROM bulunan_esyalar LIMIT 1")
    item = cursor.fetchone()
    
    if item:
        print("✅ İşte veritabanındaki gerçek sütun isimleri:")
        print(list(item.keys()))  # Sütun isimlerini yazdırır
        print("\n👇 ÖNEMLİ: Aşağıdaki listede 'id' mi yazıyor yoksa 'ID' mi?")
        print(item)
    else:
        print("❌ Tablo boş! Hiç ilan yok.")
        
    conn.close()

except Exception as e:
    print(f"❌ Hata: {e}")

print("-----------------------------------\n")