# UtangApp

Aplikasi desktop ringan untuk mencatat utang dan piutang. Dibuat dengan Python standard library (`tkinter` + SQLite), jadi runtime aplikasinya tidak butuh framework UI besar.

## Fitur

- Catat utang dan piutang.
- Simpan nama, jumlah, tanggal jatuh tempo, status, dan catatan.
- Ringkasan total utang, total piutang, catatan belum lunas, dan jatuh tempo.
- Cari dan filter berdasarkan tipe atau status.
- Tandai lunas / belum lunas.
- Dark mode.
- Jam dan tanggal live format 24 jam untuk Bangkok/Jakarta (UTC+7).
- Export data ke CSV.
- Database lokal di `%LOCALAPPDATA%\UtangApp\utang.db`.

## Menjalankan dari source

Install Python 3.11 atau lebih baru, lalu jalankan:

```powershell
python main.py
```

Jika Windows belum mengenali `python`, install Python dari:

https://www.python.org/downloads/windows/

Pastikan opsi `Add python.exe to PATH` aktif saat instalasi.

## Membuat file `.exe`

Jalankan PowerShell dari folder proyek:

```powershell
.\build_exe.ps1
```

Hasil build ada di:

```text
dist\UtangApp.exe
```

Untuk membuat shortcut di Desktop dan Start Menu setelah `.exe` dibuat:

```powershell
.\install_windows_shortcut.ps1
```

Untuk mode folder aplikasi, gunakan:

```powershell
.\build_exe.ps1 -OneDir
```

## Catatan teknis

- UI memakai `tkinter` supaya ringan dan kompatibel dengan Windows.
- Data tersimpan di SQLite, bukan file spreadsheet.
- Perhitungan "hari ini" memakai waktu Bangkok/Jakarta (UTC+7).
- PyInstaller hanya dibutuhkan saat membuat `.exe`, bukan saat menjalankan source.
