import os
import re
import base64
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory, send_file, flash
from werkzeug.utils import secure_filename
from PIL import Image, ImageDraw

import database
import pdf_generator

app = Flask(__name__)
app.secret_key = 'jkl-multifinance-secret-key-2026'

# Konfigurasi Upload Folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
DOCUMENTS_FOLDER = os.path.join(UPLOAD_FOLDER, 'documents')
SIGNATURES_FOLDER = os.path.join(UPLOAD_FOLDER, 'signatures')
PDFS_FOLDER = os.path.join(UPLOAD_FOLDER, 'pdfs')

for folder in [UPLOAD_FOLDER, DOCUMENTS_FOLDER, SIGNATURES_FOLDER, PDFS_FOLDER]:
    os.makedirs(folder, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Maksimal 16MB

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Custom Jinja Filter
@app.template_filter('rupiah')
def rupiah_filter(value):
    return pdf_generator.format_rupiah(value)

# Inisialisasi Database dan Dummy Uploads
def create_dummy_sample_files():
    for fn in ['sample_ktp.png', 'sample_kk.png', 'sample_bukti_bayar.png']:
        fp = os.path.join(DOCUMENTS_FOLDER, fn)
        if not os.path.exists(fp):
            img = Image.new('RGB', (450, 280), color='#f1f5f9')
            d = ImageDraw.Draw(img)
            d.rectangle([(10, 10), (440, 270)], outline='#94a3b8', width=2)
            d.text((35, 120), f'DOKUMEN VERIFIKASI DIGITAL: {fn.replace(".png","").upper()}', fill='#1e293b')
            img.save(fp)

    sig_p = os.path.join(SIGNATURES_FOLDER, 'sample_signature.png')
    if not os.path.exists(sig_p):
        img = Image.new('RGBA', (320, 120), color=(255, 255, 255, 0))
        d = ImageDraw.Draw(img)
        d.line([(25, 60), (70, 25), (110, 80), (160, 35), (230, 70), (295, 45)], fill='#0f172a', width=4)
        img.save(sig_p)

with app.app_context():
    create_dummy_sample_files()
    database.init_db()

# -------------------------------------------------------------
# ROUTING HALAMAN UTAMA (VIEWS)
# -------------------------------------------------------------

@app.route('/')
def index():
    """Halaman beranda otomatis redirect ke Modul 1 (Marketing)."""
    return redirect(url_for('dashboard_marketing'))

@app.route('/marketing')
def dashboard_marketing():
    """
    MODUL 1: Dashboard Marketing (Input & Upload Data)
    Menampilkan form e-pengajuan 3 kategori data & daftar pengajuan yang telah diinput.
    """
    pengajuan_list = database.get_all_pengajuan()
    stats = database.get_dashboard_stats()
    next_reg_no = database.generate_next_registration_number()
    return render_template(
        'dashboard_marketing.html',
        pengajuan_list=pengajuan_list,
        stats=stats,
        next_reg_no=next_reg_no,
        active_tab='marketing'
    )

@app.route('/approval')
def approval_atasan():
    """
    MODUL 2: Halaman Atasan Marketing (Digital Approval)
    Menampilkan daftar pengajuan berstatus 'DIAJUKAN' untuk verifikasi dan approval.
    """
    pengajuan_pending = database.get_all_pengajuan(status_filter='DIAJUKAN')
    all_pengajuan = database.get_all_pengajuan()
    stats = database.get_dashboard_stats()
    return render_template(
        'approval_atasan.html',
        pengajuan_pending=pengajuan_pending,
        all_pengajuan=all_pengajuan,
        stats=stats,
        active_tab='approval'
    )

@app.route('/backoffice')
def backoffice():
    """
    MODUL 3: Halaman Admin Backoffice & Finalisasi (Otomatisasi Dokumen)
    Menampilkan daftar pengajuan berstatus 'DISETUJUI' dan 'SELESAI' untuk tanda tangan elektronik,
    generate dokumen PDF Kontrak & PO, serta tombol kirim PO ke Dealer.
    """
    pengajuan_approved = database.get_all_pengajuan(status_filter='DISETUJUI')
    pengajuan_completed = database.get_all_pengajuan(status_filter='SELESAI')
    stats = database.get_dashboard_stats()
    return render_template(
        'backoffice.html',
        pengajuan_approved=pengajuan_approved,
        pengajuan_completed=pengajuan_completed,
        stats=stats,
        active_tab='backoffice'
    )

# -------------------------------------------------------------
# RESTFUL API ENDPOINTS
# -------------------------------------------------------------

@app.route('/api/pengajuan', methods=['POST'])
def api_submit_pengajuan():
    """
    Endpoint POST untuk menyimpan data pengajuan kredit 3 kategori beserta berkas upload dokumen ke SQLite.
    """
    try:
        # Generate nomor registrasi baru
        nomor_pengajuan = database.generate_next_registration_number()
        
        # 1. Data Konsumen
        nama_lengkap = request.form.get('nama_lengkap', '').strip()
        nik = request.form.get('nik', '').strip()
        no_telepon = request.form.get('no_telepon', '').strip()
        email = request.form.get('email', '').strip()
        alamat = request.form.get('alamat', '').strip()
        pekerjaan = request.form.get('pekerjaan', '').strip()
        penghasilan_bulanan = float(request.form.get('penghasilan_bulanan', 0) or 0)
        
        # 2. Data Kendaraan
        merk_kendaraan = request.form.get('merk_kendaraan', '').strip()
        tipe_kendaraan = request.form.get('tipe_kendaraan', '').strip()
        tahun_kendaraan = int(request.form.get('tahun_kendaraan', 2026) or 2026)
        warna_kendaraan = request.form.get('warna_kendaraan', '').strip()
        kondisi_kendaraan = request.form.get('kondisi_kendaraan', 'Baru').strip()
        harga_kendaraan = float(request.form.get('harga_kendaraan', 0) or 0)
        nama_dealer = request.form.get('nama_dealer', '').strip()
        
        # 3. Data Pinjaman
        uang_muka = float(request.form.get('uang_muka', 0) or 0)
        pokok_hutang = float(request.form.get('pokok_hutang', 0) or 0)
        tenor_bulan = int(request.form.get('tenor_bulan', 36) or 36)
        bunga_tahunan = float(request.form.get('bunga_tahunan', 8.5) or 8.5)
        angsuran_per_bulan = float(request.form.get('angsuran_per_bulan', 0) or 0)
        asuransi = request.form.get('asuransi', 'All Risk').strip()
        
        # Validasi field esensial
        if not nama_lengkap or not nik or not merk_kendaraan or harga_kendaraan <= 0:
            return jsonify({'success': False, 'message': 'Mohon lengkapi data wajib pemohon dan kendaraan.'}), 400
            
        # Hitung ulang pokok hutang & angsuran jika tidak terisi
        if pokok_hutang <= 0:
            pokok_hutang = max(0, harga_kendaraan - uang_muka)
        if angsuran_per_bulan <= 0 and tenor_bulan > 0:
            total_bunga = pokok_hutang * (bunga_tahunan / 100) * (tenor_bulan / 12)
            total_kewajiban = pokok_hutang + total_bunga
            angsuran_per_bulan = round(total_kewajiban / tenor_bulan)
            
        # Simpan Berkas Dokumen Upload (KTP, KK, Bukti Bayar)
        saved_files = {'file_ktp': None, 'file_kk': None, 'file_bukti_bayar': None}
        for field_name in ['file_ktp', 'file_kk', 'file_bukti_bayar']:
            if field_name in request.files:
                file = request.files[field_name]
                if file and file.filename != '' and allowed_file(file.filename):
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    unique_name = f"{field_name}_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}.{ext}"
                    save_path = os.path.join(DOCUMENTS_FOLDER, unique_name)
                    file.save(save_path)
                    saved_files[field_name] = unique_name
                    
        # Simpan ke Database SQLite
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO pengajuan_kredit (
                nomor_pengajuan,
                nama_lengkap, nik, no_telepon, email, alamat, pekerjaan, penghasilan_bulanan,
                merk_kendaraan, tipe_kendaraan, tahun_kendaraan, warna_kendaraan, kondisi_kendaraan, harga_kendaraan, nama_dealer,
                uang_muka, pokok_hutang, tenor_bulan, bunga_tahunan, angsuran_per_bulan, asuransi,
                file_ktp, file_kk, file_bukti_bayar,
                status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'DIAJUKAN')
        ''', (
            nomor_pengajuan,
            nama_lengkap, nik, no_telepon, email, alamat, pekerjaan, penghasilan_bulanan,
            merk_kendaraan, tipe_kendaraan, tahun_kendaraan, warna_kendaraan, kondisi_kendaraan, harga_kendaraan, nama_dealer,
            uang_muka, pokok_hutang, tenor_bulan, bunga_tahunan, angsuran_per_bulan, asuransi,
            saved_files['file_ktp'], saved_files['file_kk'], saved_files['file_bukti_bayar']
        ))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'Pengajuan kredit {nomor_pengajuan} berhasil disubmit ke sistem!',
            'data': {
                'id': new_id,
                'nomor_pengajuan': nomor_pengajuan,
                'nama_lengkap': nama_lengkap,
                'angsuran_per_bulan': angsuran_per_bulan
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Gagal memproses data: {str(e)}'}), 500

@app.route('/api/pengajuan/<int:app_id>', methods=['GET'])
def api_get_pengajuan_detail(app_id):
    """Mengambil rincian data pengajuan spesifik dalam format JSON untuk modal review."""
    item = database.get_pengajuan_by_id(app_id)
    if not item:
        return jsonify({'success': False, 'message': 'Data pengajuan tidak ditemukan'}), 404
    return jsonify({'success': True, 'data': item})

@app.route('/api/pengajuan/<int:app_id>/approve', methods=['POST'])
def api_approve_pengajuan(app_id):
    """
    MODUL 2: Endpoint API untuk Atasan Marketing menyetujui pengajuan kredit.
    Mengubah status menjadi 'DISETUJUI' dan meng-generate nomor Kontrak & PO secara otomatis.
    """
    req_json = request.get_json() or {}
    catatan = req_json.get('catatan', 'Pengajuan disetujui oleh Atasan Marketing.')
    approver = req_json.get('approver_name', 'Bambang Sudibyo (Credit Manager)')
    
    item = database.get_pengajuan_by_id(app_id)
    if not item:
        return jsonify({'success': False, 'message': 'Pengajuan tidak ditemukan'}), 404
        
    database.update_status_approval(app_id, 'DISETUJUI', catatan, approver)
    updated_item = database.get_pengajuan_by_id(app_id)
    
    return jsonify({
        'success': True,
        'message': f'Pengajuan {updated_item["nomor_pengajuan"]} berhasil DISETUJUI!',
        'nomor_kontrak': updated_item['nomor_kontrak'],
        'nomor_po': updated_item['nomor_po']
    })

@app.route('/api/pengajuan/<int:app_id>/reject', methods=['POST'])
def api_reject_pengajuan(app_id):
    """
    MODUL 2: Endpoint API untuk Atasan Marketing menolak pengajuan kredit.
    """
    req_json = request.get_json() or {}
    catatan = req_json.get('catatan', 'Pengajuan tidak memenuhi kriteria kredit / dokumen tidak sesuai.')
    approver = req_json.get('approver_name', 'Bambang Sudibyo (Credit Manager)')
    
    item = database.get_pengajuan_by_id(app_id)
    if not item:
        return jsonify({'success': False, 'message': 'Pengajuan tidak ditemukan'}), 404
        
    database.update_status_approval(app_id, 'DITOLAK', catatan, approver)
    return jsonify({
        'success': True,
        'message': f'Pengajuan {item["nomor_pengajuan"]} telah DITOLAK dengan catatan tersimpan.'
    })

@app.route('/api/pengajuan/<int:app_id>/signature', methods=['POST'])
def api_save_signature(app_id):
    """
    MODUL 3: Menerima gambar e-Signature (Base64 Data URL) dari Canvas HTML5,
    menyimpannya sebagai file PNG transparan dan mencatatnya ke database.
    """
    req_json = request.get_json() or {}
    signature_data = req_json.get('signature_base64', '')
    
    if not signature_data:
        return jsonify({'success': False, 'message': 'Data tanda tangan tidak valid / kosong'}), 400
        
    try:
        # Ekstrak data base64
        if ',' in signature_data:
            header, encoded = signature_data.split(',', 1)
        else:
            encoded = signature_data
            
        decoded_bytes = base64.b64decode(encoded)
        filename = f"sig_{app_id}_{uuid.uuid4().hex[:6]}.png"
        filepath = os.path.join(SIGNATURES_FOLDER, filename)
        
        with open(filepath, 'wb') as f:
            f.write(decoded_bytes)
            
        database.update_signature(app_id, filename)
        
        # Otomatis generate ulang dokumen PDF Kontrak dengan tanda tangan yang baru
        item = database.get_pengajuan_by_id(app_id)
        kontrak_fn = f"kontrak_{item['nomor_pengajuan'].replace('-', '_')}.pdf"
        po_fn = f"po_{item['nomor_pengajuan'].replace('-', '_')}.pdf"
        
        kontrak_path = os.path.join(PDFS_FOLDER, kontrak_fn)
        po_path = os.path.join(PDFS_FOLDER, po_fn)
        
        pdf_generator.generate_kontrak_pdf(item, kontrak_path, signature_path=filepath)
        pdf_generator.generate_po_pdf(item, po_path)
        
        database.update_generated_pdfs(app_id, kontrak_fn, po_fn)
        
        return jsonify({
            'success': True,
            'message': 'Tanda Tangan Elektronik berhasil disimpan dan disematkan ke Dokumen Kontrak PDF!',
            'signature_image': filename,
            'file_kontrak_pdf': kontrak_fn,
            'file_po_pdf': po_fn
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Gagal memproses tanda tangan: {str(e)}'}), 500

@app.route('/api/pengajuan/<int:app_id>/generate-pdf', methods=['POST', 'GET'])
def api_generate_pdf(app_id):
    """
    MODUL 3: Endpoint untuk men-generate file PDF Kontrak dan PO menggunakan ReportLab.
    """
    item = database.get_pengajuan_by_id(app_id)
    if not item:
        return jsonify({'success': False, 'message': 'Data tidak ditemukan'}), 404
        
    kontrak_fn = f"kontrak_{item['nomor_pengajuan'].replace('-', '_')}.pdf"
    po_fn = f"po_{item['nomor_pengajuan'].replace('-', '_')}.pdf"
    
    kontrak_path = os.path.join(PDFS_FOLDER, kontrak_fn)
    po_path = os.path.join(PDFS_FOLDER, po_fn)
    
    sig_path = None
    if item.get('signature_image'):
        possible_sig = os.path.join(SIGNATURES_FOLDER, item['signature_image'])
        if os.path.exists(possible_sig):
            sig_path = possible_sig
            
    pdf_generator.generate_kontrak_pdf(item, kontrak_path, signature_path=sig_path)
    pdf_generator.generate_po_pdf(item, po_path)
    
    database.update_generated_pdfs(app_id, kontrak_fn, po_fn)
    
    return jsonify({
        'success': True,
        'message': 'Dokumen Kontrak & PO PDF berhasil dibuat secara otomatis!',
        'file_kontrak_pdf': kontrak_fn,
        'file_po_pdf': po_fn
    })

@app.route('/api/pengajuan/<int:app_id>/download/<doc_type>')
def api_download_pdf(app_id, doc_type):
    """Mengunduh file PDF Kontrak atau PO yang telah di-generate."""
    item = database.get_pengajuan_by_id(app_id)
    if not item:
        return "Pengajuan tidak ditemukan", 404
        
    # Pastikan nomor kontrak & po tersedia
    if not item.get('nomor_kontrak'):
        item['nomor_kontrak'] = database.generate_contract_number(app_id)
    if not item.get('nomor_po'):
        item['nomor_po'] = database.generate_po_number(app_id)
        
    sig_path = None
    if item.get('signature_image'):
        possible_sig = os.path.join(SIGNATURES_FOLDER, item['signature_image'])
        if os.path.exists(possible_sig):
            sig_path = possible_sig

    if doc_type == 'kontrak':
        fn = f"Kontrak_Pembiayaan_{item['nomor_pengajuan']}.pdf"
        target_path = os.path.join(PDFS_FOLDER, fn)
        pdf_generator.generate_kontrak_pdf(item, target_path, signature_path=sig_path)
        return send_file(target_path, as_attachment=True, download_name=fn)
    elif doc_type == 'po':
        fn = f"Purchase_Order_Dealer_{item['nomor_pengajuan']}.pdf"
        target_path = os.path.join(PDFS_FOLDER, fn)
        pdf_generator.generate_po_pdf(item, target_path)
        return send_file(target_path, as_attachment=True, download_name=fn)
    else:
        return "Tipe dokumen tidak valid", 400

@app.route('/api/pengajuan/<int:app_id>/kirim-po', methods=['POST'])
def api_kirim_po(app_id):
    """
    MODUL 3: Simulasi pengiriman PO digital ke Dealer dan mengubah status menjadi 'SELESAI'.
    """
    item = database.get_pengajuan_by_id(app_id)
    if not item:
        return jsonify({'success': False, 'message': 'Data tidak ditemukan'}), 404
        
    if item['status'] == 'SELESAI':
        return jsonify({'success': True, 'message': 'PO sudah terkirim sebelumnya.'})
        
    database.mark_po_sent_and_completed(app_id)
    
    return jsonify({
        'success': True,
        'message': f'Purchase Order {item.get("nomor_po", "PO")} berhasil dikirimkan secara elektronik ke Dealer "{item["nama_dealer"]}". Status pengajuan kini SELESAI!',
        'status': 'SELESAI',
        'dealer': item['nama_dealer']
    })

# -------------------------------------------------------------
# STATIC FILE SERVING
# -------------------------------------------------------------

@app.route('/uploads/<folder>/<filename>')
def serve_uploaded_file(folder, filename):
    safe_folder = os.path.join(UPLOAD_FOLDER, secure_filename(folder))
    return send_from_directory(safe_folder, filename)

if __name__ == '__main__':
    print("================================================================")
    print(" SISTEM DIGITALISASI PENGAJUAN KREDIT PT. JKL")
    print(" Server berjalan pada http://127.0.0.1:5000")
    print("================================================================")
    app.run(host='127.0.0.1', port=5000, debug=True)
