import { useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { serviceInfo, slots, taken, type Case, type State } from './model';
import { Empty } from './ui';

const weekday = new Intl.DateTimeFormat('en-GB', { weekday: 'short', timeZone: 'UTC' });
const dateTitle = new Intl.DateTimeFormat('en-GB', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' });
const weekTitle = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
const dateKey = (date: Date) => date.toISOString().slice(0, 10);
function addDays(date: Date, amount: number) {
  const result = new Date(date);
  result.setUTCDate(result.getUTCDate() + amount);
  return result;
}

const labels = { offered: 'Awaiting confirmation', confirmed: 'Confirmed', attended: 'Completed', missed: 'Missed', cancelled: 'Cancelled' };
type Picker = { caseId: string; value: string; select: (id: string) => void };

export function WeekSchedule({ state, openCase, picker, initialDate }: { state: State; openCase?: (id: string) => void; picker?: Picker; initialDate?: string }) {
  const selectedSlotDate = slots.find(slot => slot.id === picker?.value)?.date;
  const [date, setDate] = useState(() => {
    const firstVisit = !picker && slots.find(slot => state.cases.some(entry =>
      entry.appointment?.slot === slot.id && entry.appointment.status !== 'cancelled'));
    return initialDate ?? selectedSlotDate ?? (firstVisit ? firstVisit.date : slots[0].date);
  });
  useEffect(() => {
    if (selectedSlotDate) setDate(selectedSlotDate);
  }, [selectedSlotDate]);

  const day = new Date(date + 'T00:00:00Z');
  const start = addDays(day, -((day.getUTCDay() + 6) % 7));
  const days = Array.from({ length: 7 }, (_, index) => addDays(start, index));
  const daySlots = slots.filter(slot => slot.date === date);
  const casesFor = (id: string) => state.cases.filter(entry => entry.appointment?.slot === id && entry.appointment.status !== 'cancelled');
  const count = daySlots.reduce((total, slot) => total + casesFor(slot.id).length, 0);
  function changeWeek(offset: number) {
    const first = dateKey(addDays(start, offset * 7));
    const last = dateKey(addDays(start, offset * 7 + 6));
    setDate(slots.find(slot => slot.date >= first && slot.date <= last)?.date ?? first);
  }
  return <div className="week-schedule">
    <div className="week-panel">
      <div className="week-header">
        <button type="button" className="icon-button" aria-label="Previous week" onClick={() => changeWeek(-1)}><ChevronLeft size={20}/></button>
        <strong aria-live="polite">{weekTitle.formatRange(start, days[6])}</strong>
        <button type="button" className="icon-button" aria-label="Next week" onClick={() => changeWeek(1)}><ChevronRight size={20}/></button>
      </div>
      <div className="week-days" role="group" aria-label="Choose a day">
        {days.map(item => {
          const key = dateKey(item);
          const hasSlots = slots.some(slot => slot.date === key);
          return <button type="button" key={key} aria-label={dateTitle.format(item)} aria-pressed={key === date}
            onClick={() => setDate(key)}><span>{weekday.format(item)}</span><strong>{item.getUTCDate()}</strong>
            <span className="day-indicator" data-available={hasSlots} aria-hidden="true"/></button>;
        })}
      </div>
    </div>
    <div className="agenda-heading">
      <h2>{dateTitle.format(day)}</h2>
      <span>{picker ? 'Select a time' : count + (count === 1 ? ' visit' : ' visits')}</span>
    </div>
    {!daySlots.length && <Empty title="No times listed">Choose a marked day to see its time slots.</Empty>}
    <div className="agenda-list">
      {daySlots.map(slot => {
        const entries = casesFor(slot.id);
        const closed = state.blocked.includes(slot.id);
        const unavailable = taken(state, slot.id, picker?.caseId);
        return <div className="agenda-slot" key={slot.id}>
          <time>{slot.time}</time>
          {picker ? <button type="button" className="agenda-item agenda-choice" disabled={unavailable}
            aria-label={slot.time + (closed ? ', Closed' : unavailable ? ', Booked' : ', Available')}
            aria-pressed={picker.value === slot.id} onClick={() => picker.select(slot.id)}>
            <strong>{closed ? 'Closed' : unavailable ? 'Booked' : 'Available'}</strong>
            {picker.value === slot.id && <small>Selected</small>}
          </button> : <div className="agenda-entries">
            {entries.map(entry => <AppointmentRow entry={entry} key={entry.id} openCase={openCase}/>)}
            {!unavailable && <div className="agenda-item agenda-empty"><strong>Available</strong></div>}
            {closed && <div className="agenda-item agenda-empty"><strong>Closed</strong></div>}
          </div>}
        </div>;
      })}
    </div>
  </div>;
}

function AppointmentRow({ entry, openCase }: { entry: Case; openCase?: (id: string) => void }) {
  const status = entry.appointment!.status;
  const label = labels[status];
  return <button type="button" className="agenda-item agenda-case" onClick={() => openCase?.(entry.id)}>
    <span><strong>{entry.name}</strong><small>{serviceInfo(entry.service)?.title ?? entry.service}</small>
      <span className={'agenda-status ' + status}>{label}</span></span><ChevronRight size={17}/>
  </button>;
}

