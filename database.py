import sqlite3
import os
from datetime import datetime

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kredit_jkl.db')

def get_db_connection():
    """Membuka koneksi ke SQLite database dengan row_factory dictionary-like."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Inisialisasi tabel SQLite dan seed data awal jika masih kosong."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pengajuan_kredit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nomor_pengajuan TEXT UNIQUE NOT NULL,
        
        -- 1. Data Konsumen
        nama_lengkap TEXT NOT NULL,
        nik TEXT NOT NULL,
        no_telepon TEXT NOT NULL,
        email TEXT NOT NULL,
        alamat TEXT NOT NULL,
        pekerjaan TEXT NOT NULL,
        penghasilan_bulanan REAL NOT NULL,
        
        -- 2. Data Kendaraan
        merk_kendaraan TEXT NOT NULL,
        tipe_kendaraan TEXT NOT NULL,
        tahun_kendaraan INTEGER NOT NULL,
        warna_kendaraan TEXT,
        kondisi_kendaraan TEXT NOT NULL, -- 'Baru' / 'Bekas'
        harga_kendaraan REAL NOT NULL,
        nama_dealer TEXT NOT NULL,
        
        -- 3. Data Pinjaman
        uang_muka REAL NOT NULL,
        pokok_hutang REAL NOT NULL,
        tenor_bulan INTEGER NOT NULL, -- 12, 24, 36, 48, 60
        bunga_tahunan REAL NOT NULL,
        angsuran_per_bulan REAL NOT NULL,
        asuransi TEXT NOT NULL, -- 'All Risk', 'TLO', 'Kombinasi'
        
        -- Dokumen Digital
        file_ktp TEXT,
        file_kk TEXT,
        file_bukti_bayar TEXT,
        
        -- Status & Workflow Approval
        status TEXT NOT NULL DEFAULT 'DIAJUKAN', -- 'DIAJUKAN', 'DISETUJUI', 'DITOLAK', 'SELESAI'
        catatan_approval TEXT,
        tanggal_pengajuan TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        tanggal_approval TIMESTAMP,
        approver_name TEXT,
        
        -- Backoffice & Finalisasi Dokumen
        signature_image TEXT, -- Path ke file tanda tangan PNG
        signature_timestamp TIMESTAMP,
        nomor_kontrak TEXT,
        nomor_po TEXT,
        file_kontrak_pdf TEXT,
        file_po_pdf TEXT,
        tanggal_selesai TIMESTAMP
    )
    ''')
    conn.commit()

    # Seed data demo jika belum ada data sama sekali
    cursor.execute('SELECT COUNT(*) as count FROM pengajuan_kredit')
    count = cursor.fetchone()['count']
    if count == 0:
        seed_sample_data(cursor)
        conn.commit()
        
    conn.close()

def seed_sample_data(cursor):
    """Memasukkan beberapa data contoh untuk kemudahan evaluasi prototype."""
    sample_data = [
        (
            'REG-20260830-0001',
            'Budi Santoso, S.Kom', '3171012345670001', '081234567890', 'budi.santoso@email.com',
            'Jl. Sudirman No. 45, Jakarta Selatan', 'Software Engineer', 18500000.0,
            'Honda', 'HR-V 1.5 SE CVT', 2026, 'Meteoroid Gray Metallic', 'Baru', 385000000.0, 'Honda Jakarta Center',
            77000000.0, 308000000.0, 36, 8.5, 10741111.0, 'All Risk',
            'sample_ktp.png', 'sample_kk.png', 'sample_bukti_bayar.png',
            'DIAJUKAN', None, '2026-08-30 09:15:00', None, None,
            None, None, None, None, None, None, None
        ),
        (
            'REG-20260830-0002',
            'Siti Rahmawati', '3273024567890002', '085712349999', 'siti.rahmawati@email.com',
            'Jl. Dago Asri No. 12, Bandung', 'Dosen Universitas', 14000000.0,
            'Toyota', 'Yaris Cross 1.5 S HV GR', 2026, 'Attitude Black Mica', 'Baru', 440000000.0, 'Auto2000 Pasteur Bandung',
            110000000.0, 330000000.0, 48, 8.5, 9212500.0, 'All Risk',
            'sample_ktp.png', 'sample_kk.png', 'sample_bukti_bayar.png',
            'DISETUJUI', 'Dokumen lengkap, verifikasi penghasilan aman dan BI Checking kol-1 lancar.', '2026-08-30 11:30:00', '2026-08-30 14:00:00', 'Bambang Sudibyo (Credit Manager)',
            None, None, 'KTR/JKL/2026/08/0002', 'PO/JKL/2026/08/0002', None, None, None
        ),
        (
            'REG-20260829-0003',
            'Ahmad Fauzi', '3174037890120003', '081898765432', 'ahmad.fauzi@email.com',
            'Jl. Kebon Jeruk Indah No. 8, Jakarta Barat', 'Wiraswasta Kuliner', 25000000.0,
            'Mitsubishi', 'Xforce Ultimate CVT', 2025, 'Energetic Yellow', 'Bekas', 350000000.0, 'Bintang Motor Kebon Jeruk',
            105000000.0, 245000000.0, 24, 9.0, 12045833.0, 'Kombinasi',
            'sample_ktp.png', 'sample_kk.png', 'sample_bukti_bayar.png',
            'SELESAI', 'Disetujui dengan DP 30%.', '2026-08-29 10:00:00', '2026-08-29 13:45:00', 'Bambang Sudibyo (Credit Manager)',
            'sample_signature.png', '2026-08-29 16:00:00', 'KTR/JKL/2026/08/0003', 'PO/JKL/2026/08/0003', 'kontrak_0003.pdf', 'po_0003.pdf', '2026-08-29 16:30:00'
        )
    ]
    
    cursor.executemany('''
    INSERT INTO pengajuan_kredit (
        nomor_pengajuan,
        nama_lengkap, nik, no_telepon, email, alamat, pekerjaan, penghasilan_bulanan,
        merk_kendaraan, tipe_kendaraan, tahun_kendaraan, warna_kendaraan, kondisi_kendaraan, harga_kendaraan, nama_dealer,
        uang_muka, pokok_hutang, tenor_bulan, bunga_tahunan, angsuran_per_bulan, asuransi,
        file_ktp, file_kk, file_bukti_bayar,
        status, catatan_approval, tanggal_pengajuan, tanggal_approval, approver_name,
        signature_image, signature_timestamp, nomor_kontrak, nomor_po, file_kontrak_pdf, file_po_pdf, tanggal_selesai
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', sample_data)

def generate_next_registration_number():
    """Menghasilkan nomor registrasi pengajuan baru dengan format REG-YYYYMMDD-XXXX."""
    conn = get_db_connection()
    cursor = conn.cursor()
    today_str = datetime.now().strftime('%Y%m%d')
    prefix = f"REG-{today_str}-"
    
    cursor.execute("SELECT nomor_pengajuan FROM pengajuan_kredit WHERE nomor_pengajuan LIKE ? ORDER BY id DESC LIMIT 1", (prefix + '%',))
    last_row = cursor.fetchone()
    conn.close()
    
    if last_row:
        last_num = int(last_row['nomor_pengajuan'].split('-')[-1])
        next_num = last_num + 1
    else:
        next_num = 1
        
    return f"REG-{today_str}-{next_num:04d}"

def generate_contract_number(app_id):
    today = datetime.now()
    return f"KTR/JKL/{today.year}/{today.strftime('%m')}/{int(app_id):04d}"

def generate_po_number(app_id):
    today = datetime.now()
    return f"PO/JKL/{today.year}/{today.strftime('%m')}/{int(app_id):04d}"

def get_all_pengajuan(status_filter=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if status_filter:
        cursor.execute("SELECT * FROM pengajuan_kredit WHERE status = ? ORDER BY id DESC", (status_filter,))
    else:
        cursor.execute("SELECT * FROM pengajuan_kredit ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_pengajuan_by_id(app_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pengajuan_kredit WHERE id = ?", (app_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as total FROM pengajuan_kredit")
    total = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as pending FROM pengajuan_kredit WHERE status = 'DIAJUKAN'")
    pending = cursor.fetchone()['pending']
    
    cursor.execute("SELECT COUNT(*) as approved FROM pengajuan_kredit WHERE status = 'DISETUJUI'")
    approved = cursor.fetchone()['approved']
    
    cursor.execute("SELECT COUNT(*) as completed FROM pengajuan_kredit WHERE status = 'SELESAI'")
    completed = cursor.fetchone()['completed']

    cursor.execute("SELECT COUNT(*) as rejected FROM pengajuan_kredit WHERE status = 'DITOLAK'")
    rejected = cursor.fetchone()['rejected']
    
    conn.close()
    return {
        'total': total,
        'pending': pending,
        'approved': approved,
        'completed': completed,
        'rejected': rejected
    }

def update_status_approval(app_id, status, catatan, approver_name="Bambang Sudibyo (Credit Manager)"):
    conn = get_db_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    nomor_kontrak = None
    nomor_po = None
    if status == 'DISETUJUI':
        nomor_kontrak = generate_contract_number(app_id)
        nomor_po = generate_po_number(app_id)
        cursor.execute('''
            UPDATE pengajuan_kredit
            SET status = ?, catatan_approval = ?, tanggal_approval = ?, approver_name = ?,
                nomor_kontrak = ?, nomor_po = ?
            WHERE id = ?
        ''', (status, catatan, now_str, approver_name, nomor_kontrak, nomor_po, app_id))
    else:
        cursor.execute('''
            UPDATE pengajuan_kredit
            SET status = ?, catatan_approval = ?, tanggal_approval = ?, approver_name = ?
            WHERE id = ?
        ''', (status, catatan, now_str, approver_name, app_id))
        
    conn.commit()
    conn.close()
    return True

def update_signature(app_id, signature_filename):
    conn = get_db_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        UPDATE pengajuan_kredit
        SET signature_image = ?, signature_timestamp = ?
        WHERE id = ?
    ''', (signature_filename, now_str, app_id))
    conn.commit()
    conn.close()
    return True

def update_generated_pdfs(app_id, kontrak_filename, po_filename):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE pengajuan_kredit
        SET file_kontrak_pdf = ?, file_po_pdf = ?
        WHERE id = ?
    ''', (kontrak_filename, po_filename, app_id))
    conn.commit()
    conn.close()
    return True

def mark_po_sent_and_completed(app_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        UPDATE pengajuan_kredit
        SET status = 'SELESAI', tanggal_selesai = ?
        WHERE id = ?
    ''', (now_str, app_id))
    conn.commit()
    conn.close()
    return True
