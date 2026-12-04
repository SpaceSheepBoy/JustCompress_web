(() => {
  'use strict';
  const field = document.getElementById('dpi-report');
  const result = document.getElementById('dpi-result');
  const feedback = document.getElementById('dpi-feedback');
  const firstInstall = document.getElementById('dpi-first-install');
  const status = document.getElementById('dpi-feedback-status');
  const campaign = 'dpi-300-export-20261204';
  const visitKey = campaign + '.store';
  const sharedKey = campaign + '.shared';

  function consent() {
    try {
      return navigator.globalPrivacyControl !== true && navigator.doNotTrack !== '1' &&
        localStorage.getItem('spacesheep.analytics.v1') === 'allow';
    } catch { return false; }
  }
  function cameFromGuide() {
    if (!consent()) return false;
    try {
      const time = Number(localStorage.getItem(visitKey));
      return time > 0 && Date.now() >= time && Date.now() - time < 86400000;
    } catch { return false; }
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href]');
    if (!link || !consent()) return;
    const url = new URL(link.href);
    if (url.hostname !== 'apps.apple.com' || url.searchParams.get('ct') !== campaign) return;
    try { localStorage.setItem(visitKey, String(Date.now())); } catch {}
  });

  function reset() {
    feedback.hidden = true;
    firstInstall.checked = false;
    result.textContent = '';
    status.textContent = '';
  }
  field.addEventListener('input', reset);
  document.getElementById('dpi-check-report').addEventListener('click', () => {
    reset();
    const parts = field.value.trim().replace(/\r\n?/g, '\n').split(/\n\s*\n/);
    const rows = parts.length === 3 ? parts[2].split('\n') : [];
    const px = /^(\d+) × (\d+) px → (\d+) × (\d+) px$/.exec(rows[1] || '');
    if (!px || Number(px[1]) <= 0 || Number(px[2]) <= 0 ||
        !/^SHA-256: [a-fA-F0-9]{64}$/.test(rows[rows.length - 1] || '')) {
      result.textContent = 'Copy the full verification report for one exported photo, then try again.';
      return;
    }
    if (px[1] !== px[3] || px[2] !== px[4] ||
        !/^[\d.,]+ × [\d.,]+ mm · 300 × 300 DPI$/.test(rows[2])) {
      result.textContent = 'The report does not show both 300 × 300 DPI and unchanged pixel dimensions. Check the export settings.';
      return;
    }
    field.value = '';
    result.textContent = 'Verified in your report: 300 × 300 DPI. Pixel dimensions stayed at ' + px[1] + ' × ' + px[2] + '.';
    feedback.hidden = !cameFromGuide();
  });
  document.getElementById('dpi-share-result').addEventListener('click', () => {
    if (feedback.hidden || !cameFromGuide()) return;
    if (!firstInstall.checked) {
      status.textContent = 'Confirm your first installation above to share the result.';
      return;
    }
    const client = window.posthog;
    if (!client || !client.__loaded || client.has_opted_out_capturing()) {
      status.textContent = 'Website analytics is unavailable. Your report passed on this device.';
      return;
    }
    if (!localStorage.getItem(sharedKey)) {
      const queued = client.capture('dpi_300_first_export_confirmed', {experiment: campaign, report_check: '300dpi_original_pixels', first_install: 'self_reported'});
      if (!queued) {
        status.textContent = 'The confirmation could not be queued. Your report passed on this device.';
        return;
      }
      localStorage.setItem(sharedKey, '1');
    }
    feedback.hidden = true;
    status.textContent = 'Thank you. Your confirmation was queued in this browser.';
  });
})();
