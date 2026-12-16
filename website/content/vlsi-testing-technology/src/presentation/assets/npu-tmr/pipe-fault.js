(() => {
  const data = [[343, 2594], [343, 2596], [343, 3141], [343, 3143], [343, 2698], [343, 2700], [342, 2734], [341, 2640], [324, 2674], [225, 2836], [37, 2838], [35, 2648], [11, 4090], [46, 3675], [47, 3581], [108, 3903], [343, 2594], [343, 2596], [343, 3141], [343, 3143], [343, 2698], [343, 2700], [342, 2734], [344, 2575], [344, 2577], [344, 2579], [344, 2581], [344, 2583], [344, 2585], [344, 2587], [344, 2589], [344, 2591]];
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
