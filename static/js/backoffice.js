let activeAppIdForSig = null;
let canvas, ctx;
let isDrawing = false;
let hasDrawn = false;

document.addEventListener('DOMContentLoaded', () => {
    initSignatureCanvas();
});


function initSignatureCanvas() {
    canvas = document.getElementById('signature-canvas');
    if (!canvas) return;

    ctx = canvas.getContext('2d');
    ctx.lineWidth = 2.5;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.strokeStyle = '#0f172a'; 


    canvas.addEventListener('mousedown', startDrawing);
    canvas.addEventListener('mousemove', draw);
    canvas.addEventListener('mouseup', stopDrawing);
    canvas.addEventListener('mouseleave', stopDrawing);

  
    canvas.addEventListener('touchstart', (e) => {
        e.preventDefault();
        const touch = e.touches[0];
        const mouseEvent = new MouseEvent('mousedown', {
            clientX: touch.clientX,
            clientY: touch.clientY
        });
        canvas.dispatchEvent(mouseEvent);
    }, { passive: false });

    canvas.addEventListener('touchmove', (e) => {
        e.preventDefault();
        const touch = e.touches[0];
        const mouseEvent = new MouseEvent('mousemove', {
            clientX: touch.clientX,
            clientY: touch.clientY
        });
        canvas.dispatchEvent(mouseEvent);
    }, { passive: false });

    canvas.addEventListener('touchend', (e) => {
        const mouseEvent = new MouseEvent('mouseup', {});
        canvas.dispatchEvent(mouseEvent);
    });
}

function getCanvasCoordinates(e) {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    return {
        x: (e.clientX - rect.left) * scaleX,
        y: (e.clientY - rect.top) * scaleY
    };
}

function startDrawing(e) {
    isDrawing = true;
    hasDrawn = true;
    const coords = getCanvasCoordinates(e);
    ctx.beginPath();
    ctx.moveTo(coords.x, coords.y);
    
    const placeholder = document.getElementById('canvas-placeholder-text');
    if (placeholder) placeholder.style.display = 'none';
}

function draw(e) {
    if (!isDrawing) return;
    const coords = getCanvasCoordinates(e);
    ctx.lineTo(coords.x, coords.y);
    ctx.stroke();
}

function stopDrawing() {
    if (isDrawing) {
        ctx.closePath();
        isDrawing = false;
    }
}

function clearSignatureCanvas() {
    if (!ctx || !canvas) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    hasDrawn = false;
    const placeholder = document.getElementById('canvas-placeholder-text');
    if (placeholder) placeholder.style.display = 'flex';
}


function openSignatureModal(appId, customerName, regNo) {
    activeAppIdForSig = appId;
    document.getElementById('sig-modal-customer').textContent = customerName;
    document.getElementById('sig-modal-reg').textContent = regNo;
    document.getElementById('modal-signature').classList.remove('hidden');
    clearSignatureCanvas();
}

function closeSignatureModal() {
    document.getElementById('modal-signature').classList.add('hidden');
    activeAppIdForSig = null;
    clearSignatureCanvas();
}


async function saveSignatureToServer() {
    if (!activeAppIdForSig) return;

    if (!hasDrawn) {
        alert('Silakan buat tanda tangan terlebih dahulu pada kotak canvas.');
        return;
    }

    const saveBtn = document.getElementById('btn-save-signature');
    const originalBtnHtml = saveBtn.innerHTML;
    saveBtn.disabled = true;
    saveBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Menyimpan Tanda Tangan & Merender PDF...';

    try {
        const base64Data = canvas.toDataURL('image/png');

        const response = await fetch(`/api/pengajuan/${activeAppIdForSig}/signature`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                signature_base64: base64Data
            })
        });

        const result = await response.json();

        if (response.ok && result.success) {
            showToast(`<b>Berhasil!</b> ${result.message}`, 'success');
            closeSignatureModal();

           
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } else {
            showToast(`<b>Gagal:</b> ${result.message}`, 'error');
            saveBtn.disabled = false;
            saveBtn.innerHTML = originalBtnHtml;
        }
    } catch (error) {
        showToast(`<b>Error:</b> ${error.message}`, 'error');
        saveBtn.disabled = false;
        saveBtn.innerHTML = originalBtnHtml;
    }
}


async function handleKirimPO(appId, regNo, dealerName) {
    if (!confirm(`Konfirmasi pengiriman Purchase Order (PO) ${regNo} ke dealer:\n\n"${dealerName}"?\n\nAksi ini akan mengubah status pengajuan menjadi SELESAI.`)) {
        return;
    }

    try {
        const response = await fetch(`/api/pengajuan/${appId}/kirim-po`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const result = await response.json();

        if (response.ok && result.success) {
            showToast(`<b>PO Terkirim!</b> ${result.message}`, 'success');

     
            const row = document.getElementById(`row-approved-${appId}`);
            if (row) {
                row.classList.add('bg-emerald-50', 'opacity-50');
                setTimeout(() => {
                    row.remove();
                    checkApprovedEmpty();
                }, 500);
            }

            setTimeout(() => {
                window.location.reload();
            }, 1200);
        } else {
            showToast(`<b>Gagal:</b> ${result.message}`, 'error');
        }
    } catch (error) {
        showToast(`<b>Error:</b> ${error.message}`, 'error');
    }
}

function checkApprovedEmpty() {
    const tbody = document.getElementById('table-approved-body');
    if (tbody && tbody.children.length === 0) {
        tbody.innerHTML = `
            <tr id="row-no-approved">
                <td colspan="6" class="px-4 py-10 text-center text-slate-400 text-xs">
                    <i class="fa-solid fa-inbox text-2xl text-slate-300 mb-2 block"></i>
                    Tidak ada pengajuan kredit yang berstatus disetujui untuk diproses backoffice saat ini.
                </td>
            </tr>
        `;
    }
}
