import random
from typing import Dict, List

import pandas as pd
import streamlit as st


# -----------------------------
# Yardımcı fonksiyonlar
# -----------------------------
def simulate_coin(trials: int) -> Dict[str, int]:
    """Yazı–tura simülasyonu."""
    counts = {"Yazı": 0, "Tura": 0}
    for _ in range(trials):
        result = random.choice(["Yazı", "Tura"])
        counts[result] += 1
    return counts


def simulate_fair_die(trials: int) -> Dict[int, int]:
    """Adil 6 yüzlü zar simülasyonu."""
    counts = {face: 0 for face in range(1, 7)}
    for _ in range(trials):
        result = random.randint(1, 6)
        counts[result] += 1
    return counts


def simulate_weighted_die(trials: int, weights: List[float]) -> Dict[int, int]:
    """
    Hileli 6 yüzlü zar simülasyonu.
    weights: [w1, w2, w3, w4, w5, w6]
    """
    faces = [1, 2, 3, 4, 5, 6]
    counts = {face: 0 for face in faces}
    for _ in range(trials):
        result = random.choices(faces, weights=weights, k=1)[0]
        counts[result] += 1
    return counts


def make_bar_chart_from_counts(counts: Dict, title: str):
    """Basit bar chart çizer."""
    df = (
        pd.DataFrame.from_dict(counts, orient="index", columns=["Frekans"])
        .sort_index()
    )
    st.subheader(title)
    st.bar_chart(df)


# -----------------------------
# Streamlit arayüzü
# -----------------------------
st.set_page_config(page_title="Olasılık Oyunları", page_icon="🎲")

st.title("🎲 Olasılık Oyunları ve Zar Simülatörü")
st.write(
    """
Bu uygulama ile yazı–tura ve zar atışlarını simüle ederek
**olasılık** ve **frekans** arasındaki ilişkiyi gözlemleyebilirsin.

- Deneme sayısını arttırdıkça neler oluyor?
- Gerçek hayata benzeyen bir **“hileli zar”** nasıl hissedilir?
"""
)

st.markdown("---")

# Oyun seçimi
game = st.radio(
    "Oyun seç:",
    ["Yazı–Tura", "Zar (6 yüzlü)"],
)

# Deneme sayısı
num_trials = st.slider(
    "Kaç deneme yapmak istersin?",
    min_value=10,
    max_value=10000,
    value=200,
    step=10,
)

# Hileli zar ayarı (yalnızca zar modu için)
cheat_mode = False
six_weight = 1

if game == "Zar (6 yüzlü)":
    st.markdown("### ⚙️ Zar Ayarları")
    cheat_mode = st.checkbox("Hileli zar modu", value=False)
    if cheat_mode:
        six_weight = st.slider(
            "6 gelme ağırlığını seç (diğer yüzler = 1)",
            min_value=1,
            max_value=10,
            value=3,
            step=1,
            help="Değer ne kadar büyükse 6 gelme olasılığı o kadar artar.",
        )

st.markdown("---")

# Simülasyonu başlat
start = st.button("▶️ Simülasyonu Çalıştır")

if start:
    st.markdown("## Sonuçlar")

    # -----------------------------
    # Yazı–Tura
    # -----------------------------
    if game == "Yazı–Tura":
        counts = simulate_coin(num_trials)

        # Teorik olasılık
        theoretical = {"Yazı": num_trials / 2, "Tura": num_trials / 2}

        make_bar_chart_from_counts(counts, "Gerçek Sonuç Frekansları")

        st.write(f"Toplam deneme sayısı: **{num_trials}**")
        st.write("Gerçek frekanslar:", counts)

        # Karşılaştırma tablosu
        comp_df = pd.DataFrame(
            {
                "Gerçek Frekans": counts,
                "Teorik Frekans (adil)": theoretical,
            }
        )
        st.markdown("### Gerçek vs Teorik (Adil Yazı–Tura)")
        st.dataframe(comp_df)

        st.info(
            "Deneme sayısını arttırdıkça, gerçek frekansların "
            "teorik frekanslara yaklaştığını gözlemle."
        )

    # -----------------------------
    # Zar
    # -----------------------------
    else:
        if cheat_mode:
            # Hileli zar: diğer yüzler 1, 6'nın ağırlığı ayarlanabilir
            weights = [1, 1, 1, 1, 1, six_weight]
            counts = simulate_weighted_die(num_trials, weights)

            # Teorik (ağırlıklardan hesaplanan) frekans
            total_w = sum(weights)
            theoretical = {
                face: num_trials * (w / total_w)
                for face, w in zip(range(1, 7), weights)
            }

            st.markdown("### 🎭 Hileli Zar Modu")
            st.write(
                f"1–5 yüzleri için ağırlık = **1**, 6 için ağırlık = **{six_weight}**"
            )
        else:
            # Adil zar
            counts = simulate_fair_die(num_trials)
            theoretical = {face: num_trials / 6 for face in range(1, 7)}

            st.markdown("### 🎯 Adil Zar Modu")

        make_bar_chart_from_counts(counts, "Gerçek Sonuç Frekansları")

        st.write(f"Toplam deneme sayısı: **{num_trials}**")
        st.write("Gerçek frekanslar:", counts)

        # Gerçek vs teorik karşılaştırma
        comp_df = pd.DataFrame(
            {
                "Gerçek Frekans": counts,
                "Teorik Frekans": theoretical,
            }
        ).sort_index()

        st.markdown("### Gerçek vs Teorik Dağılım")
        st.dataframe(comp_df)

        st.info(
            "Deneme sayısını arttırdıkça, adil zar için çubukların "
            "yaklaşık eşitlendiğini; hileli zar için ise 6'nın belirgin "
            "şekilde daha sık geldiğini gözlemle."
        )

else:
    st.info("Simülasyonu görmek için **'▶️ Simülasyonu Çalıştır'** butonuna bas.")


# Küçük pedagojik not (sayfanın altına)
st.markdown("---")
st.caption(
    "Bu uygulama, temel olasılık ve frekans–olasılık ilişkisini "
    "deneysel olarak gözlemlemek için tasarlanmış bir ortaokul/erken lise laboratuvarıdır."
)
