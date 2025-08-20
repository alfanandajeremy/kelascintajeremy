# app.py
import io
from datetime import date
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

# ----------------------------
# App Config
# ----------------------------
st.set_page_config(
    page_title="Mentor Relasi: Psikologi & Teologi Kristen",
    page_icon="❤️",
    layout="wide"
)

# ----------------------------
# Utilities
# ----------------------------
def radar_chart(scores_dict):
    categories = list(scores_dict.keys())
    values = list(scores_dict.values())
    # Radar needs closed loop
    categories_loop = categories + [categories[0]]
    values_loop = values + [values[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_loop,
        theta=categories_loop,
        fill='toself',
        name='Skor Domain'
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0,5])
        ),
        showlegend=False,
        margin=dict(l=10, r=10, t=30, b=10),
        height=520
    )
    return fig

def bar_chart(scores_dict):
    fig = go.Figure()
    fig.add_trace(go.Bar(x=list(scores_dict.keys()), y=list(scores_dict.values())))
    fig.update_layout(
        yaxis=dict(range=[0,5], title="Skor (0–5)"),
        xaxis=dict(title="Domain"),
        margin=dict(l=10, r=10, t=30, b=80),
        height=420
    )
    return fig

def classify(score):
    if score >= 4.2:
        return "Kekuatan"
    if score >= 3.2:
        return "Cukup Baik"
    if score >= 2.4:
        return "Perlu Perhatian"
    return "Prioritas Utama"

def make_recommendations(scores, context, faith_focus):
    recs = []
    # Psikologi – generik dan spesifik domain
    if scores["Komunikasi"] < 3.2:
        recs.append("Komunikasi: Terapkan *active listening* 10–10–10 (bergantian berbicara 10 menit, pasang telinga 10 menit, lalu ringkas 10 menit).")
    if scores["Resolusi Konflik"] < 3.2:
        recs.append("Konflik: Gunakan model **GROW** (Goal, Reality, Options, Way forward) untuk membahas isu tanpa saling menyalahkan.")
    if scores["Kepercayaan & Komitmen"] < 3.2:
        recs.append("Trust: Buat *accountability check-in* mingguan (15 menit) untuk transparansi rencana, keuangan, dan media sosial.")
    if scores["Keintiman Emosional & Spiritualitas"] < 3.2:
        recs.append("Kedekatan: Jadwalkan *emotional check-in* harian (skala 1–10 perasaan utama + satu kebutuhan).")
    if scores["Batasan & Nilai"] < 3.2:
        recs.append("Boundaries: Tuliskan *relationship agreement* 1 halaman: nilai inti, batasan fisik/digital, waktu pribadi, dan konsekuensi yang disepakati.")
    if scores["Keuangan & Perencanaan"] < 3.2:
        recs.append("Keuangan: Terapkan rapat anggaran 30 menit per minggu (pendapatan, pengeluaran, tabungan, keputusan > nominal tertentu butuh persetujuan berdua).")
    if scores["Keluarga & Komunitas"] < 3.2:
        recs.append("Relasi sosial: Atur ekspektasi dengan keluarga besar; putuskan isu privat mana yang hanya dibahas berdua.")
    if scores["Kesehatan Pribadi"] < 3.2:
        recs.append("Wellbeing: Minimal 150 menit olahraga/minggu + tidur 7–9 jam; ingat pasangan yang sehat lahir dari individu yang sehat.")

    # Konteks Pacaran vs Menikah
    if context == "Pacaran":
        recs.append("Pacaran: Bahas peta 3–5 tahun ke depan (lokasi tinggal, pekerjaan, kesiapan menikah, anak) untuk menyamakan arah.")
        recs.append("Pacaran: Uji kompatibilitas lewat proyek kecil bersama (misal rencana liburan hemat) untuk melihat gaya kolaborasi.")
    else:
        recs.append("Menikah: Terapkan *State of the Union* mingguan (Gottman-style): apresiasi, isu kecil, rencana kencan, dan doa bersama.")
        recs.append("Menikah: Pisahkan agenda operasional (logistik rumah tangga) dari agenda emosional (kedekatan & apresiasi).")

    # Rekomendasi Teologis (Kristen)
    if faith_focus:
        # Ayat rujukan non-denominasi; gunakan sebagai inspirasi, bukan pengganti konseling profesional
        if scores["Komunikasi"] < 3.2 or scores["Resolusi Konflik"] < 3.2:
            recs.append("Teologi: Ingat Efesus 4:29—gunakan kata-kata yang membangun; latih 'perlambat sebelum membalas'.")
        if scores["Kepercayaan & Komitmen"] < 3.2:
            recs.append("Teologi: Renungkan 1 Korintus 13:4–7 tentang kasih yang sabar dan setia; buat doa komitmen mingguan.")
        if scores["Keintiman Emosional & Spiritualitas"] < 3.2:
            recs.append("Teologi: Jadwalkan doa/renungan 2–3×/minggu (Mazmur/ Injil) dan saling berbagi satu hal yang Tuhan ajarkan.")
        if scores["Batasan & Nilai"] < 3.2:
            recs.append("Teologi: Refleksikan Roma 12:2—tetap teguh pada nilai yang memperbarui pikiran; setujui batasan yang kudus dan realistis.")
        # Dorongan umum
        recs.append("Teologi: Terapkan \"3A\" setiap hari: Apresiasi, Afeksi, dan Ayat (satu kalimat syukur, satu sentuhan hangat, satu ayat penguatan).")

    # Sorot kekuatan
    strengths = [k for k, v in scores.items() if v >= 4.2]
    if strengths:
        recs.insert(0, f"Kekuatan kalian: {', '.join(strengths)}. Rayakan dengan *ritual of connection* mingguan (kencan sederhana 60–90 menit).")

    # Penutup keselamatan
    recs.append("Catatan: Aplikasi ini bukan pengganti bantuan profesional. Bila ada kekerasan/ancaman, carilah bantuan darurat dan konselor/perempuan/pendeta tepercaya.")
    return recs

