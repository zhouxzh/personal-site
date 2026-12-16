// QBox guest counts for 360 images. Extra MMIO latency excludes compute.
(() => {
  const root = document.querySelector(".perf-case");
  const controls = Array.from(root.querySelectorAll("select"));
  const counts = {
    arm: [1421648,122908,93980],
    rv64: [1664648,160634,131338],
  };
  const names = ["CPU 独算","原接口","现场打包"];
  const transactions = [0,28010,10250];
  const render = () => {
    const [arch,d,mhz] = controls.map(c => c.value);
    const cycles = counts[arch].map((n,i) => n + (i ? 360 * 136 : 0) + transactions[i] * Number(d));
    const list = root.querySelector(".perf-rows");
    list.replaceChildren();
    cycles.forEach((n,i) => {
      const row = document.createElement("div");
      const label = document.createElement("b");
      label.textContent = names[i];
      const track = document.createElement("div");
      const bar = document.createElement("div");
      bar.style.width = (100*n/Math.max(...cycles))+"%";
      bar.style.background = ["#516b78","#b34a1d","#0d766e"][i];
      track.append(bar);
      const metric = document.createElement("span");
      metric.textContent = (n/360/Number(mhz)).toFixed(2)+" µs/张";
      row.append(label,track,metric);
      list.append(row);
    });
    const best = Math.min(...cycles);
    root.querySelector(".reading").textContent =
      "按以上假设，"+names[cycles.indexOf(best)]+"用时最少，整批吞吐量约 "+
      Math.round(360*Number(mhz)*1e6/best).toLocaleString("zh-CN")+" 张/秒。图中用时为整批均摊值。";
  };
  controls.forEach(c=>c.addEventListener("change",render));
  for(const event of ["keydown","keyup","touchstart","touchend","wheel"])
    root.querySelector(".controls").addEventListener(event,e=>e.stopPropagation());
  render();
})();
