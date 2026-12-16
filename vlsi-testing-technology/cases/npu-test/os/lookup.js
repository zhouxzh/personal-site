(() => {
  const data = /*DATA*/;
  for (const el of document.querySelectorAll('.os-view')) {
    const controls = [...el.querySelectorAll('select')];
    const update = () => {
      const [plan,row,col,bank,bit,sa] = controls.map(e=>e.selectedIndex);
      const id = bank*2560 + (row*10+col)*32 + bit*2 + sa;
      const masked = bit >= 16 - [[0,0],[8,9],[10,11]][plan][bank];
      el.querySelectorAll('tbody tr').forEach((tr,j)=>{
        const [active,scores,flips,lost,fixed]=data[j][id];
        const values=[j?45:360,active,...(masked?[0,0,0,0,344]:[scores,flips,lost,fixed,344-lost+fixed])];
        tr.querySelectorAll('td').forEach((cell,i)=>cell.textContent=values[i]);
      });
      el.querySelector('.reading').textContent='故障 '+(id+1)+'　'+(masked?'该位有三份副本。主副本即使被激活，表决后也恢复正常。':'该位未保护。答对张数 = 344 − 由对变错 + 由错变对。');
    };
    el.addEventListener('change',update);
    for(const b of el.querySelectorAll('button')) b.onclick=()=>{
      b.dataset.pick.split(',').forEach((x,i)=>controls[i].selectedIndex=Number(x));
      update();
    };
    for(const evt of ['keydown','click','pointerdown','mousedown','touchstart']) el.addEventListener(evt,e=>e.stopPropagation());
    update();
  }
})();
