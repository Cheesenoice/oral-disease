import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Activity, ArrowDownLeft, CalendarDays, Check, ChevronDown, CircleHelp, Clock3,
  FileClock, Image, Inbox, Menu, MessageCircle, MoreHorizontal, Search, Send,
  ShieldCheck, Stethoscope, X,
} from 'lucide-react';

const API = import.meta.env.VITE_API_BASE || (window.location.port === '5173' ? 'http://127.0.0.1:8765' : window.location.origin);
const badgeColor = (status) => ({
  'Chờ nha sĩ xem': 'amber', 'Đang xem': 'blue', 'Đã phản hồi': 'green',
  'Cần ảnh bổ sung': 'coral', 'Đề xuất đặt lịch': 'teal', 'Đề xuất': 'blue',
  'Đã xác nhận': 'green', proposed: 'blue', confirmed: 'green', declined: 'coral', cancelled: 'stone', requested: 'teal',
}[status] || 'stone');
const appointmentLabel = (status) => ({ proposed: 'Chờ bệnh nhân xác nhận', confirmed: 'Đã xác nhận', declined: 'Đã từ chối', cancelled: 'Đã hủy', requested: 'Đang yêu cầu' }[status] || status);

function photoUrl(photo) {
  if (photo.url) return `${API}${photo.url}`;
  const name = photo.path?.split('/').at(-1);
  return `${API}/api/demo-images/${name || '01_visible_caries.jpg'}`;
}