def build_markdown_report(partner_a, partner_b, context, duration, scores, notes, recs):
    df = pd.DataFrame({
        "Domain": list(scores.keys()),
        "Skor (0–5)": [round(v,2) for v in scores.values()],
        "Klasifikasi": [classify(v) for v in scores.values()]
    })
    mean_score = round(np.mean(list(scores.values())), 2)

    md = []
    md.append(f"# Laporan Mentor Relasi\n")
    md.append(f"**Tanggal:** {date.today().isoformat()}")
    md.append(f"**Konteks:** {context}")
    md.append(f"**Nama:** {partner_a} & {partner_b}")
    if duration:
        md.append(f"**Durasi hubungan/pernikahan:** {duration}")
    md.append(f"\n## Ringkasan Skor\n")
    md.append(df.to_markdown(index=False))
    md.append(f"\n**Rata-rata keseluruhan:** {mean_score}/5\n")

    md.append("## Rekomendasi Utama")
    for r in recs:
        md.append(f"- {r}")

    if notes.strip():
        md.append("\n## Catatan Pribadi Pengguna")
        md.append(notes)

    md.append("\n> Disclaimer: Hasil bersifat edukatif, bukan diagnosis. Konsultasikan dengan profesional jika diperlukan.")
    return "\n".join(md)

# ----------------------------
# Sidebar – Info Dasar
# ----------------------------
with st.sidebar:
    st.title("Mentor Relasi ❤️")
    context = st.radio("Konteks hubungan", ["Pacaran", "Menikah"])
    partner_a = st.text_input("Nama Pasangan A", value="A")
    partner_b = st.text_input("Nama Pasangan B", value="B")
    duration = st.text_input("Durasi (mis. 8 bulan / 5 tahun)", value="")
    faith_focus = st.toggle("Tampilkan saran berbasis teologi Kristen", value=True)
    st.markdown("---")
    st.caption("Privasi: Jawaban Anda hanya diproses di perangkat saat ini saat sesi berjalan.")

# ----------------------------
# Pertanyaan Penilaian
# ----------------------------
st.markdown("## Penilaian Domain Hubungan")
st.write("Beri nilai 0–5 (0 = sangat buruk/tidak setuju, 5 = sangat baik/sangat setuju).")

QUESTIONS = {
    "Komunikasi": [
        "Kami saling mendengar tanpa menginterupsi.",
        "Kami mengekspresikan kebutuhan dengan jelas.",
        "Kami merasa aman membahas topik sulit."
    ],
    "Resolusi Konflik": [
        "Kami menyelesaikan konflik tanpa hinaan/serangan pribadi.",
        "Kami mampu *cooling down* saat emosi tinggi.",
        "Kami menyepakati solusi yang adil bagi keduanya."
    ],
    "Kepercayaan & Komitmen": [
        "Kami saling jujur dan transparan.",
        "Kami menepati janji kecil maupun besar.",
        "Kami memprioritaskan hubungan di atas godaan eksternal."
    ],
    "Keintiman Emosional & Spiritualitas": [
        "Kami memahami perasaan satu sama lain.",
        "Kami memiliki waktu berkualitas rutin.",
        "Kami bertumbuh dalam iman/tujuan hidup bersama."
    ],
    "Batasan & Nilai": [
        "Kami memiliki batasan sehat (fisik/digital/emosional).",
        "Kami menghormati nilai dan integritas masing-masing.",
        "Kami mampu berkata 'tidak' demi kebaikan bersama."
    ],
    "Keuangan & Perencanaan": [
        "Kami terbuka soal uang dan anggaran.",
        "Kami punya tujuan finansial yang selaras.",
        "Kami mengambil keputusan keuangan secara kolaboratif."
    ],
    "Keluarga & Komunitas": [
        "Kami mengelola pengaruh keluarga/teman dengan bijak.",
        "Kami menjaga privasi hubungan dari campur tangan berlebih.",
        "Kami saling mendukung pelayanan/komunitas."
    ],
    "Kesehatan Pribadi": [
        "Kami menjaga pola hidup sehat (tidur/olahraga).",
        "Kami punya ruang hobi & pertumbuhan pribadi.",
        "Kami mampu mengelola stres tanpa melampiaskan pada pasangan."
    ],
}

