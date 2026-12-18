import json
import os
import uuid
from dataclasses import asdict
from typing import Optional

from fasilitas import Proyektor, Reservasi, Ruangan

DATA_FILE = "data_reservasi.json"

def _data_awal() -> dict:
    ruangan = [
        Ruangan("R-101", "Ruang Kuliah 101", "Gedung A", 40, ["AC", "Whiteboard", "Sound System"]),
        Ruangan("R-102", "Ruang Kuliah 102", "Gedung A", 45, ["AC", "Whiteboard"]),
        Ruangan("LAB-1", "Laboratorium Komputer 1", "Gedung B", 30, ["AC", "30 PC", "Smart TV"]),
        Ruangan("AULA", "Aula Serbaguna", "Gedung Rektorat", 150, ["AC", "Panggung", "Sound System"]),
    ]
    proyektor = [
        Proyektor("PRJ-01", "Epson EB-X500", "XGA (1024x768)", "Baik"),
        Proyektor("PRJ-02", "BenQ MX560", "XGA (1024x768)", "Baik"),
        Proyektor("PRJ-03", "InFocus IN114xv", "XGA (1024x768)", "Baik"),
        Proyektor("PRJ-04", "Epson EB-FH52", "Full HD (1920x1080)", "Baik"),
    ]
    return {
        "ruangan": [asdict(r) for r in ruangan],
        "proyektor": [asdict(p) for p in proyektor],
        "reservasi": [],
    }


def muat_data() -> dict:
    if not os.path.exists(DATA_FILE):
        data = _data_awal()
        simpan_data(data)
        return data
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def simpan_data(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _waktu_ke_menit(jam: str) -> int:
    h, m = map(int, jam.split(":"))
    return h * 60 + m


def cek_bentrok(
    daftar_reservasi: list[dict],
    tanggal: str,
    jam_mulai: str,
    jam_selesai: str,
    kode_ruangan: Optional[str] = None,
    kode_proyektor: Optional[str] = None,
) -> tuple[bool, str]:
    mulai_baru = _waktu_ke_menit(jam_mulai)
    selesai_baru = _waktu_ke_menit(jam_selesai)

    if selesai_baru <= mulai_baru:
        return True, "Jam selesai harus lebih besar dari jam mulai."

    for r in daftar_reservasi:
        if r["status"] in ("Ditolak", "Dibatalkan", "Selesai"):
            continue
        if r["tanggal"] != tanggal:
            continue

        mulai_lama = _waktu_ke_menit(r["jam_mulai"])
        selesai_lama = _waktu_ke_menit(r["jam_selesai"])

        # Cek irisan waktu (overlap)
        if mulai_baru < selesai_lama and selesai_baru > mulai_lama:
            if kode_ruangan and r.get("kode_ruangan") == kode_ruangan:
                return (
                    True,
                    f"Ruangan {kode_ruangan} sudah dipesan pada {r['jam_mulai']}–{r['jam_selesai']} oleh {r['nama_peminjam']}.",
                )
            if kode_proyektor and r.get("kode_proyektor") == kode_proyektor:
                return (
                    True,
                    f"Proyektor {kode_proyektor} sudah dipinjam pada {r['jam_mulai']}–{r['jam_selesai']} oleh {r['nama_peminjam']}.",
                )

    return False, "Jadwal tersedia."

def tambah_reservasi(
    nama_peminjam: str,
    nim_nip: str,
    keperluan: str,
    tanggal: str,
    jam_mulai: str,
    jam_selesai: str,
    kode_ruangan: Optional[str],
    kode_proyektor: Optional[str],
) -> tuple[bool, str]:
    if not kode_ruangan and not kode_proyektor:
        return False, "Pilih minimal satu ruangan atau satu proyektor."

    data = muat_data()
    bentrok, pesan = cek_bentrok(
        data["reservasi"],
        tanggal,
        jam_mulai,
        jam_selesai,
        kode_ruangan,
        kode_proyektor,
    )
    if bentrok:
        return False, pesan

    reservasi_baru = Reservasi(
        id_reservasi=f"RSV-{uuid.uuid4().hex[:6].upper()}",
        nama_peminjam=nama_peminjam.strip(),
        nim_nip=nim_nip.strip(),
        keperluan=keperluan.strip(),
        tanggal=tanggal,
        jam_mulai=jam_mulai,
        jam_selesai=jam_selesai,
        kode_ruangan=kode_ruangan,
        kode_proyektor=kode_proyektor,
    )
    data["reservasi"].append(asdict(reservasi_baru))
    simpan_data(data)
    return True, f"Reservasi berhasil dibuat dengan ID: {reservasi_baru.id_reservasi}"

def ubah_status_reservasi(id_reservasi: str, status_baru: str) -> tuple[bool, str]:
    data = muat_data()
    for r in data["reservasi"]:
        if r["id_reservasi"] == id_reservasi:
            r["status"] = status_baru
            simpan_data(data)
            return True, f"Status reservasi {id_reservasi} diubah menjadi {status_baru}."
    return False, "ID reservasi tidak ditemukan."
