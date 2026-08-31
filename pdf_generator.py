import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, KeepTogether, HRFlowable
)
from reportlab.lib.units import cm, mm

def format_rupiah(amount):
    """Format angka ke format mata uang Rupiah."""
    try:
        val = float(amount)
        return f"Rp {val:,.0f}".replace(',', '.')
    except (ValueError, TypeError):
        return "Rp 0"

def generate_kontrak_pdf(data, output_path, signature_path=None):
    """
    Menghasilkan Dokumen Surat Perjanjian Pembiayaan Konsumen (Kontrak Kredit PT. JKL)
    dalam format PDF menggunakan ReportLab.
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        alignment=1, # Center
        textColor=colors.HexColor('#0f172a')
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        alignment=1,
        textColor=colors.HexColor('#0284c7')
    )
    
    company_style = ParagraphStyle(
        'CompanyHead',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        alignment=1,
        textColor=colors.HexColor('#1e3a8a')
    )
    
    company_sub = ParagraphStyle(
        'CompanySub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        alignment=1,
        textColor=colors.HexColor('#64748b')
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1e3a8a'),
        spaceAfter=4
    )
    
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#1e293b')
    )
    
    body_bold = ParagraphStyle(
        'BodyDarkBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#1e293b')
    )

    clause_style = ParagraphStyle(
        'ClauseText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        alignment=4, # Justify
        textColor=colors.HexColor('#334155')
    )

    elements = []
    
    # 1. Header Perusahaan
    elements.append(Paragraph("PT. JKL MULTIFINANCE INDONESIA", company_style))
    elements.append(Paragraph("Kantor Pusat: Gedung JKL Tower Lt. 12-15, Jl. Jend. Sudirman Kav. 50, Jakarta 12190", company_sub))
    elements.append(Paragraph("Izin Usaha OJK No: KEP-482/KM.10/2018 | Telp: (021) 555-8888 | www.jklfinance.co.id", company_sub))
    elements.append(Spacer(1, 4*mm))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1e3a8a'), spaceAfter=4*mm))
    
    # 2. Judul Dokumen & Nomor Kontrak
    elements.append(Paragraph("SURAT PERJANJIAN PEMBIAYAAN KONSUMEN", title_style))
    nomor_kontrak = data.get('nomor_kontrak') or f"KTR/JKL/2026/08/{int(data.get('id', 1)):04d}"
    elements.append(Paragraph(f"NOMOR KONTRAK: {nomor_kontrak}", subtitle_style))
    elements.append(Spacer(1, 4*mm))
    
    # Tanggal dibuat
    tgl_approval = data.get('tanggal_approval') or datetime.now().strftime('%Y-%m-%d')
    try:
        tgl_parsed = datetime.strptime(str(tgl_approval)[:10], '%Y-%m-%d').strftime('%d %B %Y')
    except Exception:
        tgl_parsed = datetime.now().strftime('%d %B %Y')
        
    intro_text = (
        f"Pada hari ini, tanggal <b>{tgl_parsed}</b>, telah disepakati dan ditandatangani Perjanjian Pembiayaan Konsumen "
        f"oleh dan antara pihak-pihak di bawah ini:"
    )
    elements.append(Paragraph(intro_text, body_style))
    elements.append(Spacer(1, 3*mm))
    
    # 3. Identitas Para Pihak
    elements.append(Paragraph("I. PARA PIHAK", section_style))
    pihak_data = [
        [
            Paragraph("<b>1. PIHAK PERTAMA (KREDITUR)</b>", body_bold),
            Paragraph("<b>PT. JKL MULTIFINANCE INDONESIA</b>, berkedudukan di Jakarta, bertindak sebagai Pemberi Fasilitas Pembiayaan.", body_style)
        ],
        [
            Paragraph("<b>2. PIHAK KEDUA (DEBITUR)</b>", body_bold),
            Paragraph(f"<b>{data.get('nama_lengkap', '-')}</b><br/>"
                      f"NIK: {data.get('nik', '-')}<br/>"
                      f"No. Telp / HP: {data.get('no_telepon', '-')}<br/>"
                      f"Email: {data.get('email', '-')}<br/>"
                      f"Pekerjaan: {data.get('pekerjaan', '-')}<br/>"
                      f"Alamat: {data.get('alamat', '-')}", body_style)
        ]
    ]
    t_pihak = Table(pihak_data, colWidths=[5.5*cm, 12*cm])
    t_pihak.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(t_pihak)
    elements.append(Spacer(1, 3.5*mm))
    
    # 4. Objek Pembiayaan & Fasilitas Kredit
    elements.append(Paragraph("II. RINCIAN OBJEK KENDARAAN & FASILITAS PEMBIAYAAN", section_style))
    
    kendaraan_table_data = [
        [Paragraph("<b>Merk / Tipe Unit</b>", body_style), Paragraph(f"{data.get('merk_kendaraan')} - {data.get('tipe_kendaraan')}", body_bold),
         Paragraph("<b>Harga OTR Unit</b>", body_style), Paragraph(format_rupiah(data.get('harga_kendaraan')), body_bold)],
        [Paragraph("<b>Tahun & Warna</b>", body_style), Paragraph(f"Tahun {data.get('tahun_kendaraan')} / {data.get('warna_kendaraan', '-')}", body_style),
         Paragraph("<b>Uang Muka (DP)</b>", body_style), Paragraph(format_rupiah(data.get('uang_muka')), body_style)],
        [Paragraph("<b>Kondisi Kendaraan</b>", body_style), Paragraph(f"{data.get('kondisi_kendaraan', 'Baru')}", body_style),
         Paragraph("<b>Pokok Pembiayaan</b>", body_style), Paragraph(format_rupiah(data.get('pokok_hutang')), body_bold)],
        [Paragraph("<b>Dealer Penyedia</b>", body_style), Paragraph(f"{data.get('nama_dealer', '-')}", body_style),
         Paragraph("<b>Tenor & Suku Bunga</b>", body_style), Paragraph(f"{data.get('tenor_bulan')} Bulan ({data.get('bunga_tahunan')}% flat/th)", body_style)],
        [Paragraph("<b>Jenis Asuransi</b>", body_style), Paragraph(f"{data.get('asuransi', 'All Risk')}", body_style),
         Paragraph("<b>Angsuran per Bulan</b>", body_style), Paragraph(f"<font color='#0284c7'><b>{format_rupiah(data.get('angsuran_per_bulan'))}</b></font>", body_bold)],
    ]
    
    t_kendaraan = Table(kendaraan_table_data, colWidths=[4.2*cm, 4.8*cm, 4*cm, 4.5*cm])
    t_kendaraan.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    elements.append(t_kendaraan)
    elements.append(Spacer(1, 3.5*mm))
    
    # 5. Klausul & Ketentuan Pokok
    elements.append(Paragraph("III. KETENTUAN DAN KESEPAKATAN POKOK", section_style))
    klausul_text = (
        "1. Debitur menyatakan telah menerima fasilitas pembiayaan secara sah dan berjanji akan membayar angsuran "
        "secara tepat waktu setiap tanggal jatuh tempo yang ditetapkan oleh PT. JKL Multifinance Indonesia.<br/>"
        "2. Kendaraan yang dibiayai diagunkan secara Fidusia kepada PT. JKL Multifinance Indonesia sampai seluruh "
        "kewajiban pembiayaan dilunasi sepenuhnya oleh Debitur.<br/>"
        "3. Keterlambatan pembayaran angsuran akan dikenakan denda sesuai dengan ketentuan operasional yang berlaku.<br/>"
        "4. Perjanjian ini dibuat dalam bentuk elektronik dan sah mengikat para pihak sesuai UU ITE yang berlaku di Indonesia."
    )
    elements.append(Paragraph(klausul_text, clause_style))
    elements.append(Spacer(1, 4*mm))
    
    # 6. Tanda Tangan Para Pihak (Termasuk e-Signature)
    elements.append(Paragraph("IV. PENGESAHAN & TANDA TANGAN ELEKTRONIK", section_style))
    
    # Tanda tangan Kreditur (PT. JKL)
    ttd_kreditur_p = [
        Paragraph("<b>Pihak Pertama (Kreditur)</b><br/>PT. JKL MULTIFINANCE INDONESIA", ParagraphStyle('CenterBold', parent=body_bold, alignment=1)),
        Spacer(1, 2*mm),
        Paragraph("<font color='#0284c7'><b>[ DIGITAL SIGNED & VERIFIED ]</b><br/><i>Otorisasi Sistem Kredit JKL</i></font>", ParagraphStyle('SignStamp', parent=body_style, alignment=1, fontSize=8)),
        Spacer(1, 6*mm),
        Paragraph(f"<b>{data.get('approver_name', 'Bambang Sudibyo')}</b><br/>Credit Operations Manager", ParagraphStyle('SignName', parent=body_style, alignment=1))
    ]
    
    # Tanda tangan Debitur (Konsumen)
    ttd_debitur_p = [
        Paragraph("<b>Pihak Kedua (Debitur)</b><br/>Konsumen Pemohon Fasilitas", ParagraphStyle('CenterBold', parent=body_bold, alignment=1)),
        Spacer(1, 2*mm)
    ]
    
    # Periksa apakah ada file e-signature
    if signature_path and os.path.exists(signature_path):
        try:
            img = RLImage(signature_path, width=4.5*cm, height=1.6*cm)
            ttd_debitur_p.append(img)
            ttd_debitur_p.append(Spacer(1, 1*mm))
            ttd_debitur_p.append(Paragraph(f"<font color='#16a34a' size=7><i>Tercatat digital: {data.get('signature_timestamp', str(datetime.now())[:19])}</i></font>", ParagraphStyle('SignTime', parent=body_style, alignment=1)))
        except Exception:
            ttd_debitur_p.append(Paragraph("<font color='#64748b'><i>(Tanda Tangan Elektronik Tersimpan)</i></font>", ParagraphStyle('SignFallback', parent=body_style, alignment=1)))
            ttd_debitur_p.append(Spacer(1, 12*mm))
    else:
        ttd_debitur_p.append(Paragraph("<font color='#94a3b8'><i>(Tanda Tangan Elektronik Diperlukan)</i></font>", ParagraphStyle('SignEmpty', parent=body_style, alignment=1)))
        ttd_debitur_p.append(Spacer(1, 14*mm))
        
    ttd_debitur_p.append(Paragraph(f"<b>{data.get('nama_lengkap', 'Konsumen')}</b><br/>Debitur Pemohon", ParagraphStyle('SignName', parent=body_style, alignment=1)))
    
    t_ttd = Table([[ttd_kreditur_p, ttd_debitur_p]], colWidths=[8.5*cm, 9*cm])
    t_ttd.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BACKGROUND', (0,0), (0,0), colors.HexColor('#f8fafc')),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor('#ffffff')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    
    elements.append(KeepTogether(t_ttd))
    
    doc.build(elements)
    return output_path

def generate_po_pdf(data, output_path):
    """
    Menghasilkan Dokumen Purchase Order (PO) Resmi dari PT. JKL Multifinance ke Dealer.
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm
    )
    
    styles = getSampleStyleSheet()
    
    company_style = ParagraphStyle(
        'CompanyHead',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        alignment=1,
        textColor=colors.HexColor('#1e3a8a')
    )
    company_sub = ParagraphStyle(
        'CompanySub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        alignment=1,
        textColor=colors.HexColor('#64748b')
    )
    po_title = ParagraphStyle(
        'POTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        alignment=1,
        textColor=colors.HexColor('#0f172a')
    )
    po_subtitle = ParagraphStyle(
        'POSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        alignment=1,
        textColor=colors.HexColor('#0284c7')
    )
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1e3a8a'),
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#1e293b')
    )
    body_bold = ParagraphStyle(
        'BodyDarkBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#1e293b')
    )

    elements = []
    
    # 1. Header Perusahaan
    elements.append(Paragraph("PT. JKL MULTIFINANCE INDONESIA", company_style))
    elements.append(Paragraph("Kantor Pusat: Gedung JKL Tower Lt. 12-15, Jl. Jend. Sudirman Kav. 50, Jakarta 12190", company_sub))
    elements.append(Paragraph("Departemen Pembiayaan Kendaraan Bermotor | procurement@jklfinance.co.id", company_sub))
    elements.append(Spacer(1, 4*mm))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1e3a8a'), spaceAfter=4*mm))
    
    # 2. Judul PO
    elements.append(Paragraph("PURCHASE ORDER (PO) PENERBITAN KENDARAAN", po_title))
    nomor_po = data.get('nomor_po') or f"PO/JKL/2026/08/{int(data.get('id', 1)):04d}"
    elements.append(Paragraph(f"NOMOR SURAT PESANAN: {nomor_po}", po_subtitle))
    elements.append(Spacer(1, 4*mm))
    
    tgl_po = data.get('tanggal_approval') or datetime.now().strftime('%Y-%m-%d')
    try:
        tgl_parsed = datetime.strptime(str(tgl_po)[:10], '%Y-%m-%d').strftime('%d %B %Y')
    except Exception:
        tgl_parsed = datetime.now().strftime('%d %B %Y')

    # 3. Tujuan Dealer
    dealer_info = [
        [Paragraph("<b>Kepada Yth. Rekanan Dealer:</b>", body_bold), Paragraph(f"<b>Tanggal PO:</b> {tgl_parsed}", body_style)],
        [Paragraph(f"<b>{data.get('nama_dealer', '-')}</b><br/>Divisi Penjualan & Penyerahan Unit Kendaraan", body_style),
         Paragraph(f"<b>No. Referensi Pengajuan:</b> {data.get('nomor_pengajuan', '-')}<br/><b>No. Kontrak:</b> {data.get('nomor_kontrak', '-')}", body_style)]
    ]
    t_dealer = Table(dealer_info, colWidths=[10*cm, 7.5*cm])
    t_dealer.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f1f5f9')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(t_dealer)
    elements.append(Spacer(1, 4*mm))
    
    elements.append(Paragraph("Dengan hormat,<br/>Berdasarkan hasil analisa dan persetujuan aplikasi pembiayaan konsumen, dengan ini PT. JKL Multifinance Indonesia menerbitkan Purchase Order (PO) untuk pengadaan dan penyerahan 1 (satu) unit kendaraan bermotor dengan spesifikasi sebagai berikut:", body_style))
    elements.append(Spacer(1, 3*mm))
    
    # 4. Rincian Unit Kendaraan
    elements.append(Paragraph("I. SPESIFIKASI UNIT & DATA KONSUMEN", section_style))
    unit_table = [
        [Paragraph("<b>Nama Pemesan / Debitur</b>", body_style), Paragraph(f"<b>{data.get('nama_lengkap', '-')}</b> (NIK: {data.get('nik', '-')})", body_style)],
        [Paragraph("<b>Alamat Pengiriman Unit</b>", body_style), Paragraph(f"{data.get('alamat', '-')}<br/>Telp: {data.get('no_telepon', '-')}", body_style)],
        [Paragraph("<b>Merk / Model / Tipe</b>", body_style), Paragraph(f"<b>{data.get('merk_kendaraan', '-')} {data.get('tipe_kendaraan', '-')}</b>", body_bold)],
        [Paragraph("<b>Tahun Pembuatan & Warna</b>", body_style), Paragraph(f"Tahun {data.get('tahun_kendaraan', '-')} | Warna: {data.get('warna_kendaraan', '-')}", body_style)],
        [Paragraph("<b>Kondisi Unit</b>", body_style), Paragraph(f"{data.get('kondisi_kendaraan', 'Baru')}", body_style)],
    ]
    t_unit = Table(unit_table, colWidths=[5.5*cm, 12*cm])
    t_unit.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(t_unit)
    elements.append(Spacer(1, 4*mm))
    
    # 5. Rincian Finansial & Pencairan Dana Dealer
    elements.append(Paragraph("II. RINCIAN HARGA & PELUNASAN KEPADA DEALER", section_style))
    harga_otr = float(data.get('harga_kendaraan', 0))
    dp_konsumen = float(data.get('uang_muka', 0))
    pencairan_jkl = float(data.get('pokok_hutang', 0))
    
    keuangan_table = [
        [Paragraph("<b>Deskripsi Pembayaran</b>", body_bold), Paragraph("<b>Nominal (IDR)</b>", body_bold), Paragraph("<b>Keterangan</b>", body_bold)],
        [Paragraph("1. Total Harga OTR Kendaraan", body_style), Paragraph(format_rupiah(harga_otr), body_bold), Paragraph("Sesuai price list resmi dealer", body_style)],
        [Paragraph("2. Uang Muka (DP) oleh Konsumen", body_style), Paragraph(format_rupiah(dp_konsumen), body_style), Paragraph("Diterima langsung oleh Dealer / Bukti terlampir", body_style)],
        [Paragraph("3. <b>Dana Pencairan PT. JKL Multifinance</b>", body_bold), Paragraph(f"<font color='#0284c7'><b>{format_rupiah(pencairan_jkl)}</b></font>", body_bold), Paragraph("Ditransfer ke Rekening Dealer setelah Berita Acara Serah Terima (BAST)", body_bold)],
    ]
    t_keu = Table(keuangan_table, colWidths=[6.5*cm, 4*cm, 7*cm])
    t_keu.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
        ('BACKGROUND', (0,3), (-1,3), colors.HexColor('#eff6ff')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(t_keu)
    elements.append(Spacer(1, 4*mm))
    
    # 6. Syarat Penyerahan Unit & Dokumen
    elements.append(Paragraph("III. KETENTUAN PENYERAHAN UNIT (DELIVERY ORDER)", section_style))
    syarat_text = (
        "1. Dealer diperkenankan menyerahkan unit kendaraan kepada Konsumen setelah menerima PO resmi ini.<br/>"
        "2. Dealer wajib menerbitkan Berita Acara Serah Terima Kendaraan (BASTK) yang ditandatangani oleh Konsumen.<br/>"
        "3. Pencairan dana pembiayaan (Poin 3) akan ditransfer ke rekening Dealer paling lambat 1x24 jam kerja setelah salinan BASTK, Faktur, dan Gesekan No. Rangka/Mesin diterima oleh Divisi Backoffice PT. JKL Multifinance.<br/>"
        "4. BPKB asli unit wajib diserahkan langsung oleh Dealer kepada PT. JKL Multifinance setelah selesai penerbitan oleh Kepolisian RI."
    )
    elements.append(Paragraph(syarat_text, ParagraphStyle('POClause', parent=body_style, fontSize=7.8, leading=11)))
    elements.append(Spacer(1, 5*mm))
    
    # 7. Otorisasi PT. JKL Finance
    ttd_po = [
        [
            Paragraph("Diterima & Dikonfirmasi oleh Rekanan Dealer:<br/><br/><br/><br/>( __________________________ )<br/>Cap & Tanda Tangan Dealer", ParagraphStyle('SignDealer', parent=body_style, alignment=1)),
            Paragraph(f"Diterbitkan oleh:<br/><b>PT. JKL MULTIFINANCE INDONESIA</b><br/><br/>"
                      f"<font color='#0284c7'><b>[ DIGITAL AUTHORIZED PO ]</b></font><br/><br/>"
                      f"<b>{data.get('approver_name', 'Bambang Sudibyo')}</b><br/>Head of Auto Financing Operations", ParagraphStyle('SignJKL', parent=body_style, alignment=1))
        ]
    ]
    t_ttd_po = Table(ttd_po, colWidths=[8.5*cm, 9*cm])
    t_ttd_po.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(KeepTogether(t_ttd_po))
    
    doc.build(elements)
    return output_path
