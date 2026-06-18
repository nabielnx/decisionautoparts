import pandas as pd
import random
import os

# Definisikan template brand dan nama sparepart per kategori
data_templates = {
    "Oli": {
        "brands": ["Yamalube", "Shell Advance", "Federal Oil", "Castrol Power1", "Motul", "Pertamina Enduro", "Top1", "Evalube", "Liqui Moly", "Ipone", "Ahm Oil", "SGO Suzuki"],
        "types": ["Super", "Gold", "AX5", "AX7", "Scooter LE", "MPX2", "SPX2", "Street", "Stroke 4", "Supreme", "Briliant", "Racing"],
        "base_price": 50000,
        "price_var": 100000
    },
    "Ban": {
        "brands": ["IRC", "Michelin", "FDR", "Swallow", "Aspira Premio", "Corsa Platinum", "Dunlop", "Zeneos", "Battlax", "Pirelli", "Maxxis"],
        "types": ["Sport XR", "Fasti Pro", "City Grip", "Angel CiTY", "Turino", "Blaze", "Sea Hawk", "Axcera", "Platinum", "Eco", "Pro"],
        "base_price": 120000,
        "price_var": 350000
    },
    "Kampas Rem": {
        "brands": ["Nissin", "TDR", "Federal", "Indoparts", "Daytona", "Bendix", "Elig", "AHM Astra", "SGP Suzuki", "RCA"],
        "types": ["Standard", "Ceramic", "Sintered", "Gold", "Racing", "Heavy Duty", "Eco Fit"],
        "base_price": 15000,
        "price_var": 60000
    },
    "Busi": {
        "brands": ["NGK", "Denso", "Bosch", "TDR", "Brisk", "Champion", "Daytona"],
        "types": ["Standard", "Iridium IX", "Platinum", "Twin Iridium", "Silver", "Double Iridium", "Super Iridium"],
        "base_price": 15000,
        "price_var": 95000
    },
    "Aki": {
        "brands": ["GS Astra", "Yuasa", "Motobatt", "Bosch", "Toyo", "Shorai", "Aspira"],
        "types": ["GTZ5S", "YTZ4V", "MBTX4U", "GM5Z", "M6", "Lithium", "Gel MTZ5S", "Standard Dry"],
        "base_price": 180000,
        "price_var": 300000
    },
    "Rantai & Gear": {
        "brands": ["DID", "SSS", "Federal", "Indoparts", "TDR", "Tajima", "Sinnob", "RK Takasago"],
        "types": ["428 Gold", "Baja Set", "Standard Set", "Heavy Duty Set", "Racing Edition", "Hyper Chain"],
        "base_price": 80000,
        "price_var": 400000
    },
    "V-Belt & Roller": {
        "brands": ["Gates Powerlink", "Kawahara", "Mitsuboshi", "AHM Astra", "CLD", "TDR", "Bando"],
        "types": ["Set Premium", "Racing Roller", "Standard V-Belt", "Double Cog", "Teflon Set"],
        "base_price": 50000,
        "price_var": 120000
    },
    "Shockbreaker": {
        "brands": ["YSS", "KTC", "Ride It", "DBS", "Kayaba Zeto", "Ohlins", "Showal", "Fastbike"],
        "types": ["DTG", "Extreme", "GP Series", "Hybrid", "Z-Series", "Mono Premium", "Tabung Atas"],
        "base_price": 300000,
        "price_var": 900000
    }
}

motor_types = ["Matic", "Sport", "Bebek"]

rows = []
used_names = set()

# Hasilkan 500 data unik
while len(rows) < 500:
    kategori = random.choice(list(data_templates.keys()))
    temp = data_templates[kategori]
    
    brand = random.choice(temp["brands"])
    tipe = random.choice(temp["types"])
    
    # Supaya namanya bervariasi dan unik
    suffix = random.choice(["", "V2", "Pro", "Series", "X", "Max", "Ultra", "Super"])
    nama_produk = f"{brand} {tipe} {suffix}".strip()
    
    if nama_produk in used_names:
        continue
    used_names.add(nama_produk)
    
    # Logika korelasi Kualitas, Daya Tahan, Rating, dan Harga
    # Kualitas diacak 5-10
    kualitas = random.randint(5, 10)
    
    # Daya tahan biasanya mirip dengan kualitas (+/- 1)
    daya_tahan = max(5, min(10, kualitas + random.choice([-1, 0, 1])))
    
    # Rating berkorelasi dengan kualitas
    # Kualitas 10 -> rating 4.7-5.0
    # Kualitas 5 -> rating 3.5-4.0
    rating = round(3.0 + (kualitas / 10.0) * 1.5 + random.uniform(0.1, 0.5), 1)
    rating = min(5.0, max(3.0, rating))
    
    # Harga berkorelasi dengan kualitas dan kategori
    faktor_harga = (kualitas - 4) / 6.0  # 0.16 hingga 1.0
    harga = int(temp["base_price"] + (temp["price_var"] * faktor_harga) + random.randint(-10000, 10000))
    harga = max(temp["base_price"], (harga // 1000) * 1000) # Bulatkan ke ribuan terdekat
    
    # Khusus shockbreaker Ohlins premium
    if "Ohlins" in nama_produk:
        harga = random.randint(1000000, 1500000)
        kualitas = 10
        daya_tahan = 10
        rating = 5.0
        
    stok = random.randint(5, 150)
    
    # Tentukan kecocokan jenis motor secara logis
    if kategori in ["V-Belt & Roller"]:
        jenis_motor = "Matic"
    elif "Scooter" in nama_produk or "Matic" in nama_produk:
        jenis_motor = "Matic"
    elif "Racing" in nama_produk or "Iridium" in nama_produk or "Ohlins" in nama_produk:
        jenis_motor = random.choice(["Sport", "Matic"])
    else:
        jenis_motor = random.choice(motor_types)
        
    rows.append({
        "produk": nama_produk,
        "kategori": kategori,
        "harga": harga,
        "kualitas": kualitas,
        "daya_tahan": daya_tahan,
        "rating": rating,
        "stok": stok,
        "jenis_motor": jenis_motor
    })

df_new = pd.DataFrame(rows)

# Buat direktori data jika belum ada
os.makedirs(os.path.dirname("data/"), exist_ok=True)
df_new.to_csv("data/sparepart.csv", index=False)
print("Berhasil men-generate 500 dataset ke data/sparepart.csv")
