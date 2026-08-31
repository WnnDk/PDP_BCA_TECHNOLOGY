

let currentActiveAppId = null;
let currentActiveRegNo = null;

function formatRupiah(amount) {
    return 'Rp ' + Math.round(amount).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}


async function openDetailModal(appId) {
    const modal = document.getElementById('modal-detail');
    const content = document.getElementById('modal-content');
    const title = document.getElementById('modal-title');
    const btnGroup = document.getElementById('modal-btn-group');

    modal.classList.remove('hidden');
    content.innerHTML = `
        <div class="text-center py-10 text-slate-400">
            <i class="fa-solid fa-spinner fa-spin text-3xl mb-3 text-brand-600"></i>
            <p class="font-medium text-slate-600">Mengambil data lengkap dari database SQLite...</p>
        </div>
    `;

    try {
        const response = await fetch(`/api/pengajuan/${appId}`);
        const result = await response.json();

        if (!response.ok || !result.success) {
            content.innerHTML = `<div class="p-4 bg-rose-50 text-rose-700 rounded-xl">Gagal memuat data: ${result.message}</div>`;
            return;
        }

        const data = result.data;
        title.innerHTML = `Verifikasi Pengajuan: <span class="text-sky-300 font-mono">${data.nomor_pengajuan}</span>`;

 
        content.innerHTML = `
            <div class="space-y-5">

                <!-- 1. Data Konsumen -->
                <div class="bg-slate-50 p-4 rounded-xl border border-slate-200">
                    <h4 class="font-bold text-slate-900 text-xs uppercase tracking-wider mb-3 flex items-center gap-1.5 text-brand-800">
                        <i class="fa-solid fa-user-check text-brand-600"></i> I. Data Calon Debitur
                    </h4>
                    <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
                        <div><span class="text-slate-400 block text-[10px]">Nama Lengkap:</span><b class="text-slate-800">${data.nama_lengkap}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">NIK KTP:</span><b class="text-slate-800 font-mono">${data.nik}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">No. Telepon / WA:</span><b class="text-slate-800">${data.no_telepon}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Email:</span><b class="text-slate-800">${data.email}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Pekerjaan:</span><b class="text-slate-800">${data.pekerjaan}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Penghasilan Bulanan:</span><b class="text-emerald-700 font-bold">${formatRupiah(data.penghasilan_bulanan)}</b></div>
                        <div class="col-span-2 sm:col-span-3"><span class="text-slate-400 block text-[10px]">Alamat Domisili:</span><span class="text-slate-700">${data.alamat}</span></div>
                    </div>
                </div>

                <!-- 2. Data Kendaraan -->
                <div class="bg-slate-50 p-4 rounded-xl border border-slate-200">
                    <h4 class="font-bold text-slate-900 text-xs uppercase tracking-wider mb-3 flex items-center gap-1.5 text-brand-800">
                        <i class="fa-solid fa-car text-brand-600"></i> II. Data Objek Kendaraan
                    </h4>
                    <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
                        <div><span class="text-slate-400 block text-[10px]">Merk & Tipe:</span><b class="text-slate-800">${data.merk_kendaraan} ${data.tipe_kendaraan}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Tahun & Warna:</span><b class="text-slate-800">${data.tahun_kendaraan} • ${data.warna_kendaraan || '-'}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Kondisi:</span><span class="px-2 py-0.5 rounded text-[10px] font-bold ${data.kondisi_kendaraan === 'Baru' ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'}">${data.kondisi_kendaraan}</span></div>
                        <div><span class="text-slate-400 block text-[10px]">Harga OTR:</span><b class="text-slate-900">${formatRupiah(data.harga_kendaraan)}</b></div>
                        <div class="col-span-2"><span class="text-slate-400 block text-[10px]">Dealer Rekanan:</span><b class="text-brand-700">${data.nama_dealer}</b></div>
                    </div>
                </div>

                <!-- 3. Skema Pinjaman -->
                <div class="bg-slate-50 p-4 rounded-xl border border-slate-200">
                    <h4 class="font-bold text-slate-900 text-xs uppercase tracking-wider mb-3 flex items-center gap-1.5 text-brand-800">
                        <i class="fa-solid fa-hand-holding-dollar text-brand-600"></i> III. Skema Pembiayaan & Angsuran
                    </h4>
                    <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
                        <div><span class="text-slate-400 block text-[10px]">Uang Muka (DP):</span><b class="text-slate-800">${formatRupiah(data.uang_muka)}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Pokok Hutang:</span><b class="text-slate-900">${formatRupiah(data.pokok_hutang)}</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Tenor:</span><b class="text-slate-800">${data.tenor_bulan} Bulan</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Suku Bunga:</span><b class="text-slate-800">${data.bunga_tahunan}% / th</b></div>
                        <div><span class="text-slate-400 block text-[10px]">Asuransi:</span><b class="text-slate-800">${data.asuransi}</b></div>
                        <div class="col-span-2 sm:col-span-3 bg-brand-50 p-2 rounded-lg border border-brand-100">
                            <span class="text-slate-500 block text-[10px]">Kewajiban Angsuran per Bulan:</span>
                            <span class="text-sm font-extrabold text-brand-700">${formatRupiah(data.angsuran_per_bulan)} / Bulan</span>
                        </div>
                    </div>
                </div>

                <!-- 4. Dokumen Digital yang Diunggah -->
                <div>
                    <h4 class="font-bold text-slate-900 text-xs uppercase tracking-wider mb-2 flex items-center gap-1.5 text-brand-800">
                        <i class="fa-solid fa-folder-open text-brand-600"></i> IV. Verifikasi Dokumen Persyaratan Digital
                    </h4>
                    <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                        <!-- KTP -->
                        <div class="border rounded-xl p-3 bg-white text-center space-y-2">
                            <span class="font-bold text-slate-700 block text-[11px]">1. KTP Calon Debitur</span>
                            ${data.file_ktp ? `
                                <a href="/uploads/documents/${data.file_ktp}" target="_blank" class="block group">
                                    <div class="h-24 bg-slate-100 rounded-lg flex items-center justify-center border group-hover:border-brand-500 transition overflow-hidden">
                                        <img src="/uploads/documents/${data.file_ktp}" alt="KTP" class="max-h-full object-contain" onerror="this.parentElement.innerHTML='<i class=\\'fa-solid fa-file-pdf text-2xl text-rose-500\\'></i>'">
                                    </div>
                                    <span class="text-[10px] text-brand-600 font-semibold mt-1 inline-block group-hover:underline">Buka File KTP <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i></span>
                                </a>
                            ` : '<span class="text-slate-400 italic text-[11px]">Tidak ada berkas</span>'}
                        </div>

                        <!-- KK -->
                        <div class="border rounded-xl p-3 bg-white text-center space-y-2">
                            <span class="font-bold text-slate-700 block text-[11px]">2. Kartu Keluarga (KK)</span>
                            ${data.file_kk ? `
                                <a href="/uploads/documents/${data.file_kk}" target="_blank" class="block group">
                                    <div class="h-24 bg-slate-100 rounded-lg flex items-center justify-center border group-hover:border-brand-500 transition overflow-hidden">
                                        <img src="/uploads/documents/${data.file_kk}" alt="KK" class="max-h-full object-contain" onerror="this.parentElement.innerHTML='<i class=\\'fa-solid fa-file-pdf text-2xl text-rose-500\\'></i>'">
                                    </div>
                                    <span class="text-[10px] text-brand-600 font-semibold mt-1 inline-block group-hover:underline">Buka File KK <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i></span>
                                </a>
                            ` : '<span class="text-slate-400 italic text-[11px]">Tidak ada berkas</span>'}
                        </div>

                        <!-- Bukti Bayar DP -->
                        <div class="border rounded-xl p-3 bg-white text-center space-y-2">
                            <span class="font-bold text-slate-700 block text-[11px]">3. Bukti Bayar Uang Muka</span>
                            ${data.file_bukti_bayar ? `
                                <a href="/uploads/documents/${data.file_bukti_bayar}" target="_blank" class="block group">
                                    <div class="h-24 bg-slate-100 rounded-lg flex items-center justify-center border group-hover:border-brand-500 transition overflow-hidden">
                                        <img src="/uploads/documents/${data.file_bukti_bayar}" alt="Bukti DP" class="max-h-full object-contain" onerror="this.parentElement.innerHTML='<i class=\\'fa-solid fa-file-pdf text-2xl text-emerald-500\\'></i>'">
                                    </div>
                                    <span class="text-[10px] text-emerald-700 font-semibold mt-1 inline-block group-hover:underline">Buka Bukti Bayar <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i></span>
                                </a>
                            ` : '<span class="text-slate-400 italic text-[11px]">Tidak ada berkas</span>'}
                        </div>
                    </div>
                </div>

            </div>
        `;


        if (data.status === 'DIAJUKAN') {
            btnGroup.innerHTML = `
                <button onclick="handleRejectModal(${data.id}, '${data.nomor_pengajuan}'); closeDetailModal();"
                        class="px-4 py-2 text-xs font-semibold text-rose-600 bg-rose-50 hover:bg-rose-100 border border-rose-200 rounded-xl transition flex items-center gap-1">
                    <i class="fa-solid fa-xmark"></i> Tolak Pengajuan
                </button>
                <button onclick="handleApprove(${data.id}, '${data.nomor_pengajuan}'); closeDetailModal();"
                        class="px-5 py-2 text-xs font-bold text-white bg-emerald-600 hover:bg-emerald-700 rounded-xl shadow-md shadow-emerald-600/25 transition flex items-center gap-1.5">
                    <i class="fa-solid fa-check"></i> Setujui Pengajuan
                </button>
            `;
        } else {
            btnGroup.innerHTML = `
                <span class="px-3 py-1.5 text-xs font-bold rounded-lg ${data.status === 'DISETUJUI' ? 'bg-blue-100 text-brand-700' : (data.status === 'SELESAI' ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700')}">
                    Status: ${data.status}
                </span>
            `;
        }

    } catch (error) {
        content.innerHTML = `<div class="p-4 bg-rose-50 text-rose-700 rounded-xl">Error: ${error.message}</div>`;
    }
}

