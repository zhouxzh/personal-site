// Recorded SystemC runs only. No interpolation or mixing with the earlier CPI estimate.
(() => {
  const data = {"arm": {"batch": {"1": 310956, "10": 563046, "100": 3083946, "120": 3644146, "251": 7313456, "252": 7341466, "260": 7565546, "271": 7873656, "272": 7901666, "300": 8685946, "4": 394986, "50": 1683446, "90": 2803846, "91": 2831856, "97": 2999916, "98": 3027926}, "pack": {"1": 246508, "10": 338758, "100": 1261258, "120": 1466258, "251": 2809008, "252": 2819258, "260": 2901258, "271": 3014008, "272": 3024258, "300": 3311258, "4": 277258, "50": 748758, "90": 1158758, "91": 1169008, "97": 1230508, "98": 1240758}, "scalar": {"4": 2811248}}, "rv64": {"batch": {"1": 348682, "10": 600772, "100": 3121672, "120": 3681872, "251": 7351182, "252": 7379192, "260": 7603272, "271": 7911382, "272": 7939392, "300": 8723672, "4": 432712, "50": 1721172, "90": 2841572, "91": 2869582, "97": 3037642, "98": 3065652}, "pack": {"1": 283866, "10": 376116, "100": 1298616, "120": 1503616, "251": 2846366, "252": 2856616, "260": 2938616, "271": 3051366, "272": 3061616, "300": 3348616, "4": 314616, "50": 786116, "90": 1196116, "91": 1206366, "97": 1267866, "98": 1278116}, "scalar": {"4": 3054248}}};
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
