import {api, append, byId, link, rub, run} from './api.js';

function showDecision(result) {
  const box = byId('verdict');
  box.replaceChildren();
  box.hidden = false;
  box.classList.toggle('bad', !result.approved);
  append(box, 'h3', result.approved ? 'Выплата одобрена' : 'Отказ в выплате');
  append(box, 'div', rub(result.amount), 'amount');
  for (const item of result.citations) {
    append(box, 'blockquote', 'Пункт ' + item.clause + '. «' + item.text + '»');
  }
  link(box, 'Оценить объяснение', '/ui/metrics.html?event=' + result.id);
}

async function setupClaim() {
  const options = await api('/options');
  byId('policy').value = new URLSearchParams(location.search).get('policy') || '';
  for (const [key, label] of Object.entries(options.events)) byId('event').add(new Option(label, key));
  byId('day').value = byId('day').max = options.today;
  byId('claim').addEventListener('submit', event => {
    event.preventDefault();
    byId('verdict').hidden = true;
    run(async () => {
      showDecision(await api('/events/claim', 'POST', {
        policy_id: byId('policy').value.trim(), event: byId('event').value,
        date: byId('day').value, damage: byId('damage').valueAsNumber
      }));
    }, event.submitter);
  });
}

function showMetrics(data) {
  const panel = byId('metrics');
  panel.replaceChildren();
  append(panel, 'p', 'События: ' + data.events);
  append(panel, 'p', 'Одобренные выплаты: ' + data.payouts);
  append(panel, 'p', 'Отказы без цитаты: ' + data.denials_without_citation);
  append(panel, 'p', 'Оценки: ' + data.feedback_count);
  append(panel, 'p', 'Понятность по самооценкам: ' + (data.understanding_percent ?? 'пока нет данных')
    + (data.understanding_percent === null ? '' : '%'));
}

async function setupMetrics() {
  showMetrics(await api('/metrics'));
  const eventId = new URLSearchParams(location.search).get('event');
  if (!eventId) return;
  await api('/events/' + encodeURIComponent(eventId));
  byId('feedback').hidden = false;
  byId('feedback').addEventListener('submit', event => {
    event.preventDefault();
    run(async () => {
      showMetrics(await api('/metrics', 'POST', {
        event_id: eventId, understood: byId('understood').value === 'yes',
        score: byId('score').valueAsNumber, feedback: byId('feedbackText').value
      }));
      byId('saved').textContent = 'Оценка сохранена.';
    }, event.submitter);
  });
}

run(document.body.dataset.page === 'claim' ? setupClaim : setupMetrics);
