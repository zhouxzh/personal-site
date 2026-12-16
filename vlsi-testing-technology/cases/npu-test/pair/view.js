// Every item is an archived pair. Missing frequencies are intentionally not interpolated.
(() => {
  const grid=/*DATA*/null;
  const root=document.querySelector(".pair-view");
  const [a,p]=root.querySelectorAll("select");
  const fmt=n=>Math.round(n).toLocaleString("en-US");
  function update(){
    const [ac,pr,mean,hz,ff,comb,state,front,by,fixed,rate]=grid[17*Number(a.value)+Number(p.value)];
    const n=Math.min(ac,pr);
    const text=[ac,pr,mean.toFixed(4)+"%",(n/3.6).toFixed(2)+"%",ff||"—",comb||"—"];
    root.querySelectorAll("tbody td").forEach((td,i)=>{
      td.textContent=text[i];
      td.classList.toggle("changed",i<2&&text[i]<342);
    });
    const hzLine=root.querySelector(".hz");
    const read=root.querySelector(".reading");
    if(state==="accuracy"){
      hzLine.textContent="最差不足 342 张，未执行布局布线。横线表示未测。";
      read.textContent="未达标。"+(ac<342?"累加器需至少保护高 8 位。":"")+(pr<342?"乘积寄存器需至少保护高 9 位。":"");
    }else{
      hzLine.textContent="三次 Fmax（MHz）　"+hz.map(f=>f.toFixed(2)).join(" / ")+"　最低吞吐量 "+fmt(rate)+" 张/秒";
      read.textContent=state==="timing"?"未达标。至少一次低于 91.5 MHz，无法在三次实现中都达到每秒 30 万张。":
        a.value==="8"&&p.value==="9"?"两项都通过。该组合同时使用最少的 FF 和 COMB。":
        front==="1"?"两项都通过，位于综合前沿。比较高出的性能或准确率是否值得额外的资源。":
        "两项都通过，但被 "+by+" 支配。可切换到该组合，比较资源、准确率与吞吐量。";
    }
  }
  [a,p].forEach(s=>{s.addEventListener("change",update);s.addEventListener("keydown",e=>e.stopPropagation())});
  root.querySelectorAll("button").forEach(b=>b.addEventListener("click",e=>{
    e.stopPropagation();[a.value,p.value]=b.dataset.pair.split("+");update();
  }));
  update();
})();
