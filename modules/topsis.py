"""
Modul TOPSIS (Technique for Order of Preference by Similarity to Ideal Solution)
Menghitung ranking alternatif berdasarkan kedekatan dengan solusi ideal.
"""

import numpy as np
import pandas as pd


def normalisasi(X: np.ndarray) -> np.ndarray:
    """
    Langkah 1: Normalisasi matriks keputusan.
    R_ij = x_ij / sqrt(sum(x_ij^2))
    
    Parameters:
        X: Matriks keputusan (alternatif x kriteria)
        
    Returns:
        Matriks ternormalisasi
    """
    penyebut = np.sqrt((X ** 2).sum(axis=0))
    # Hindari division by zero
    penyebut[penyebut == 0] = 1
    return X / penyebut


def matriks_berbobot(R: np.ndarray, bobot: np.ndarray) -> np.ndarray:
    """
    Langkah 2: Menghitung matriks keputusan ternormalisasi terbobot.
    Y_ij = w_j * R_ij
    
    Parameters:
        R: Matriks ternormalisasi
        bobot: Array bobot kriteria
        
    Returns:
        Matriks terbobot
    """
    return R * bobot


def solusi_ideal(Y: np.ndarray, tipe_kriteria: list) -> tuple:
    """
    Langkah 3: Menentukan solusi ideal positif (A+) dan negatif (A-).
    
    Parameters:
        Y: Matriks terbobot
        tipe_kriteria: list 'benefit' atau 'cost' untuk setiap kriteria
        
    Returns:
        Tuple (A_positif, A_negatif)
    """
    A_pos = np.zeros(Y.shape[1])
    A_neg = np.zeros(Y.shape[1])
    
    for j in range(Y.shape[1]):
        if tipe_kriteria[j] == 'benefit':
            A_pos[j] = np.max(Y[:, j])
            A_neg[j] = np.min(Y[:, j])
        else:  # cost
            A_pos[j] = np.min(Y[:, j])
            A_neg[j] = np.max(Y[:, j])
    
    return A_pos, A_neg


def hitung_jarak(Y: np.ndarray, A_pos: np.ndarray, A_neg: np.ndarray) -> tuple:
    """
    Langkah 4: Menghitung jarak setiap alternatif ke solusi ideal.
    D+ = sqrt(sum((Y_ij - A+_j)^2))
    D- = sqrt(sum((Y_ij - A-_j)^2))
    
    Parameters:
        Y: Matriks terbobot
        A_pos: Solusi ideal positif
        A_neg: Solusi ideal negatif
        
    Returns:
        Tuple (D_positif, D_negatif)
    """
    D_pos = np.sqrt(((Y - A_pos) ** 2).sum(axis=1))
    D_neg = np.sqrt(((Y - A_neg) ** 2).sum(axis=1))
    
    return D_pos, D_neg


def hitung_preferensi(D_pos: np.ndarray, D_neg: np.ndarray) -> np.ndarray:
    """
    Langkah 5: Menghitung nilai preferensi (skor TOPSIS).
    V_i = D- / (D+ + D-)
    
    Parameters:
        D_pos: Jarak ke solusi ideal positif
        D_neg: Jarak ke solusi ideal negatif
        
    Returns:
        Array skor preferensi (0 - 1)
    """
    penyebut = D_pos + D_neg
    penyebut[penyebut == 0] = 1  # Hindari division by zero
    return D_neg / penyebut


def topsis(df: pd.DataFrame, kriteria: list, bobot: np.ndarray, 
           tipe_kriteria: list) -> pd.DataFrame:
    """
    Menjalankan seluruh proses TOPSIS dan mengembalikan DataFrame dengan ranking.
    
    Parameters:
        df: DataFrame dengan data alternatif
        kriteria: List nama kolom kriteria
        bobot: Array bobot kriteria (harus berjumlah 1)
        tipe_kriteria: List 'benefit' atau 'cost' untuk setiap kriteria
        
    Returns:
        DataFrame dengan kolom tambahan: skor, ranking
    """
    X = df[kriteria].values.astype(float)
    
    # Langkah 1: Normalisasi
    R = normalisasi(X)
    
    # Langkah 2: Matriks terbobot
    Y = matriks_berbobot(R, bobot)
    
    # Langkah 3: Solusi ideal
    A_pos, A_neg = solusi_ideal(Y, tipe_kriteria)
    
    # Langkah 4: Jarak
    D_pos, D_neg = hitung_jarak(Y, A_pos, A_neg)
    
    # Langkah 5: Preferensi
    skor = hitung_preferensi(D_pos, D_neg)
    
    # Buat DataFrame hasil
    hasil = df.copy()
    hasil['skor'] = np.round(skor, 4)
    hasil['D+'] = np.round(D_pos, 4)
    hasil['D-'] = np.round(D_neg, 4)
    hasil = hasil.sort_values('skor', ascending=False).reset_index(drop=True)
    hasil['ranking'] = range(1, len(hasil) + 1)
    
    # Simpan data intermediate untuk ditampilkan
    detail = {
        'matriks_keputusan': X,
        'normalisasi': R,
        'terbobot': Y,
        'solusi_ideal_positif': A_pos,
        'solusi_ideal_negatif': A_neg,
        'D_positif': D_pos,
        'D_negatif': D_neg,
        'skor': skor
    }
    
    return hasil, detail
