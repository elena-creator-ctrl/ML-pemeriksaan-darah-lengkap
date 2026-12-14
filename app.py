
import streamlit as st
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.tree import DecisionTreeClassifier

# ==========================================
# 1. KONFIGURASI APLIKASI
# ==========================================

st.set_page_config(
    page_title="Verifikasi Hematologi Lengkap",
    page_icon="🩸",
    layout="wide"
)

DATA_PATH = Path(__file__).parent / "diagnosed_cbc_data_v4.csv"

LABEL_COL = "Diagnosis"

FEATURES = [
    "WBC", "LYMp", "NEUTp", "LYMn", "NEUTn",
    "RBC", "HGB", "HCT", "MCV", "MCH",
    "MCHC", "PLT", "PDW", "PCT"
]

# ==========================================
# 2. LOAD DATASET DAN TRAINING MODEL
# ==========================================

@st.cache_resource
def load_model():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            "Dataset diagnosed_cbc_data_v4.csv tidak ditemukan."
        )

    df = pd.read_csv(DATA_PATH)

    required = FEATURES + [LABEL_COL]

    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Kolom tidak ditemukan: {missing}")

    df = df[required].copy()

    for col in FEATURES:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.drop_duplicates()
    df = df.dropna(subset=[LABEL_COL])

    # Mengikuti konfigurasi training sebelumnya
    counts = df[LABEL_COL].value_counts()
    valid_classes = counts[counts >= 6].index
    df = df[df[LABEL_COL].isin(valid_classes)].copy()

    X = df[FEATURES]
    y = df[LABEL_COL].astype(str)

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", DecisionTreeClassifier(
            max_depth=4,
            class_weight="balanced",
            random_state=42
        ))
    ])

    model.fit(X, y)

    return model, df


try:
    model, df = load_model()

except Exception as error:
    st.error(f"Gagal memuat model: {error}")
    st.stop()


# ==========================================
# 3. HEADER
# ==========================================

st.title("🩸 Verifikasi Hematologi Lengkap")

st.markdown("""
Sistem pendukung pemeriksaan darah lengkap berbasis
Machine Learning menggunakan algoritma **Decision Tree**.

Masukkan hasil pemeriksaan CBC untuk memperoleh
saran klasifikasi dari model.
""")

st.info("""
Aplikasi ini merupakan prototipe akademik.
Hasil prediksi bukan diagnosis medis dan harus
diverifikasi oleh tenaga kesehatan.
""")


# ==========================================
# 4. INFORMASI DATASET
# ==========================================

col1, col2, col3 = st.columns(3)

col1.metric("Jumlah Data", f"{len(df):,}")
col2.metric("Parameter CBC", len(FEATURES))
col3.metric("Jumlah Kelas", df[LABEL_COL].nunique())

st.divider()


# ==========================================
# 5. INPUT PEMERIKSAAN CBC
# ==========================================

st.header("1. Input Hasil Pemeriksaan CBC")

st.caption(
    "Masukkan nilai berdasarkan hasil laboratorium. "
    "Gunakan satuan yang sama dengan dataset pelatihan."
)

defaults = df[FEATURES].median()

with st.form("cbc_form"):

    st.subheader("Parameter Pemeriksaan Darah")

    input_values = {}

    col1, col2 = st.columns(2)

    for index, feature in enumerate(FEATURES):

        target_col = col1 if index < 7 else col2

        with target_col:

            value = st.number_input(
                feature,
                min_value=0.0,
                value=float(defaults[feature]),
                format="%.3f"
            )

            input_values[feature] = value

    submitted = st.form_submit_button(
        "🔍 Analisis Hasil CBC",
        use_container_width=True
    )


# ==========================================
# 6. SIMPAN HASIL PREDIKSI
# ==========================================

if submitted:

    input_df = pd.DataFrame(
        [input_values],
        columns=FEATURES
    )

    prediction = model.predict(input_df)[0]

    st.session_state["prediction"] = prediction
    st.session_state["input_values"] = input_values
    st.session_state["has_prediction"] = True


# ==========================================
# 7. TAMPILKAN HASIL PREDIKSI
# ==========================================

