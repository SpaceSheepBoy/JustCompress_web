// The three calculators read only numeric inputs on the page.
(() => {
  const box = document.querySelector('[data-calculator]');
  if (!box) return;
  const fields = [...box.querySelectorAll('input')];
  const output = box.querySelector('output');
  const round = (n, digits = 1) => Number(n.toFixed(digits));
  const calculate = {
    dpi([x, y, a, b]) {
      // Match the long edges automatically for portrait or landscape.
      const large = Math.max(x, y), small = Math.min(x, y);
      const long = Math.max(a, b), short = Math.min(a, b);
      const ppi = Math.min(large / long, small / short);
      const keep = [Math.round(short * ppi), Math.round(long * ppi)];
      const removed = 100 * (1 - (short * long * ppi * ppi) / (large * small));
      const crop = removed < 0.01 ? 'The shapes match.' :
        'Filling the paper trims about ' + round(removed) + '% of the image area.';
      const target = [Math.ceil(short * 300), Math.ceil(long * 300)];
      return crop + ' The crop keeps about ' + keep.join(' × ') + ' px at ' +
        round(ppi) + ' PPI. For 300 PPI aim for ' + target.join(' × ') +
        ' px after cropping. ' + (ppi >= 300 ? 'You have enough pixels.' :
        'Try a smaller print or a larger original.');
    },
    'audio-sync'([start, end]) {
      const delta = round(end - start, 2);
      const move = start > 0 ? 'earlier' : 'later';
      const first = start === 0 ? 'The first cue lines up.' :
        'Move the sound ' + Math.abs(start) + ' ms ' + move + ' to line up the first cue.';
      return first + (delta === 0 ? ' Both cues have the same offset. Check the middle too.' :
        ' The last cue would still be ' + Math.abs(delta) + ' ms ' +
        (delta > 0 ? 'late' : 'early') + '. Check a middle cue for gradual drift or a sudden jump.');
    },
    'pdf-compressor'([size, limit]) {
      const bytes = Math.round(limit * 1000000);
      if (size === limit) return 'At the stated limit. Use the exact byte count and check if the form requires a smaller file.';
      if (size < limit) return 'Below the limit by ' + round(limit - size, 3) +
        ' MB. Check the file type and the size of all attachments if the form still rejects it.';
      const reduction = Math.ceil(1000 * (size - limit) / size - 1e-10) / 10;
      return (reduction === 100 ? 'Reduce the file by more than 99.9%' : 'Reduce the file by about ' + reduction + '%') +
        ' to reach ' + bytes.toLocaleString('en-US') + ' bytes. Leave room for rounding and check every page.';
    }
  };
  function update() {
    if (fields.some(el => !el.validity.valid || !Number.isFinite(el.valueAsNumber))) {
      output.textContent = 'Check the highlighted value. ' + fields.find(el => !el.validity.valid).validationMessage;
      return;
    }
    output.textContent = calculate[box.dataset.calculator](fields.map(el => el.valueAsNumber));
  }
  box.addEventListener('input', update);
  box.hidden = false;
  update();
})();
