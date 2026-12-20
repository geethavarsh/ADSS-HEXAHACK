export function applyLanguage(dictionary, language, root=document) {
  if (!dictionary[language]) throw new Error('Unsupported language');
  for (const node of root.querySelectorAll('[data-i18n]')) {
    const key=node.dataset.i18n;
    if (!(key in dictionary[language])) throw new Error(`Missing translation: ${key}`);
    node.textContent=dictionary[language][key];
  }
  root.documentElement.lang=language;
  root.dispatchEvent(new CustomEvent('adss-language',{detail:{language}}));
}
export function showAlert(element, state, dictionary, language) {
  const icons={connected:'✓',disconnected:'○',error:'⚠'};
  if (!(state in icons)) throw new Error('Unknown state');
  element.textContent=icons[state]+' '+dictionary[language][state];
  element.dataset.state=state;
  element.setAttribute('role','status');
}
export async function buzzer(context) {
  await context.resume(); const tone=context.createOscillator(), gain=context.createGain();
  tone.frequency.value=440; gain.gain.value=0.025;
  tone.connect(gain).connect(context.destination); tone.start(); tone.stop(context.currentTime+0.15);
}
