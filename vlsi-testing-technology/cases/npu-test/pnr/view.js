(() => {
  const data = /*DATA*/null;
  const root = document.querySelector(".pnr-view");
  const selector = root.querySelector("select");
  function render() {
    const h = Number(selector.value);
    const [ff,comb,mean,min,seed,front,paths] = data[h];
    root.querySelector(".metrics").textContent =
      `FF ${ff}　COMB ${comb}　平均准确率 ${mean.toFixed(4)}%　最差 ${min} / 360`;
    root.querySelectorAll("tbody tr").forEach((row,i) => {
      const [mhz,ns,route] = paths[i];
      const values = [i+1 === seed ? `${seed} · 中位` : i+1,ns.toFixed(3),route.toFixed(3),
        mhz.toFixed(2),(297/mhz).toFixed(3),Math.round(mhz*1e6/297).toLocaleString("en-US")];
      values.forEach((v,j) => {
        row.cells[j].textContent = v;
        row.cells[j].classList.toggle("changed", i+1 === seed);
      });
    });
    const count = paths.filter(([mhz]) => mhz >= 89.1 && min >= 342).length;
    root.querySelector(".reading").textContent =
      `按中位数判定，H = ${h} ${front ? "在" : "不在"}综合前沿上。三次实现中有 ${count} 次同时满足每秒 30 万张和最差答对 342 张的要求。`;
  }
  selector.addEventListener("change",render);
  selector.addEventListener("keydown",e=>e.stopPropagation());
  render();
})();
