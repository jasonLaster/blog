// Keep the same canvas and camera across native fullscreen and the modal fallback.
export function mountRoomFullscreen(viewer) {
 const button=viewer.querySelector('.room-expand');
 const label=button.querySelector('span');
 const modal=document.createElement('dialog');
 modal.className='room-screen';
 modal.setAttribute('aria-label','Fullscreen room viewer');
 viewer.after(modal);

 function sync(){
  const expanded=modal.open||document.fullscreenElement===viewer;
  button.setAttribute('aria-expanded',String(expanded));
  label.textContent=expanded?'Exit fullscreen':'Fullscreen';
  document.documentElement.classList.toggle('room-expanded',expanded);
  button.focus({preventScroll:true});
 }

 function openModal(){
  // Reserve the original canvas height, including across orientation changes.
  const slot=document.createElement('div');
  slot.className='room-slot';
  viewer.before(slot);
  modal.append(viewer);
  modal.showModal();
  sync();
  modal.addEventListener('close',()=>{
   slot.replaceWith(viewer);
   sync();
   if(button.getBoundingClientRect().top<0||button.getBoundingClientRect().bottom>innerHeight){
    viewer.scrollIntoView({block:'center',behavior:'instant'});
   }
  },{once:true});
 }

 viewer.addEventListener('fullscreenchange',sync);
 button.addEventListener('click',async()=>{
  if(modal.open){modal.close();return;}
  if(document.fullscreenElement===viewer){await document.exitFullscreen();return;}
  if(document.fullscreenEnabled&&viewer.requestFullscreen){
   try{await viewer.requestFullscreen();return;}
   catch{ /* Embedded browsers can decline the native request. */ }
  }
  openModal();
 });
 button.hidden=false;
}
