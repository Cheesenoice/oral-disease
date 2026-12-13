import type { Event, State } from './model';

const preferences: Record<string, string> = {
  "BS. Thanh An": "Dr. Thanh An",
  "Buổi chiều": "Afternoons",
  "Sau 18 giờ": "After 18:00",
  "BS. Gia Hân": "Dr. Gia Hân",
  "Lễ tân Mai": "Mai, reception",
  "Cuối tuần": "Weekends"
};
const services: Record<string, string> = {
  "General examination": "exam",
  "Dental cleaning": "cleaning",
  "Orthodontic consultation": "orthodontics",
  "Khám tổng quát": "exam",
  "Vệ sinh răng miệng": "cleaning",
  "Tư vấn chỉnh nha": "orthodontics"
};
const events: Record<string, Event['kind']> = {
  "Clinic received your request": "received",
  "Phòng khám đã nhận yêu cầu": "received",
  "Assignment updated": "assignment",
  "Cập nhật phân công": "assignment",
  "Another photo requested": "photo-request",
  "Cần bổ sung ảnh": "photo-request",
  "Bác sĩ yêu cầu thêm ảnh": "photo-request",
  "Dentist replied": "review",
  "Bác sĩ đã phản hồi": "review",
  "Sample photo added": "photo-added",
  "Đã bổ sung ảnh mẫu": "photo-added",
  "Appointment requested": "request",
  "Đã yêu cầu lịch khám": "request",
  "Reception offered a time": "offer",
  "Lễ tân đã đề xuất giờ khám": "offer",
  "Appointment confirmed": "confirmed",
  "Đã xác nhận lịch khám": "confirmed",
  "Đã xác nhận lịch": "confirmed",
  "Visit completed": "attended",
  "Đã đến khám": "attended",
  "Missed visit": "missed",
  "Vắng mặt": "missed",
  "Lỡ hẹn": "missed",
  "Appointment cancelled": "cancelled",
  "Đã hủy lịch": "cancelled",
  "New time requested": "rescheduled",
  "Đã yêu cầu đổi giờ": "rescheduled",
  "Dentist sent a treatment proposal": "proposal",
  "Bác sĩ đã gửi phương án sau khám": "proposal",
  "Proposal accepted": "accepted",
  "Đã đồng ý phương án": "accepted",
  "Considering proposal": "deferred",
  "Đang cân nhắc phương án": "deferred",
  "Proposal declined": "declined",
  "Đã từ chối phương án": "declined",
  "Callback updated": "callback",
  "Cập nhật lịch liên hệ": "callback",
  "Question sent to clinic": "question",
  "Đã gửi câu hỏi cho phòng khám": "question",
  "Follow-up visit requested": "recall",
  "Đã yêu cầu tái khám": "recall"
};
const valueFor = (values: Record<string, string>, value: string) => Object.hasOwn(values, value) ? values[value] : value;

export function migrate(state: State): State {
  return {
    ...state,
    cases: state.cases.map(entry => ({
      ...entry,
      service: valueFor(services, entry.service),
      contact: valueFor(preferences, entry.contact),
      owner: valueFor(preferences, entry.owner),
      concern: entry.concern === 'Đặt lịch trực tiếp' && !entry.scenario ? 'Direct booking' : entry.concern,
      events: entry.events.flatMap(event => {
        if (event.kind) return [event];
        const label = (event as unknown as { label: string }).label;
        return Object.hasOwn(events, label) ? [{ kind: events[label], at: event.at }] : [];
      }),
    })),
  };
}
