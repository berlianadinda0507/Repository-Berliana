from datetime import date, time

import pandas as pd
import streamlit as st

from logika import muat_data, tambah_reservasi, ubah_status_reservasi

st.set_page_config(
    page_title="Reservasi Ruangan & Proyektor Kampus",
    page_icon="🏫",
    layout="wide",
)

st.title("🏫 Aplikasi Reservasi Ruangan & Peminjaman Proyektor Kampus")
st.caption("Sistem pemesanan ruang kelas dan inventaris proyektor berbasis web dengan deteksi bentrok jadwal otomatis.")

data = muat_data()

tab_ajukan, tab_jadwal, tab_inventaris, tab_admin = st.tabs(
    ["📝 Ajukan Reservasi", "📅 Jadwal Reservasi", "📦 Daftar Fasilitas", "🛠️ Kelola Status"]
)

# --- TAB 1: AJUKAN RESERVASI ---
with tab_ajukan:
    st.subheader("Formulir Peminjaman")
    with st.form("form_reservasi", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nama = st.text_input("Nama Peminjam *")
            nim_nip = st.text_input("NIM / NIP *")
            keperluan = st.text_input("Keperluan / Nama Kegiatan *")
        with col2:
            tgl = st.date_input("Tanggal *", value=date.today(), min_value=date.today())
            c_mulai, c_selesai = st.columns(2)
            with c_mulai:
                jam_mulai = st.time_input("Jam Mulai *", value=time(8, 0))
            with c_selesai:
                jam_selesai = st.time_input("Jam Selesai *", value=time(10, 0))

        st.markdown("---")
        opsi_ruangan = {"-- Tidak pinjam ruangan --": None} | {
            f"{r['kode']} - {r['nama']} ({r['gedung']}, kap. {r['kapasitas']})": r["kode"]
            for r in data["ruangan"]
            if r["status"] == "Tersedia"
        }
        opsi_proyektor = {"-- Tidak pinjam proyektor --": None} | {
            f"{p['kode']} - {p['merk']} ({p['resolusi']})": p["kode"]
            for p in data["proyektor"]
            if p["status"] == "Tersedia"
        }

        c_r, c_p = st.columns(2)
        with c_r:
            pilihan_ruangan = st.selectbox("Pilih Ruangan", list(opsi_ruangan.keys()))
        with c_p:
            pilihan_proyektor = st.selectbox("Pilih Proyektor", list(opsi_proyektor.keys()))

        submit = st.form_submit_button("Ajukan Reservasi", type="primary")
        if submit:
            if not nama.strip() or not nim_nip.strip() or not keperluan.strip():
                st.error("Nama, NIM/NIP, dan Keperluan wajib diisi.")
            else:
                berhasil, pesan = tambah_reservasi(
                    nama_peminjam=nama,
                    nim_nip=nim_nip,
                    keperluan=keperluan,
                    tanggal=tgl.strftime("%Y-%m-%d"),
                    jam_mulai=jam_mulai.strftime("%H:%M"),
                    jam_selesai=jam_selesai.strftime("%H:%M"),
                    kode_ruangan=opsi_ruangan[pilihan_ruangan],
                    kode_proyektor=opsi_proyektor[pilihan_proyektor],
                )
                if berhasil:
                    st.success(pesan)
                else:
                    st.error(pesan)

# --- TAB 2: JADWAL RESERVASI ---
with tab_jadwal:
    st.subheader("Daftar Jadwal Reservasi")
    if data["reservasi"]:
        df = pd.DataFrame(data["reservasi"])
        kolom_tampil = [
            "id_reservasi",
            "tanggal",
            "jam_mulai",
            "jam_selesai",
            "kode_ruangan",
            "kode_proyektor",
            "nama_peminjam",
            "keperluan",
            "status",
        ]
        st.dataframe(df[kolom_tampil].fillna("-"), use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada data reservasi.")

# --- TAB 3: DAFTAR FASILITAS ---
with tab_inventaris:
    col_r, col_p = st.columns(2)
    with col_r:
        st.subheader("Ruangan Kampus")
        st.dataframe(pd.DataFrame(data["ruangan"]), use_container_width=True, hide_index=True)
    with col_p:
        st.subheader("Inventaris Proyektor")
        st.dataframe(pd.DataFrame(data["proyektor"]), use_container_width=True, hide_index=True)

# --- TAB 4: KELOLA STATUS (ADMIN) ---
with tab_admin:
    st.subheader("Ubah Status Reservasi / Pengembalian")
    if data["reservasi"]:
        daftar_id = [r["id_reservasi"] for r in data["reservasi"]]
        id_pilih = st.selectbox("Pilih ID Reservasi", daftar_id)
        status_baru = st.selectbox(
            "Status Baru", ["Disetujui", "Selesai", "Dibatalkan", "Ditolak"]
        )
        if st.button("Simpan Perubahan Status"):
            ok, msg = ubah_status_reservasi(id_pilih, status_baru)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)
    else:
        st.info("Tidak ada reservasi yang dapat dikelola.")