cols = st.columns(2)
all_scores = {}
with cols[0]:
    left_domains = list(QUESTIONS.keys())[:4]
    for d in left_domains:
        with st.expander(d, expanded=False):
            vals = []
            for q in QUESTIONS[d]:
                vals.append(st.slider(q, 0.0, 5.0, 3.0, 0.5, key=f"{d}-{q}"))
            all_scores[d] = float(np.mean(vals))

with cols[1]:
    right_domains = list(QUESTIONS.keys())[4:]
    for d in right_domains:
        with st.expander(d, expanded=False):
            vals = []
            for q in QUESTIONS[d]:
                vals.append(st.slider(q, 0.0, 5.0, 3.0, 0.5, key=f"{d}-{q}"))
            all_scores[d] = float(np.mean(vals))

st.markdown("---")

# ----------------------------
# Hasil & Visualisasi
# ----------------------------
st.subheader("Hasil Penilaian")
mean_overall = round(np.mean(list(all_scores.values())), 2)
st.metric("Rata-rata keseluruhan", f"{mean_overall}/5")

tabs = st.tabs(["Diagram Radar", "Bar Chart", "Detail Domain", "Rekomendasi & Laporan"])

with tabs[0]:
    st.plotly_chart(radar_chart(all_scores), use_container_width=True)
with tabs[1]:
    st.plotly_chart(bar_chart(all_scores), use_container_width=True)
with tabs[2]:
    df_detail = pd.DataFrame({
        "Domain": list(all_scores.keys()),
        "Skor": [round(v,2) for v in all_scores.values()],
        "Klasifikasi": [classify(v) for v in all_scores.values()]
    }).sort_values(by="Skor", ascending=True, ignore_index=True)
    st.dataframe(df_detail, use_container_width=True, height=330)

with tabs[3]:
    st.markdown("### Rekomendasi yang Disesuaikan")
    user_notes = st.text_area("Catatan/isu spesifik yang ingin dicatat (opsional)", height=100)
    recs = make_recommendations(all_scores, context, faith_focus)

    # Kelompokkan rekomendasi: prioritas lebih dulu
    order = ["Prioritas Utama", "Perlu Perhatian", "Cukup Baik", "Kekuatan"]
    grouped = {k: [] for k in order}
    for domain, score in all_scores.items():
        grouped[classify(score)].append((domain, score))

    # Tampilkan prioritas
    for bucket in order:
        items = grouped[bucket]
        if not items:
            continue
        st.markdown(f"**{bucket}:** " + ", ".join([f"{d} ({round(s,2)})" for d, s in items]))

    st.markdown("---")
    for r in recs:
        st.markdown(f"- {r}")

    # Buat laporan untuk diunduh
    report_md = build_markdown_report(
        partner_a=partner_a,
        partner_b=partner_b,
        context=context,
        duration=duration,
        scores=all_scores,
        notes=user_notes,
        recs=recs
    )
    buf = io.BytesIO(report_md.encode("utf-8"))
    st.download_button(
        label="⬇️ Unduh Laporan (Markdown)",
        data=buf,
        file_name="laporan_mentor_relasi.md",
        mime="text/markdown"
    )

# ----------------------------
# Edukasi Singkat
# ----------------------------
with st.expander("Edukasi Singkat: Cara Memakai Hasil", expanded=False):
    st.markdown("""
- Pilih **1–2 domain** dengan skor terendah sebagai fokus 2 minggu ke depan.
- Pasang **ritual harian** 10–15 menit untuk komunikasi/periksa emosi.
- Lakukan **review mingguan**: apa yang berhasil, apa yang perlu diubah.
- Untuk isu berat (trauma, KDRT, adiksi), **hubungi profesional** dan pemimpin rohani tepercaya.
""")
