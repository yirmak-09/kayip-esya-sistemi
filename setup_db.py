import mysql.connector

# Veritabanı bağlantı ayarları
config = {
    'user': 'root',
    'password': '',
    'host': 'localhost'
}

def veritabani_kur():
    try:
        # 1. MySQL'e Bağlan
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        print("⏳ Veritabanı sıfırlanıyor...")

        # 2. Eski veritabanını sil ve yenisini oluştur
        cursor.execute("DROP DATABASE IF EXISTS kayip_esya_db")
        cursor.execute("CREATE DATABASE kayip_esya_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute("USE kayip_esya_db")
        
        print("✅ Veritabanı oluşturuldu.")

        # 3. Tabloları Oluştur (Sırayla)
        
        # KULLANICILAR
        cursor.execute("""
        CREATE TABLE kullanicilar (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            email VARCHAR(100) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        print("✅ 'kullanicilar' tablosu oluşturuldu.")

        # KATEGORİLER
        cursor.execute("""
        CREATE TABLE kategoriler (
            id INT AUTO_INCREMENT PRIMARY KEY,
            kategori_adi VARCHAR(50) NOT NULL
        )
        """)
        # Kategorileri ekle
        cursor.execute("INSERT INTO kategoriler (kategori_adi) VALUES ('Elektronik'), ('Giyim'), ('Cüzdan/Çanta'), ('Anahtar'), ('Belge'), ('Diğer')")
        print("✅ 'kategoriler' tablosu oluşturuldu.")

        # BULUNAN EŞYALAR
        cursor.execute("""
        CREATE TABLE bulunan_esyalar (
            item_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NULL, 
            title VARCHAR(100) NOT NULL,
            description TEXT NOT NULL,
            category VARCHAR(50),
            city VARCHAR(50),
            district VARCHAR(50),
            image_url VARCHAR(255),
            status VARCHAR(20) DEFAULT 'Available',
            found_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES kullanicilar(id) ON DELETE SET NULL
        )
        """)
        print("✅ 'bulunan_esyalar' tablosu oluşturuldu.")

        # TALEPLER (En çok hata veren kısım)
        cursor.execute("""
        CREATE TABLE talepler (
            request_id INT AUTO_INCREMENT PRIMARY KEY,
            item_id INT NOT NULL,
            user_id INT NOT NULL,
            message TEXT,
            status VARCHAR(20) DEFAULT 'Pending',
            request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES bulunan_esyalar(item_id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
        )
        """)
        print("✅ 'talepler' tablosu oluşturuldu.")

        # Test Kullanıcısı Ekle
        cursor.execute("INSERT INTO kullanicilar (username, email, password) VALUES ('test', 'test@gmail.com', '1234')")
        print("✅ Test kullanıcısı eklendi.")

        conn.commit()
        cursor.close()
        conn.close()
        print("\n🎉 İŞLEM BAŞARILI! Veritabanı tamamen hazır.")
        
    except mysql.connector.Error as err:
        print(f"\n❌ HATA OLUŞTU: {err}")

if __name__ == "__main__":
    veritabani_kur()