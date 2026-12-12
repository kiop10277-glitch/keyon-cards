
function showTab(id) {
  const sec = document.getElementById(id); if (!sec) return;
  const scope = sec.closest('.daypanel') || document;
  scope.querySelectorAll('.tabp').forEach(s => s.hidden = (s.id !== id));
  scope.querySelectorAll('.tb').forEach(b => b.classList.toggle('on', b.dataset.t === id));
  window.scrollTo(0, 0);
}
function showDay(d) {
  document.querySelectorAll('.daypanel').forEach(p => p.hidden = (p.id !== d));
  document.querySelectorAll('.db').forEach(b => b.classList.toggle('on', b.dataset.d === d));
  const first = document.querySelector('#' + d + ' .tb'); if (first) showTab(first.dataset.t);
}
function store() { try { return JSON.parse(localStorage.getItem('keyon_done') || '{}'); } catch (e) { return {}; } }
function save(s) { try { localStorage.setItem('keyon_done', JSON.stringify(s)); } catch (e) {} }
function paintDone() {
  const s = store();
  document.querySelectorAll('button.done').forEach(b => {
    const on = !!s[b.dataset.k]; b.classList.toggle('on', on); b.textContent = on ? '예약 완료 ✔ (다시 누르면 취소)' : '예약 다 했어요 ✔';
    const t = document.querySelector('.tb[data-t="' + b.dataset.t + '"]'); if (t) t.classList.toggle('fin', on);
  });
  document.querySelectorAll('.db').forEach(db => {
    const all = document.querySelectorAll('#' + db.dataset.d + ' button.done'); let n = 0;
    all.forEach(b => { if (s[b.dataset.k]) n++; });
    const c = db.querySelector('.cnt'); if (c) c.textContent = n + '/' + all.length;
  });
}
document.querySelectorAll('button.done').forEach(b => b.addEventListener('click', () => { const s = store(); s[b.dataset.k] = !s[b.dataset.k]; save(s); paintDone(); }));
document.querySelectorAll('.tb').forEach(b => b.addEventListener('click', () => showTab(b.dataset.t)));
document.querySelectorAll('.db').forEach(b => b.addEventListener('click', () => showDay(b.dataset.d)));
if (document.querySelector('.db')) showDay(document.querySelector('.db').dataset.d); else showTab(document.querySelector('.tb').dataset.t);
paintDone();
async function cpimg(btn) {
  const img = btn.parentNode.querySelector('img');
  const old = btn.textContent;
  try {
    const c = document.createElement('canvas'); c.width = img.naturalWidth; c.height = img.naturalHeight;
    c.getContext('2d').drawImage(img, 0, 0);
    const blob = await new Promise(r => c.toBlob(r, 'image/png'));
    await navigator.clipboard.write([new ClipboardItem({'image/png': blob})]);
    btn.textContent = '복사됨 ✔ 네이버에서 Ctrl+V'; btn.classList.add('ok');
  } catch (e) {
    btn.textContent = '복사 실패 - 사진 버튼으로 넣기';
  }
  setTimeout(() => { btn.textContent = old; btn.classList.remove('ok'); }, 2500);
}
function cp(id, btn) {
  const el = document.getElementById(id);
  const sel = window.getSelection(); sel.removeAllRanges();
  const r = document.createRange(); r.selectNodeContents(el); sel.addRange(r);
  let ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
  sel.removeAllRanges();
  const old = btn.textContent; btn.textContent = ok ? '복사됨 ✔' : '복사 실패 - 직접 드래그'; btn.classList.add('ok');
  setTimeout(() => { btn.textContent = old; btn.classList.remove('ok'); }, 2000);
}
