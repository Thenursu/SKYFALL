import numpy as np
from scipy.io.wavfile import write, read
import scipy.signal as signal
import matplotlib.pyplot as plt
from gtts import gTTS
import pygame
import os
import time


# --- YARDIMCI FONKSİYONLAR ---
def asistan_konus(metin):
    """Google'ın insansı sesini kullanarak profesyonel bir anons yapar."""
    try:
        tts = gTTS(text=metin, lang='tr')
        tts.save("anons.mp3")

        pygame.mixer.init()
        pygame.mixer.music.load("anons.mp3")
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            continue
        pygame.mixer.quit()
        # Dosyanın serbest kalması için kısa bir bekleme
        time.sleep(0.1)
        os.remove("anons.mp3")
    except Exception as e:
        print(f"Sesli asistan hatası: {e}")


# --- ANA SİSTEM ---
def mat_ses_sistemi():
    # 1. HAZIRLIK
    print("\n[INFO] Sistem başlatılıyor...")
    if not os.path.exists('muzik.wav'):
        print("[HATA] 'muzik.wav' dosyası bulunamadı! Lütfen klasöre ekle.")
        return

    asistan_konus(
        "Mat-Ses İşitsel Analiz Sistemine hoş geldiniz. Lütfen analiz edilmesini istediğiniz fonksiyonu giriniz.")
    denklem = input("Fonksiyon (Örn: np.sin(x) veya x**2): ")

    try:
        # 2. VERİ OKUMA VE ANALİZ
        ornekleme_hizi, veri = read('muzik.wav')
        if len(veri.shape) > 1:
            veri = veri[:, 0]  # Stereo ise tek kanala indir

        # Fonksiyonu 30 adımda analiz et (Adım sayısını artırırsan hassasiyet artar)
        x_ekseni = np.linspace(0, 10, 30)
        x = x_ekseni  # Eval içinde kullanılacak
        y_ekseni = eval(denklem)

        # 3. GÖRSELLEŞTİRME
        plt.figure(figsize=(10, 5))
        plt.plot(x_ekseni, y_ekseni, color='blue', linewidth=2, label=f"y = {denklem}")
        plt.title("Mat-Ses Fonksiyon Analiz Grafiği", fontsize=14)
        plt.xlabel("X Ekseni (Zaman)")
        plt.ylabel("Y Ekseni (Frekans/Hız)")
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.legend()
        plt.show(block=False)  # Grafiği göster ama kodu durdurma

        # 4. MÜZİKAL DÖNÜŞTÜRME (PITCH MODULATION)
        y_norm = (y_ekseni - np.min(y_ekseni)) / (np.max(y_ekseni) - np.min(y_ekseni) + 1e-9)
        # Adele'in sesini çok bozmadan (0.85x ile 1.3x arası hız)
        hiz_oranlari = 0.85 + (y_norm * 0.45)

        final_ses = []
        parca_uzunlugu = int(len(veri) / len(hiz_oranlari))

        print("[...] Müzik analiz ediliyor ve fonksiyonla harmanlanıyor...")
        for i, oran in enumerate(hiz_oranlari):
            bas = i * parca_uzunlugu
            son = (i + 1) * parca_uzunlugu
            parca = veri[bas:son]

            # Resampling (Sesi bükme işlemi)
            yeni_uzunluk = int(len(parca) / oran)
            islenmis_parca = signal.resample(parca, yeni_uzunluk)
            final_ses.append(islenmis_parca)

        final_output = np.concatenate(final_ses)

        # 5. KAYIT VE ÇALMA
        cikis_dosyasi = "matses_final.wav"
        write(cikis_dosyasi, ornekleme_hizi, final_output.astype(np.int16))

        asistan_konus(
            f"Analiz tamamlandı. {denklem} fonksiyonu Skyfall eşliğinde işlendi. Veri dinletisi başlatılıyor.")

        # Sesi çal
        pygame.mixer.init()
        pygame.mixer.music.load(cikis_dosyasi)
        pygame.mixer.music.play()
        print(f"\n[✔] Çalınıyor: {cikis_dosyasi} (Durdurmak için Ctrl+C)")
        while pygame.mixer.music.get_busy():
            continue

    except Exception as e:
        print(f"Bir hata oluştu: {e}")
        asistan_konus("Girdiğiniz fonksiyon anlaşılamadı. Lütfen matematiksel formatı kontrol edin.")


if __name__ == "__main__":
    mat_ses_sistemi()