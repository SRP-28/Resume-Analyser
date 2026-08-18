/**
 * dashboard.js — Dashboard charts and animations
 */

function animateCounter(el, target, duration) {
  duration = duration || 1200;
  let start = 0;
  const step = target / (duration / 16);
  const timer = setInterval(() => {
    start = Math.min(start + step, target);
    el.textContent = Math.round(start);
    if (start >= target) clearInterval(timer);
  }, 16);
}

function buildGauge(canvasId, value, maxVal, color) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      datasets: [{
        data: [0, maxVal],
        backgroundColor: [color, '#222222'],
        borderWidth: 0,
        borderRadius: 4,
        spacing: 1,
      }]
    },
    options: {
      cutout: '78%',
      rotation: -90,
      circumference: 270,
      animation: { duration: 0 },
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      responsive: true,
      maintainAspectRatio: true,
    }
  });
}

function animateGauge(chart, target, maxVal, duration) {
  duration = duration || 1400;
  let start = 0;
  const step = target / (duration / 16);
  const timer = setInterval(() => {
    start = Math.min(start + step, target);
    chart.data.datasets[0].data = [start, maxVal - start];
    chart.update('none');
    if (start >= target) clearInterval(timer);
  }, 16);
}

function atsColor(score) {
  if (score >= 65) return '#22c55e';
  if (score >= 40) return '#f59e0b';
  return '#ef4444';
}

document.addEventListener('DOMContentLoaded', () => {
  // Resume Score
  const rChart = buildGauge('resumeScoreChart', RESUME_SCORE, 100, SCORE_COLOR);
  if (rChart) animateGauge(rChart, RESUME_SCORE, 100, 1400);
  animateCounter(document.getElementById('resumeScoreNum'), RESUME_SCORE, 1400);

  // ATS Score
  const aChart = buildGauge('atsScoreChart', ATS_SCORE, 100, atsColor(ATS_SCORE));
  if (aChart) animateGauge(aChart, ATS_SCORE, 100, 1600);
  animateCounter(document.getElementById('atsScoreNum'), ATS_SCORE, 1600);

  // Overall
  const oChart = buildGauge('overallChart', OVERALL, 100, '#3b82f6');
  if (oChart) animateGauge(oChart, OVERALL, 100, 1800);
  animateCounter(document.getElementById('overallNum'), OVERALL, 1800);

  // Animate progress bars
  requestAnimationFrame(() => {
    document.querySelectorAll('.progress-bar-fill').forEach(bar => {
      bar.style.width = (parseFloat(bar.dataset.width) || 0) + '%';
    });
  });

  // Stagger suggestion cards
  document.querySelectorAll('.suggestion-card').forEach((card, i) => {
    card.style.opacity = '0';
    card.style.transform = 'translateY(8px)';
    card.style.transition = 'all 0.3s ease ' + (i * 0.06) + 's';
    setTimeout(() => {
      card.style.opacity = '1';
      card.style.transform = 'translateY(0)';
    }, 200 + i * 60);
  });
});
