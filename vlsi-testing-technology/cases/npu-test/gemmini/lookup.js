(() => {
  const data = /*DATA*/;
  for(const el of document.querySelectorAll('.gemmini-view')){
    const fields = Array.from(el.querySelectorAll('select'));
    function show(){
      const [site,bit,sa]=fields.map(e=>e.selectedIndex);
      const offset=64*site+2*bit+sa;
      el.querySelectorAll('tbody tr').forEach((tr,i)=>{
        const values=data[128*i+offset];
        tr.querySelectorAll('td').forEach((cell,k)=>{
          cell.textContent=k===7?(values[6]/3.6).toFixed(2)+'%':values[k];
        });
      });
      const [ws,os]=[data[offset],data[offset+128]];
      el.querySelector('.reading').textContent='第 '+bit+' 位固定为 '+sa+'，数字 3 的最大绝对分差为 WS '+ws[7].toLocaleString('en-US')+' 分、OS '+os[7].toLocaleString('en-US')+' 分。';
    }
    for(const btn of el.querySelectorAll('button'))btn.onclick=()=>{
      btn.dataset.pick.split(',').forEach((x,i)=>fields[i].selectedIndex=Number(x));show();
    };
    el.addEventListener('change',show);
    for(const evt of ['keydown','click','pointerdown','mousedown','touchstart']) el.addEventListener(evt,e=>e.stopPropagation());
    show();
  }
})();
