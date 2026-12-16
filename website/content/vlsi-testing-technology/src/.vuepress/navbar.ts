import { navbar } from "vuepress-theme-hope";

export default navbar([
  {
    text: "首页",
    link: "/",
    icon: "home",
    activeMatch: "^/$",
  },
  {
    text: "教学计划",
    link: "/plan/",
    icon: "calendar",
    activeMatch: "^/plan/",
  },
  {
    text: "课程章节",
    link: "/#course-chapters",
    icon: "book",
  },
  {
    text: "实际案例 · NPU",
    link: "/#npu-case",
  },
  {
    text: "期末要求",
    link: "/final/",
  },
  {
    text: "参考资料",
    link: "/references/",
    icon: "link",
    activeMatch: "^/references/",
  },
]);