export default function App() {
  const [cases, setCases] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [online, setOnline] = useState(false);
  const [view, setView] = useState('inbox');
  const [filter, setFilter] = useState('Tất cả');
  const [query, setQuery] = useState('');
  const [note, setNote] = useState('');
  const [toast, setToast] = useState('');
  const [busy, setBusy] = useState(false);
  const [overlayOn, setOverlayOn] = useState(true);
  const [mobileNav, setMobileNav] = useState(false);

  const refresh = useCallback(async () => {
    try {
      const [health, caseResponse, appointmentResponse] = await Promise.all([
        fetch(`${API}/api/health`), fetch(`${API}/api/cases`), fetch(`${API}/api/appointments`),
      ]);
      if (!health.ok || !caseResponse.ok || !appointmentResponse.ok) throw new Error('offline');
      const [nextCases, nextAppointments] = await Promise.all([caseResponse.json(), appointmentResponse.json()]);
      setOnline(true);
      setCases(nextCases);
      setAppointments(nextAppointments);
      setSelectedId((current) => current && nextCases.some((item) => item.id === current) ? current : nextCases[0]?.id || null);
    } catch {
      setOnline(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const id = window.setInterval(refresh, 12000);
    return () => window.clearInterval(id);
  }, [refresh]);

  const selected = cases.find((item) => item.id === selectedId);
  const filtered = useMemo(() => cases.filter((item) => {
    const matchesFilter = filter === 'Tất cả' || item.status === filter;
    const text = `${item.patient_alias} ${item.concern} ${item.id}`.toLocaleLowerCase('vi');
    return matchesFilter && text.includes(query.toLocaleLowerCase('vi'));
  }), [cases, filter, query]);

  async function updateReview(action) {
    if (!selected) return;
    const text = note.trim() || (action === 'needs_photo' ? 'Vui lòng chụp thêm ảnh theo hướng dẫn của phòng khám.' : 'Đã xem ảnh. Vui lòng đặt lịch khám để được kiểm tra trực tiếp.');
    setBusy(true);
    try {
      const response = await fetch(`${API}/api/cases/${selected.id}/review`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ clinician_name: 'BS. Minh Anh', action, note: text }),
      });
      if (!response.ok) throw new Error('Không lưu được phản hồi');
      setNote(''); setToast('Đã gửi phản hồi cho bệnh nhân.'); await refresh();
    } catch { setToast('Chưa kết nối được máy chủ. Kiểm tra clinic-api rồi thử lại.'); }
    finally { setBusy(false); window.setTimeout(() => setToast(''), 3200); }
  }

  async function proposeVisit() {
    if (!selected) return;
    setBusy(true);
    try {
      const response = await fetch(`${API}/api/cases/${selected.id}/appointments`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ requested_window: 'Trong tuần này', proposed_slot: 'Thứ Sáu · 09:30', status: 'proposed', note: 'Đề xuất từ lễ tân · Demo' }),
      });
      if (!response.ok) throw new Error('Không tạo được lịch');
      setToast('Đã đề xuất khung giờ.'); await refresh(); setView('appointments');
    } catch { setToast('Chưa kết nối được máy chủ.'); }
    finally { setBusy(false); window.setTimeout(() => setToast(''), 3200); }
  }

  const counts = {
    waiting: cases.filter((item) => item.status === 'Chờ nha sĩ xem').length,
    replied: cases.filter((item) => item.status === 'Đã phản hồi').length,
    appointments: appointments.filter((item) => !['declined', 'cancelled'].includes(item.status)).length,
  };

  return <div className="app-shell">
    <aside className={`rail ${mobileNav ? 'rail-open' : ''}`}>
      <div className="brand"><span className="brand-mark"><Activity size={18} strokeWidth={2.4} /></span><div>DentalSelfie<span>PHÒNG KHÁM</span></div><button className="mobile-close" onClick={() => setMobileNav(false)} aria-label="Đóng menu"><X /></button></div>
      <div className="clinic-switch"><span className="clinic-dot" /><div><strong>Nha khoa An Tâm</strong><small>Phòng khám · Demo</small></div><ChevronDown size={16} /></div>
      <div className="rail-label">CÔNG VIỆC</div>
      <nav className="rail-nav">
        <button className={view === 'inbox' ? 'active' : ''} onClick={() => { setView('inbox'); setMobileNav(false); }}><Inbox size={18} />Hồ sơ tiếp nhận<span className="nav-count">{counts.waiting}</span></button>
        <button className={view === 'appointments' ? 'active' : ''} onClick={() => { setView('appointments'); setMobileNav(false); }}><CalendarDays size={18} />Lịch hẹn<span className="nav-count">{counts.appointments}</span></button>
        <button className={view === 'activity' ? 'active' : ''} onClick={() => { setView('activity'); setMobileNav(false); }}><FileClock size={18} />Hoạt động</button>
      </nav>
      <div className="rail-spacer" />
      <div className="privacy-note"><ShieldCheck size={17} /><div><strong>Ảnh riêng tư</strong><span>Chỉ hồ sơ được bệnh nhân đồng ý mới vào hộp thư.</span></div></div>
      <div className="staff-profile"><div className="avatar">MA</div><div><strong>BS. Minh Anh</strong><span>Nha sĩ · Tiếp nhận</span></div><MoreHorizontal size={19} /></div>
    </aside>
    {mobileNav && <button className="scrim" onClick={() => setMobileNav(false)} aria-label="Đóng menu" />}

    <main className="main-area">
      <header className="topbar">
        <button className="mobile-menu" onClick={() => setMobileNav(true)} aria-label="Mở menu"><Menu /></button>
        <div className="crumb">Phòng khám <span>/</span> {view === 'inbox' ? 'Hồ sơ tiếp nhận' : view === 'appointments' ? 'Lịch hẹn' : 'Hoạt động'}</div>
        <div className={`connection ${online ? 'is-online' : 'is-offline'}`}><span />{online ? 'Máy chủ đang hoạt động' : 'Chưa kết nối máy chủ'}</div>
        <button className="help-button" title="Thông tin hệ thống"><CircleHelp size={18} /></button>
      </header>

      {view === 'inbox' && <div className="workbench">
        <section className="case-column">
          <div className="column-heading"><div><div className="eyebrow">TIẾP NHẬN</div><h1>Hồ sơ bệnh nhân</h1></div><button className="icon-button" onClick={refresh} title="Làm mới"><Activity size={17} /></button></div>
          <div className="queue-stats"><div><strong>{counts.waiting}</strong><span>Chờ xem</span></div><i /><div><strong>{counts.replied}</strong><span>Đã phản hồi</span></div><i /><div><strong>{counts.appointments}</strong><span>Lịch hẹn</span></div></div>
          <label className="searchbox"><Search size={16} /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Tìm tên hoặc nội dung" /></label>
          <div className="filter-row">{['Tất cả', 'Chờ nha sĩ xem', 'Đang xem', 'Đã phản hồi'].map((item) => <button className={filter === item ? 'selected' : ''} key={item} onClick={() => setFilter(item)}>{item === 'Chờ nha sĩ xem' ? 'Chờ xem' : item}</button>)}</div>
          <div className="case-list">
            {filtered.map((item) => <button key={item.id} className={`case-item ${selectedId === item.id ? 'chosen' : ''}`} onClick={() => setSelectedId(item.id)}>
              <div className="case-thumb"><img src={photoUrl(item.photos?.[0] || {})} alt="" /></div>
              <div className="case-copy"><div className="case-name">{item.patient_alias}</div><div className="case-concern">{item.concern || 'Chưa ghi nội dung'}</div><div className="case-meta"><span className={`status-dot ${badgeColor(item.status)}`} />{item.status}<span>·</span>{new Date(item.created_at).toLocaleDateString('vi-VN')}</div></div>
            </button>)}
            {!filtered.length && <div className="empty-list"><Inbox size={24} /><strong>Chưa có hồ sơ phù hợp</strong><span>Hồ sơ mới sẽ hiện ở đây khi bệnh nhân đồng ý gửi.</span></div>}
          </div>
          <div className="list-foot">{cases.length} hồ sơ trong hộp thư <button onClick={refresh}>Cập nhật</button></div>
        </section>

        {selected ? <section className="review-column">
          <div className="review-heading"><div><div className="eyebrow">{selected.id}</div><h2>{selected.patient_alias}</h2></div><span className={`status-badge ${badgeColor(selected.status)}`}>{selected.status}</span></div>
          <div className="case-reason"><span>Lý do liên hệ</span><strong>{selected.concern || 'Bệnh nhân chưa ghi nội dung'}</strong></div>
          <div className="photo-toolbar"><div><Image size={16} /><span>{selected.photos?.length || 0} ảnh</span><span className="toolbar-divider" />{selected.photos?.[0]?.view || 'Ảnh từ bệnh nhân'}</div><button className={overlayOn ? 'toggle active' : 'toggle'} onClick={() => setOverlayOn((value) => !value)}><span />Gợi ý AI</button></div>
          <div className="photo-stage">
            {selected.photos?.[0] && <div className="photo-frame"><img src={photoUrl(selected.photos[0])} alt="Ảnh bệnh nhân" />
              {overlayOn && selected.ai_findings?.some((f) => f.x1 != null) && <svg className="finding-overlay" viewBox="0 0 1000 1000" preserveAspectRatio="none">{selected.ai_findings.filter((f) => f.x1 != null).map((f, i) => <rect key={i} x={f.x1 * 1000} y={f.y1 * 1000} width={(f.x2 - f.x1) * 1000} height={(f.y2 - f.y1) * 1000} rx="6" />)}</svg>}
            </div>}
            {!selected.photos?.length && <div className="no-photo"><Image size={36} />Hồ sơ chưa có ảnh</div>}
            <div className="photo-corner"><span>ẢNH GỐC</span><span>{selected.photos?.[0]?.view || 'Góc chụp chưa xác định'}</span></div>
          </div>
          <div className="photo-strip">{(selected.photos || []).map((photo) => <button key={photo.id} className="strip-thumb"><img src={photoUrl(photo)} alt="" /></button>)}<button className="add-photo" title="Yêu cầu ảnh bổ sung"><ArrowDownLeft size={17} /></button></div>
          <div className="image-notice"><ShieldCheck size={15} />Ảnh chỉ được chia sẻ theo phạm vi bệnh nhân đã đồng ý.</div>
        </section> : <section className="review-column review-empty"><div className="empty-art"><Stethoscope size={34} /></div><h2>Chọn hồ sơ để bắt đầu</h2><p>Mở ảnh gốc và xem các gợi ý từ ứng dụng trước khi gửi phản hồi.</p></section>}

        {selected && <aside className="detail-column">
          <div className="detail-top"><span>ĐÁNH GIÁ HỒ SƠ</span><button className="icon-button"><MoreHorizontal size={18} /></button></div>
          <section className="ai-panel"><div className="panel-title"><span className="ai-mark"><Activity size={15} /></span><div><strong>Gợi ý từ ứng dụng</strong><small>Chưa phải kết luận nha khoa</small></div></div>
            {(selected.ai_findings || []).map((finding, i) => <div className="finding" key={i}><span className="finding-bullet" /><div><strong>{finding.label || finding.model || 'Vùng cần xem'}</strong><small>{finding.note || `Điểm model ${finding.score == null ? '—' : `${Math.round(finding.score * 100)}%`}`}</small></div></div>)}
            {!selected.ai_findings?.length && <div className="finding"><span className="finding-bullet" /><div><strong>Không có gợi ý AI</strong><small>Ảnh không có vùng được đánh dấu. Điều này không xác nhận tình trạng khỏe mạnh.</small></div></div>}
            <div className="ai-caution">Nha sĩ cần xem ảnh gốc. Điểm model không phải xác suất mắc bệnh.</div>
          </section>

          <section className="consent-panel"><div className="consent-heading"><ShieldCheck size={16} />Đồng ý chia sẻ</div><span>{selected.consent_scope || 'Phạm vi chăm sóc theo hồ sơ'}</span><small>Ghi nhận {new Date(selected.consent_at || selected.created_at).toLocaleString('vi-VN')}</small></section>
          {selected.clinician_note && <section className="previous-reply"><div><MessageCircle size={15} />Phản hồi gần nhất</div><p>{selected.clinician_note}</p></section>}

          <section className="response-box"><label htmlFor="reply">Ghi chú cho bệnh nhân</label><textarea id="reply" value={note} onChange={(e) => setNote(e.target.value)} placeholder="Viết phản hồi dễ hiểu, tránh kết luận chỉ dựa vào ảnh…" rows="4" />
            <button className="primary-action" disabled={busy} onClick={() => updateReview('reviewed')}><Send size={15} />Gửi phản hồi</button>
            <button className="secondary-action" disabled={busy} onClick={() => updateReview('needs_photo')}>Yêu cầu chụp thêm ảnh</button>
            <button className="visit-action" disabled={busy} onClick={proposeVisit}><CalendarDays size={15} />Đề xuất lịch khám</button>
          </section>
          <div className="timeline"><span><Clock3 size={15} />{new Date(selected.created_at).toLocaleString('vi-VN')}</span><span>Hồ sơ được gửi</span></div>
        </aside>}
      </div>}

      {view === 'appointments' && <section className="page-view"><div className="page-title"><div className="eyebrow">ĐIỀU PHỐI</div><h1>Lịch hẹn</h1><p>Khung giờ được đề xuất và trạng thái xác nhận của bệnh nhân.</p></div><div className="appointment-list">{appointments.map((item) => <article className="appointment-row" key={item.id}><div className="appointment-date"><CalendarDays size={19} /><strong>{item.proposed_slot || item.requested_window}</strong></div><div><strong>{item.patient_alias}</strong><small>{item.concern}</small></div><span className={`status-badge ${badgeColor(item.status)}`}>{appointmentLabel(item.status)}</span><button className="secondary-action" disabled={['declined', 'cancelled'].includes(item.status)} onClick={async () => { await fetch(`${API}/api/appointments/${item.id}`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ requested_window: item.requested_window, proposed_slot: item.proposed_slot, status: item.status === 'confirmed' ? 'cancelled' : 'confirmed', note: 'Cập nhật từ quầy tiếp nhận' }) }); refresh(); }}>{item.status === 'confirmed' ? 'Hủy lịch' : 'Xác nhận'}</button></article>)}{!appointments.length && <div className="empty-list"><CalendarDays size={26} /><strong>Chưa có lịch hẹn</strong><span>Đề xuất lịch từ hồ sơ bệnh nhân.</span></div>}</div></section>}

      {view === 'activity' && <section className="page-view"><div className="page-title"><div className="eyebrow">NHẬT KÝ</div><h1>Hoạt động phòng khám</h1><p>Các bước xử lý hồ sơ được lưu cùng thời điểm cập nhật.</p></div><div className="activity-list">{cases.map((item) => <article key={item.id}><span className={`status-dot ${badgeColor(item.status)}`} /><div><strong>{item.patient_alias}</strong><p>{item.status}{item.clinician_note ? ` · ${item.clinician_note}` : ''}</p><small>{new Date(item.updated_at).toLocaleString('vi-VN')}</small></div></article>)}</div></section>}

      <footer className="footer"><span>DentalSelfie · Bản demo nghiên cứu</span><span>AI hỗ trợ sàng lọc · Nha sĩ xác nhận</span></footer>
    </main>
    {toast && <div className="toast"><Check size={16} />{toast}</div>}
  </div>;
}
