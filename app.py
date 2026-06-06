import streamlit as st
import requests

# Sayfa Ayarları
st.set_page_config(page_title="Gezi Rehberi", page_icon="🌍", layout="wide")

STRAPI_URL = "http://127.0.0.1:1337"
STRAPI_TOKEN = "2c63a0a01fd942ca9a9f04331cef6e4f48552c5da3d52b77b195f06e12d0db59ef8de0dddae906be30008ca242036f97c322129490dbf3dd41c7a70b1f29f6ca12f0e9bd4bc10340291de6ab7add1a32beb0bb2bf50f8d30a02e72f5ba632de8725fe5fb56170a68f0efcf86bd4aaaba4ac7c62c22be9b89f19509e11934df48"
headers = {"Authorization": f"Bearer {STRAPI_TOKEN}"}

st.title("🌍 Yapay Zeka Destekli Gezi Rehberi")
st.markdown("Strapi v5 ve Yapay Zeka entegrasyonu ile hazırlanmış modern seyahat uygulaması.")
st.write("---")

def verileri_cek():
    url = f"{STRAPI_URL}/api/places?populate=*"
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            return response.json().get("data", [])
    except Exception as e:
        st.error(f"Bağlantı hatası: {e}")
    return []

mekanlar = verileri_cek()

if mekanlar:
    # Sol Menü Filtreleme İçin Şehir İsimlerini Toplama
    sehirler = set()
    for mekan in mekanlar:
        city_data = mekan.get("city")
        if city_data:
            sehirler.add(city_data.get("Ad", "Bilinmeyen Şehir"))
            
    st.sidebar.header("📌 Filtreleme")
    secilen_sehir = st.sidebar.selectbox("Bir Şehir Seçin:", ["Tüm Şehirler"] + list(sehirler))

    # Mekanları Ekrana Listeleme
    for mekan in mekanlar:
        # Strapi v5 doğrudan erişim yapısı
        mekan_adi = mekan.get("Mekan_Adi", "İsimsiz Mekan")
        aciklama_tr = mekan.get("Aciklama", "Açıklama mevcut değil.")
        aciklama_en = mekan.get("Aciklama_EN", "No description available.")
        puan = mekan.get("Puan", 0)
        
        # Şehir Bilgisi
        city_data = mekan.get("city")
        mekan_sehir = city_data.get("Ad", "Bilinmeyen Şehir") if city_data else "Bilinmeyen Şehir"
        
        # Filtreleme Mantığı
        if secilen_sehir != "Tüm Şehirler" and mekan_sehir != secilen_sehir:
            continue

        # Kapak Resmi URL'si Çözümleme
        resim_url = None
        resim_data = mekan.get("Kapak_Resmi")
        if resim_data and isinstance(resim_data, dict):
            resim_yolu = resim_data.get("url", "")
            resim_url = STRAPI_URL + resim_yolu

        # Modern Kart Tasarımı (Sol Resim, Sağ Detaylar)
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if resim_url:
                st.image(resim_url, use_container_width=True, caption=mekan_adi)
            else:
                st.info("Kapak resmi yüklenemedi.")
                
        with col2:
            st.subheader(f"📍 {mekan_adi}")
            st.write(f"**Şehir:** {mekan_sehir} | ⭐ **Değerlendirme Puanı:** {puan}/5")
            
            # TR/EN Dil Sekmeleri
            tab_tr, tab_en = st.tabs(["🇹🇷 Türkçe Açıklama", "🇬🇧 English Description"])
            with tab_tr:
                st.info(aciklama_tr)
            with tab_en:
                st.warning(aciklama_en)
                
        st.markdown("<br><hr>", unsafe_allow_html=True)
else:
    st.warning("Veritabanından bilgi alınamadı veya liste boş.")