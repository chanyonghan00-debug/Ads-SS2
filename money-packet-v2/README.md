# Ong Ong Crystal 红包 V2：可爱水晶环绕版

- 刀模、背面、顶部 logo 都沿用 V1（`Ong_Ong_Money_Packet_V1.pdf` 第 1 款）。
- 正面去掉了 V1 的主标语和水晶照片，换成新的 Q 版水晶插画环绕主标语（恐龙蛋、晶洞、手串、水晶球、晶簇、水晶柱、粉晶心、拉长石、铜钱）。
- 5 款的主标语和 V1 相同；每款中间的主角水晶也和 V1 对应（紫晶洞、白水晶、黄水晶、粉晶、拉长石）。
- 正面面板以 V1 虚线为准：86 × 169 mm。

## 文件
- `output/Ong_Ong_Money_Packet_V2_0X_*.pdf`：每款完整刀模稿（矢量 + V1 原图）
- `output/preview_front_*.png`：正面预览
- `output/overview_fronts.png`：5 款正面并排

## 重新生成
需要 Chiron GoRound TC 和 Fredoka 字体（Google Fonts，OFL 授权）、pymupdf 和 Playwright：

```bash
python build.py <V1.pdf> <字体目录> <临时目录> output
```
