// Digits image 67, PE(7,9). The second column contains the eight group sums.
(() => {
  const example = document.querySelector(".npu-trace");
  const rows = Array.from(example.querySelectorAll("tbody tr"));
  const controls = Array.from(example.querySelectorAll("select"));
  const signed16 = n => (n << 16) >> 16;

  function update() {
    const [bit, stuck, width] = controls.map(el => Number(el.value));
    const protectedBit = bit >= 16 - width;
    let score = -1164;
    let activations = 0;
    for (const row of rows) {
      const cells = row.cells;
      const before = signed16(score + Number(cells[1].textContent));
      const faulty = signed16(stuck ? before | (1 << bit) : before & ~(1 << bit));
      // B and C retain the correct word. A alone is faulty.
      score = protectedBit ? before : faulty;
      if (before !== faulty) activations++;
      cells[3].classList.toggle("changed", before !== faulty);
      const diff = score - before;
      [before, faulty, score, diff > 0 ? "+" + diff : diff].forEach((v, i) => {
        cells[i+2].textContent = v;
      });
    }
    const prediction = score > 3022 ? 9 : 5;
    const outcome = score === 2747 ? "全部分数与无故障时一致" :
      prediction === 5 ? "分数改变，分类仍正确" : "分类出错";
    example.querySelector(".reading").textContent =
      "数字 9 得 " + score + " 分，数字 5 得 3022 分。预测为 " + prediction +
      "。故障激活 " + activations + " 次，" + outcome + "。";
  }

  for (const control of controls) control.addEventListener("change", update);
  example.querySelector("button").addEventListener("click", () => {
    controls.forEach((control,i) => {control.value = [9,1,0][i];});
    update();
  });
  // Let the focused inputs consume arrows without also changing slides.
  for (const event of ["keydown","keyup","touchstart","touchend","wheel"]) {
    example.querySelector(".controls").addEventListener(event, e => e.stopPropagation());
  }
  update();
})();
