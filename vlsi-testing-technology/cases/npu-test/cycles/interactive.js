// Recorded SystemC runs only. No interpolation or mixing with the earlier CPI estimate.
(() => {
  const data = /*COUNTERS*/null;
  const group = document.querySelector(".cycle-sweep");
  const [isa,delay] = group.querySelectorAll("select");
  const update = () => {
    const r = data[isa.value], d = delay.value;
    const totals = [r.scalar[4], r.batch[d], r.pack[d]];
    for (const [i,row] of Array.from(group.querySelectorAll("tbody tr")).entries()){
      const n = totals[i];
      const values = [n.toLocaleString("en-US"), (n/36000).toFixed(3),
        Math.round(360e8/n).toLocaleString("en-US"), (totals[0]/n).toFixed(4)+"×"];
      values.forEach((v,k) => row.cells[k+1].textContent = v);
      row.cells[4].classList.toggle("changed", n > totals[0]);
    }
    const best = totals.indexOf(Math.min(...totals));
    group.querySelector(".reading").textContent =
      "这一档用时最少的是"+["CPU 独算","原接口协同","打包协同"][best]+"。"+
      (totals[1]>totals[0] ? "原接口的设备访问开销已抵消计算收益。" : "设备访问越多，增加一拍的影响就越大。");
  };
  for(const s of [isa,delay]){
    s.addEventListener("change",update);
    for (const type of ["keydown","keyup","wheel","touchstart","touchend"])
      s.addEventListener(type,e=>e.stopPropagation());
  }
  update();
})();
