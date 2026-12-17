// The link contains one public quality setting. It never contains a file or a file name.
(() => {
  const quality = document.getElementById('bitrate');
  const copy = document.getElementById('copy-preset');
  const note = document.getElementById('preset-note');
  const field = document.getElementById('preset-fallback');
  const idle = 'Send the setting to someone recording for you. No audio is shared.';
  function reset() {
    field.hidden = true;
    field.value = '';
    note.textContent = idle;
  }
  function loadPreset() {
    const match = /^#quality-(48|64|128|192)k$/.exec(location.hash);
    if (!match || quality.disabled) return;
    quality.value = match[1] + 'k';
    quality.dispatchEvent(new Event('change'));
    note.textContent = 'Shared setting applied. ' + match[1] + ' kbps. Choose your own audio file above.';
    document.documentElement.dataset.audioLayout = 'shared';
  }
  quality.addEventListener('change', reset);
  window.addEventListener('hashchange', loadPreset);
  copy.addEventListener('click', async () => {
    const preset = quality.value;
    if (!/^(48|64|128|192)k$/.test(preset)) return;
    const url = 'https://justcompress.online/compress-audio/#quality-' + preset;
    try {
      await navigator.clipboard.writeText(url);
      if (quality.value !== preset) return;
      field.hidden = true;
      note.textContent = 'Link copied. It shares only the ' + preset.slice(0, -1) + ' kbps setting.';
    } catch {
      if (quality.value !== preset) return;
      field.hidden = false;
      field.value = url;
      field.select();
      note.textContent = 'Copy this link to share the setting. Your audio stays here.';
    }
  });
  loadPreset();
})();