if st.session_state.get("has_prediction", False):

    prediction = st.session_state["prediction"]
    input_values = st.session_state["input_values"]

    input_df = pd.DataFrame(
        [input_values],
        columns=FEATURES
    )

    st.divider()

    st.header("2. Hasil Klasifikasi Model")

    st.success(
        f"Saran klasifikasi model: {prediction}"
    )

    st.warning(
        "Hasil ini merupakan prediksi algoritma berdasarkan "
        "dataset, bukan diagnosis pasien."
    )


    # ======================================
    # 8. DECISION PATH
    # ======================================

    st.subheader("Jalur Keputusan Decision Tree")

    tree_model = model.named_steps["model"]

    transformed = model.named_steps["imputer"].transform(
        input_df
    )

    node_indicator = tree_model.decision_path(transformed)
    leaf_id = tree_model.apply(transformed)[0]

    tree = tree_model.tree_

    node_ids = node_indicator.indices[
        node_indicator.indptr[0]:
        node_indicator.indptr[1]
    ]

    for node_id in node_ids:

        if node_id == leaf_id:
            break

        feature_index = tree.feature[node_id]
        threshold = tree.threshold[node_id]

        feature_name = FEATURES[feature_index]
        actual_value = input_values[feature_name]

        if actual_value <= threshold:
            operator = "≤"
            result = "Ya"
        else:
            operator = ">"
            result = "Tidak"

        st.write(
            f"- **{feature_name}** = {actual_value:.3f} "
            f"{operator} {threshold:.3f} → {result}"
        )

    st.write(f"**Node akhir:** {leaf_id}")


    # ======================================
    # 9. VERIFIKASI DOKTER
    # ======================================

    st.divider()

    st.header("3. Verifikasi Dokter")

    st.write(
        "Dokter dapat meninjau hasil prediksi dan "
        "memberikan keputusan verifikasi."
    )

    with st.form("doctor_verification"):

        verification = st.radio(
            "Status verifikasi:",
            [
                "Menunggu verifikasi",
                "Setuju dengan hasil model",
                "Koreksi hasil model",
                "Perlu pemeriksaan ulang"
            ]
        )

        doctor_notes = st.text_area(
            "Catatan dokter:",
            placeholder="Masukkan catatan evaluasi..."
        )

        verified = st.form_submit_button(
            "Simpan Verifikasi"
        )

    if verified:

        st.session_state["verification"] = verification
        st.session_state["doctor_notes"] = doctor_notes

        st.success(
            "Verifikasi tersimpan dalam sesi aplikasi."
        )


    # ======================================
    # 10. RINGKASAN PEMERIKSAAN
    # ======================================

    st.divider()

    st.header("4. Ringkasan Pemeriksaan")

    summary = [
        "VERIFIKASI HEMATOLOGI LENGKAP",
        "",
        "HASIL INPUT CBC:"
    ]

    for feature, value in input_values.items():

        summary.append(
            f"{feature}: {value}"
        )

    summary.extend([
        "",
        f"Saran klasifikasi model: {prediction}",
        "",
        "STATUS VERIFIKASI:",
        st.session_state.get(
            "verification",
            "Menunggu verifikasi"
        ),
        "",
        "CATATAN DOKTER:",
        st.session_state.get("doctor_notes", ""),
        "",
        "Hasil model bukan diagnosis medis."
    ])

    report = "\n".join(summary)

    st.download_button(
        "📄 Unduh Ringkasan Pemeriksaan",
        data=report,
        file_name="ringkasan_pemeriksaan_cbc.txt",
        mime="text/plain"
    )


# ==========================================
# 11. DISTRIBUSI KELAS DATASET
# ==========================================

st.divider()

st.header("5. Distribusi Kelas Dataset")

distribution = (
    df[LABEL_COL]
    .value_counts()
    .sort_values(ascending=True)
)

st.bar_chart(distribution)

with st.expander("Lihat tabel distribusi kelas"):

    st.dataframe(
        distribution.rename(
            "Jumlah Data"
        ).to_frame(),
        use_container_width=True
    )


# ==========================================
# 12. INFORMASI MODEL
# ==========================================

st.divider()

st.header("6. Informasi Model")

st.write("**Algoritma:** Decision Tree Classifier")
st.write("**Max Depth:** 4")
st.write("**Class Weight:** Balanced")
st.write("**Random State:** 42")
st.write("**Imputasi:** Median")
st.write("**Jumlah Fitur:** 14")

st.caption("""
Model dilatih ulang dari dataset saat aplikasi pertama
kali dijalankan. Skor evaluasi notebook tidak otomatis
menjadi ukuran akurasi klinis aplikasi.
""")

st.warning("""
Dataset sumber memiliki keterbatasan kualitas dan label.
Model belum divalidasi secara eksternal menggunakan
data pasien rumah sakit.
""")

st.caption(
    "Proyek akademik | Machine Learning untuk Data Medis"
)
