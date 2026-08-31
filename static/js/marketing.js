document.addEventListener('DOMContentLoaded', () => {
    initCreditCalculator();
    initFileUploads();
    initFormSubmit();
});

function formatRupiah(amount) {
    return 'Rp ' + Math.round(amount).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

function initCreditCalculator() {
    const hargaInput = document.getElementById('harga_kendaraan');
    const dpInput = document.getElementById('uang_muka');
    const tenorInput = document.getElementById('tenor_bulan');
    const bungaInput = document.getElementById('bunga_tahunan');

    const pokokHutangHidden = document.getElementById('pokok_hutang');
    const angsuranHidden = document.getElementById('angsuran_per_bulan');

    const dispPokokHutang = document.getElementById('disp-pokok-hutang');
    const dispTotalBunga = document.getElementById('disp-total-bunga');
    const dispAngsuran = document.getElementById('disp-angsuran');
    const dpPercentageBadge = document.getElementById('dp-percentage-badge');

    function calculate() {
        const harga = parseFloat(hargaInput.value) || 0;
        let dp = parseFloat(dpInput.value) || 0;
        const tenor = parseInt(tenorInput.value) || 12;
        const bunga = parseFloat(bungaInput.value) || 8.5;


        if (dp > harga && harga > 0) {
            dp = harga * 0.2;
            dpInput.value = dp;
        }

        const dpPercent = harga > 0 ? ((dp / harga) * 100).toFixed(1) : 0;
        if (dpPercentageBadge) {
            dpPercentageBadge.textContent = `${dpPercent}% OTR`;
        }

        const pokokHutang = Math.max(0, harga - dp);
        const totalBunga = pokokHutang * (bunga / 100) * (tenor / 12);
        const totalKewajiban = pokokHutang + totalBunga;
        const angsuranPerBulan = tenor > 0 ? Math.round(totalKewajiban / tenor) : 0;


        if (pokokHutangHidden) pokokHutangHidden.value = Math.round(pokokHutang);
        if (angsuranHidden) angsuranHidden.value = angsuranPerBulan;


        if (dispPokokHutang) dispPokokHutang.textContent = formatRupiah(pokokHutang);
        if (dispTotalBunga) dispTotalBunga.textContent = formatRupiah(totalBunga);
        if (dispAngsuran) dispAngsuran.textContent = formatRupiah(angsuranPerBulan);
    }

    [hargaInput, dpInput, tenorInput, bungaInput].forEach(el => {
        if (el) {
            el.addEventListener('input', calculate);
            el.addEventListener('change', calculate);
        }
    });

    
    calculate();
}

function initFileUploads() {
    const fileFields = ['file_ktp', 'file_kk', 'file_bukti_bayar'];

    fileFields.forEach(fieldId => {
        const input = document.getElementById(fieldId);
        const labelName = document.getElementById(`${fieldId}_name`);

        if (input && labelName) {
            input.addEventListener('change', (e) => {
                if (input.files && input.files[0]) {
                    const file = input.files[0];
                    labelName.innerHTML = `<span class="text-brand-700 font-bold"><i class="fa-solid fa-circle-check text-emerald-500"></i> ${file.name}</span>`;
                } else {
                    labelName.textContent = 'Klik / Drag file berkas';
                }
            });
        }
    });
}

function initFormSubmit() {
    const form = document.getElementById('form-pengajuan');
    const submitBtn = document.getElementById('btn-submit');

    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();


        if (!form.checkValidity()) {
            form.reportValidity();
            return;
        }

       
        const originalBtnHtml = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Menyimpan ke Database...';

        try {
            const formData = new FormData(form);

            const response = await fetch('/api/pengajuan', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok && result.success) {
                showToast(`<b>Sukses!</b> ${result.message}`, 'success');
                form.reset();
                
      
                setTimeout(() => {
                    window.location.reload();
                }, 1200);
            } else {
                showToast(`<b>Gagal:</b> ${result.message || 'Terjadi kesalahan sistem'}`, 'error');
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalBtnHtml;
            }
        } catch (error) {
            showToast(`<b>Kesalahan Jaringan:</b> ${error.message}`, 'error');
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalBtnHtml;
        }
    });
}
