from fastapi import FastAPI
import random
from pydantic import BaseModel
from typing import Optional, Union
import sqlite3

class Urun(BaseModel):
    isim: str
    fiyat: float
    stok: int
    kategori: Union[str, None] = None  # kategori isteğe bağlı bir alan
    stoktavar: Optional[bool] = None  # stokta var mı bilgisi, başlangıçta None

def init_db():
    conn=sqlite3.connect("veritabani.db")
    cursor=conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS urunler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isim TEXT NOT NULL,
            fiyat REAL NOT NULL,
            stok INTEGER NOT NULL,
            kategori TEXT,
            stoktavar BOOLEAN NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

app= FastAPI(on_startup=[init_db])

@app.get("/")
def read_root():
    return {"İsim": "Ali İmran", "Yaş": 25, "Meslek": "Yazılım Mühendisi"}

@app.get("/soz/{kisi}")
def read_item(kisi: str):
    sozler = {
        "Hz.Muhammed": "İlim öğrenmek her Müslüman erkek ve kadın üzerine farzdır.",
        "Hz.Ömer": "Adalet, mülkün temelidir.",
        "Fatih Sultan Mehmet": "Ya ben İstanbul'u alırım ya İstanbul beni alır."
    }
    if kisi == "rastgele":
        cikti = random.choice(list(sozler.values()))
    else:
        cikti = sozler.get(kisi)  # burada atama (=) olmalı

    return {"output": cikti}

@app.post("/urun/")
def urun(urun: Urun):
    urun_dict = urun.dict()
    urun.stok=max(urun.stok, 0)  # stok negatifse sıfır yap
    urun_dict.update({"stok": urun.stok})  # güncellenmiş stok değerini dict'e ekle
    urun_dict.update({"stoktavar": urun.stok > 0})  # stokta var mı bilgisini ekle
    return {"output": urun_dict}

@app.post("/urun_ekle/")
def urun_ekle(urun: Urun):
    conn=sqlite3.connect("veritabani.db")
    cursor=conn.cursor()
    cursor.execute('''
        INSERT INTO urunler (isim, fiyat, stok, kategori, stoktavar)
        VALUES (?, ?, ?, ?, ?)
    ''', (urun.isim, urun.fiyat, urun.stok, urun.kategori, urun.stoktavar))
    conn.commit()
    conn.close()
    return {"output": "Ürün eklendi."}


