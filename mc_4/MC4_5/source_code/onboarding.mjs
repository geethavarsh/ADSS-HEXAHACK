export const steps=['language','login','connect','ptt','transcript'];
export function onboarding(storage, render) {
  let index=0;
  function show(){render(steps[index],index+1,steps.length);}
  function replay(){index=0;show();}
  function next(){if(index<steps.length-1){index++;show();}else{storage.setItem('adss-onboarded','1');render(null,0,steps.length);}}
  if(storage.getItem('adss-onboarded')!=='1') replay();
  return {next,replay};
}
