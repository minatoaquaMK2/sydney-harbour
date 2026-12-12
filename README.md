# Sydney Harbour · 悉尼港日夜

[打开互动网页](https://minatoaquamk2.github.io/sydney-harbour/) · [离线单文件](https://minatoaquamk2.github.io/sydney-harbour/sydney-harbour.html)（另存为 HTML 后双击打开）

一个原生 WebGL 2 / GLSL ES 3.00 像素微缩景观。从达令港、科克尔湾和皮尔蒙特桥，延伸到悉尼海港大桥、歌剧院与环形码头的邮轮。景点间距离经过艺术压缩，不是实地导航图。几何、材质与动画均由程序生成；网页不从网络请求素材。

![悉尼港白昼与夜景](docs/sydney-harbour-day-and-night.png)

## 游览

- 拖动环视、滚轮或双指缩放、双击靠近；点水面触发涟漪，「开桥」启动皮尔蒙特桥的回旋跨。
- 首屏即为完整港湾。底部太阳与月亮切换光照，46 秒导览在夜景全景收尾。
- 右上移轴默认 35%，可调到 0–100%。画质默认固定为标准 1080p，不会因帧率下降自动降到 720p。可手动选择自动调节、流畅 720p 或高清 1440p。播放音乐需点音符，默认不解码，也不自动播放。
- [其他验收视角](docs/darling-harbour-six-views.png)为云端 Chromium 的实际渲染截图。帧率取决于设备，不保证低配设备达到 30 fps。

## 构建

需要 Python 3 与 Node.js；没有 npm 或 CDN 依赖。

```sh
python3 tools/build.py
```

构建在 `dist/` 生成字节相同的 `index.html` 和 `sydney-harbour.html`。构建脚本把本地原创配乐嵌入页面，并用 `node --check` 检查内联脚本。推送到 `main` 后，[GitHub Actions](https://github.com/minatoaquaMK2/sydney-harbour/actions) 构建、上传静态产物并发布到 Pages；PR 只构建，不部署。

- `scene/template.html`：程序化模型、着色器、模拟、运镜和界面。
- `music/player.js`：点击后解码并循环播放。
- `music/harbour-bgm.mp3`：《灯影随潮》，本地生成的原创配乐。若要重新合成音频，可运行 `python3 music/compose.py`，额外需要 NumPy、SciPy 和带 libmp3lame 的 FFmpeg。普通网页构建不需要这些工具。

造型参考：[皮尔蒙特桥](https://www.darlingharbour.com/see-do-stay/pyrmont-bridge-%281%29)、[澳大利亚国家海事博物馆](https://www.sea.museum/en/whats-on/our-fleet/endeavour)、[The Exchange](https://kkaa.co.jp/project/the-exchange/?language=en)、[悉尼歌剧院球面屋顶](https://www.sydneyoperahouse.com/our-story/the-spherical-solution)、[悉尼海港大桥保护管理计划](https://www.transport.nsw.gov.au/system/files/media/documents/2023/sydney-harbour-bridge-conservation-management-plan.pdf)和[海外客运码头](https://www.portauthoritynsw.com.au/media/ymamazab/opt-travel-access-guide.pdf)。
