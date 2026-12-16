(() => {
  const data = /*DATA*/null;
  const el = document.querySelector(".pipe-fault");
  const select = el.querySelector("select");
  function refresh() {
    const bit = Number(select.value);
    el.querySelectorAll("tbody tr").forEach((row,i)=>{
      const [n,id] = data[16*i+bit];
      const k=id-2561;
      const loc = n===344 && bit>=7 && i===1 ? "全部屏蔽" :
        `行 ${Math.floor(k/320)}，列 ${Math.floor(k/32)%10}，SA${k%2}`;
      const values=[loc,n,(n/3.6).toFixed(2)+"%",n>=342?"通过":"未通过"];
      values.forEach((v,j)=>{
        row.cells[j+1].textContent=v;
        row.cells[j+1].classList.toggle("changed",n<342);
      });
    });
    el.querySelector(".reading").textContent = bit<7 ?
      "该位仍由单份寄存器保存。两种设计的最差成绩相同，都达到 342 张的门槛。" :
      "该位进入表决范围。只要另外两份正确，单副本错误就会被屏蔽，分类回到无故障的 344 张。";
  }
  select.addEventListener("change",refresh);
  select.addEventListener("keydown",e=>e.stopPropagation());
  refresh();
})();