function closeDetailModal() {
    document.getElementById('modal-detail').classList.add('hidden');
}


async function handleApprove(appId, regNo) {
    if (!confirm(`Apakah Anda yakin ingin MENYETUJUI pengajuan ${regNo}?`)) {
        return;
    }

    try {
        const response = await fetch(`/api/pengajuan/${appId}/approve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                catatan: 'Dokumen lengkap dan valid. Disetujui oleh Credit Manager.',
                approver_name: 'Bambang Sudibyo (Credit Manager)'
            })
        });

        const result = await response.json();

        if (response.ok && result.success) {
            showToast(`<b>Disetujui!</b> ${result.message}`, 'success');

      
            const row = document.getElementById(`row-app-${appId}`);
            if (row) {
                row.classList.add('bg-emerald-50', 'opacity-50');
                setTimeout(() => {
                    row.remove();
                    checkPendingEmpty();
                }, 500);
            }

   
            updatePendingStats(-1, 1);

   
            setTimeout(() => {
                window.location.reload();
            }, 1000);

        } else {
            showToast(`<b>Gagal Approve:</b> ${result.message}`, 'error');
        }
    } catch (error) {
        showToast(`<b>Error:</b> ${error.message}`, 'error');
    }
}


function handleRejectModal(appId, regNo) {
    currentActiveAppId = appId;
    currentActiveRegNo = regNo;

    document.getElementById('reject-reg-no').textContent = `Nomor: ${regNo}`;
    document.getElementById('reject-catatan').value = '';
    document.getElementById('modal-reject').classList.remove('hidden');
}

function closeRejectModal() {
    document.getElementById('modal-reject').classList.add('hidden');
    currentActiveAppId = null;
    currentActiveRegNo = null;
}


async function confirmRejectSubmit() {
    if (!currentActiveAppId) return;

    const catatan = document.getElementById('reject-catatan').value.trim() || 'Pengajuan tidak memenuhi kriteria kredit.';

    try {
        const response = await fetch(`/api/pengajuan/${currentActiveAppId}/reject`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                catatan: catatan,
                approver_name: 'Bambang Sudibyo (Credit Manager)'
            })
        });

        const result = await response.json();

        if (response.ok && result.success) {
            showToast(`<b>Ditolak!</b> ${result.message}`, 'error');
            closeRejectModal();

            const row = document.getElementById(`row-app-${currentActiveAppId}`);
            if (row) {
                row.classList.add('bg-rose-50', 'opacity-50');
                setTimeout(() => {
                    row.remove();
                    checkPendingEmpty();
                }, 500);
            }

            updatePendingStats(-1, 0, 1);

            setTimeout(() => {
                window.location.reload();
            }, 1000);

        } else {
            showToast(`<b>Gagal:</b> ${result.message}`, 'error');
        }
    } catch (error) {
        showToast(`<b>Error:</b> ${error.message}`, 'error');
    }
}

function checkPendingEmpty() {
    const tbody = document.getElementById('table-pending-body');
    if (tbody && tbody.children.length === 0) {
        tbody.innerHTML = `
            <tr id="row-no-pending">
                <td colspan="6" class="px-4 py-10 text-center text-slate-400 text-xs">
                    <i class="fa-solid fa-circle-check text-2xl text-emerald-400 mb-2 block"></i>
                    Tidak ada pengajuan kredit yang menunggu persetujuan saat ini.
                </td>
            </tr>
        `;
    }
}

function updatePendingStats(deltaPending, deltaApproved = 0, deltaRejected = 0) {
    const pEl = document.getElementById('stat-pending');
    const aEl = document.getElementById('stat-approved');
    const rEl = document.getElementById('stat-rejected');

    if (pEl) pEl.textContent = Math.max(0, parseInt(pEl.textContent || '0') + deltaPending);
    if (aEl && deltaApproved) aEl.textContent = Math.max(0, parseInt(aEl.textContent || '0') + deltaApproved);
    if (rEl && deltaRejected) rEl.textContent = Math.max(0, parseInt(rEl.textContent || '0') + deltaRejected);
}
