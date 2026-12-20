export const locales={en:'en-IN',te:'te-IN',hi:'hi-IN'};
export function chooseVoice(voices, language){
  const locale=locales[language]; if(!locale) throw new Error('Unsupported language');
  return voices.find(v=>v.lang.toLowerCase()===locale.toLowerCase()) || voices.find(v=>v.lang.toLowerCase().split('-')[0]===language) || null;
}
export function speak(text, language, engine=globalThis.speechSynthesis){
  if(!engine || !globalThis.SpeechSynthesisUtterance) return {ok:false,reason:'Speech unavailable'};
  const voice=chooseVoice(engine.getVoices(),language);
  if(!voice) return {ok:false,reason:'Selected language voice unavailable'};
  const utterance=new SpeechSynthesisUtterance(text); utterance.lang=voice.lang; utterance.voice=voice;
  engine.speak(utterance); return {ok:true,reason:'Queued, playback not yet verified'};
}
