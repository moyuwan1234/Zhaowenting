# 31种统计图形｜原创原理图册

本图册是在[教师31种图表目录](https://github.com/fengbaifan/Infographic-Style-Repository/tree/main/04-统计图形分析)基础上的独立研究，不复制教师图稿，也不将自己的教学代码称为RAWGraphs实现。

- 每种图形均包含一个独立SVG（左：正确表达；右：明示误用），一份同源数据CSV、一份机制和应用分析。
- 31种图形按6个课程类别归档，31份CSV共284条教学模拟记录（含层级/边/聚合等不同粒度，不可跨文件汇总为调查样本）。
- 面积、角度、路径宽度、分箱、分布、层级和流程守恒等由生成程序进行62项断言（含31项CSV结构检查），图册在Noto Sans CJK SC环境中全部渲染审阅。其余感知效能需要真实读者验证。
- 图形属于原创统计教学对照，不是真实调查图、老师案例复刻或第三方软件运行截图。复杂空间/统计图明确注明独立算法的适用边界。

## 图册导航

### 01-分类比较

|编号|图表|原理与反例|数据|
|---|---|---|---|
|01|[基础柱状图](./01-分类比较/01-barchart/原理与对照.md)|[SVG](./01-分类比较/01-barchart/原理与反例.svg)|[CSV](./01-分类比较/01-barchart/示例数据.csv)|
|02|[分组柱状图](./01-分类比较/02-barchartmultiset/原理与对照.md)|[SVG](./01-分类比较/02-barchartmultiset/原理与反例.svg)|[CSV](./01-分类比较/02-barchartmultiset/示例数据.csv)|
|03|[堆叠柱状图](./01-分类比较/03-barchartstacked/原理与对照.md)|[SVG](./01-分类比较/03-barchartstacked/原理与反例.svg)|[CSV](./01-分类比较/03-barchartstacked/示例数据.csv)|
|04|[饼图](./01-分类比较/04-piechart/原理与对照.md)|[SVG](./01-分类比较/04-piechart/原理与反例.svg)|[CSV](./01-分类比较/04-piechart/示例数据.csv)|

### 02-多维关系

|编号|图表|原理与反例|数据|
|---|---|---|---|
|05|[气泡图／散点图](./02-多维关系/05-bubblechart/原理与对照.md)|[SVG](./02-多维关系/05-bubblechart/原理与反例.svg)|[CSV](./02-多维关系/05-bubblechart/示例数据.csv)|
|06|[矩阵图／热力气泡矩阵](./02-多维关系/06-matrixplot/原理与对照.md)|[SVG](./02-多维关系/06-matrixplot/原理与反例.svg)|[CSV](./02-多维关系/06-matrixplot/示例数据.csv)|
|07|[六边形分箱图](./02-多维关系/07-hexagonalBinning/原理与对照.md)|[SVG](./02-多维关系/07-hexagonalBinning/原理与反例.svg)|[CSV](./02-多维关系/07-hexagonalBinning/示例数据.csv)|
|08|[等高线密度图](./02-多维关系/08-contourPlot/原理与对照.md)|[SVG](./02-多维关系/08-contourPlot/原理与反例.svg)|[CSV](./02-多维关系/08-contourPlot/示例数据.csv)|
|09|[凸包散点图](./02-多维关系/09-convexHull/原理与对照.md)|[SVG](./02-多维关系/09-convexHull/原理与反例.svg)|[CSV](./02-多维关系/09-convexHull/示例数据.csv)|
|10|[沃罗诺伊图](./02-多维关系/10-voronoidiagram/原理与对照.md)|[SVG](./02-多维关系/10-voronoidiagram/原理与反例.svg)|[CSV](./02-多维关系/10-voronoidiagram/示例数据.csv)|
|11|[平行坐标图](./02-多维关系/11-parallelcoordinates/原理与对照.md)|[SVG](./02-多维关系/11-parallelcoordinates/原理与反例.svg)|[CSV](./02-多维关系/11-parallelcoordinates/示例数据.csv)|
|12|[雷达图](./02-多维关系/12-radarchart/原理与对照.md)|[SVG](./02-多维关系/12-radarchart/原理与反例.svg)|[CSV](./02-多维关系/12-radarchart/示例数据.csv)|
|13|[斜率图](./02-多维关系/13-slopechart/原理与对照.md)|[SVG](./02-多维关系/13-slopechart/原理与反例.svg)|[CSV](./02-多维关系/13-slopechart/示例数据.csv)|

### 03-统计分布

|编号|图表|原理与反例|数据|
|---|---|---|---|
|14|[箱线图](./03-统计分布/14-boxplot/原理与对照.md)|[SVG](./03-统计分布/14-boxplot/原理与反例.svg)|[CSV](./03-统计分布/14-boxplot/示例数据.csv)|
|15|[小提琴图](./03-统计分布/15-violinplot/原理与对照.md)|[SVG](./03-统计分布/15-violinplot/原理与反例.svg)|[CSV](./03-统计分布/15-violinplot/示例数据.csv)|
|16|[蜂群图](./03-统计分布/16-beeswarm/原理与对照.md)|[SVG](./03-统计分布/16-beeswarm/原理与反例.svg)|[CSV](./03-统计分布/16-beeswarm/示例数据.csv)|

### 04-时间进程

|编号|图表|原理与反例|数据|
|---|---|---|---|
|17|[折线图](./04-时间进程/17-linechart/原理与对照.md)|[SVG](./04-时间进程/17-linechart/原理与反例.svg)|[CSV](./04-时间进程/17-linechart/示例数据.csv)|
|18|[河流图](./04-时间进程/18-streamgraph/原理与对照.md)|[SVG](./04-时间进程/18-streamgraph/原理与反例.svg)|[CSV](./04-时间进程/18-streamgraph/示例数据.csv)|
|19|[凹凸排名图](./04-时间进程/19-bumpchart/原理与对照.md)|[SVG](./04-时间进程/19-bumpchart/原理与反例.svg)|[CSV](./04-时间进程/19-bumpchart/示例数据.csv)|
|20|[地平线图](./04-时间进程/20-horizongraph/原理与对照.md)|[SVG](./04-时间进程/20-horizongraph/原理与反例.svg)|[CSV](./04-时间进程/20-horizongraph/示例数据.csv)|
|21|[甘特图](./04-时间进程/21-ganttChart/原理与对照.md)|[SVG](./04-时间进程/21-ganttChart/原理与反例.svg)|[CSV](./04-时间进程/21-ganttChart/示例数据.csv)|

### 05-层级结构

|编号|图表|原理与反例|数据|
|---|---|---|---|
|22|[矩形树图](./05-层级结构/22-treemap/原理与对照.md)|[SVG](./05-层级结构/22-treemap/原理与反例.svg)|[CSV](./05-层级结构/22-treemap/示例数据.csv)|
|23|[沃罗诺伊树图](./05-层级结构/23-voronoitreemap/原理与对照.md)|[SVG](./05-层级结构/23-voronoitreemap/原理与反例.svg)|[CSV](./05-层级结构/23-voronoitreemap/示例数据.csv)|
|24|[旭日图](./05-层级结构/24-sunburst/原理与对照.md)|[SVG](./05-层级结构/24-sunburst/原理与反例.svg)|[CSV](./05-层级结构/24-sunburst/示例数据.csv)|
|25|[圆堆积图](./05-层级结构/25-circlepacking/原理与对照.md)|[SVG](./05-层级结构/25-circlepacking/原理与反例.svg)|[CSV](./05-层级结构/25-circlepacking/示例数据.csv)|
|26|[线性树状图](./05-层级结构/26-dendrogram/原理与对照.md)|[SVG](./05-层级结构/26-dendrogram/原理与反例.svg)|[CSV](./05-层级结构/26-dendrogram/示例数据.csv)|
|27|[放射状树状图](./05-层级结构/27-circularDendrogram/原理与对照.md)|[SVG](./05-层级结构/27-circularDendrogram/原理与反例.svg)|[CSV](./05-层级结构/27-circularDendrogram/示例数据.csv)|

### 06-网络流向

|编号|图表|原理与反例|数据|
|---|---|---|---|
|28|[桑基图](./06-网络流向/28-sankeydiagram/原理与对照.md)|[SVG](./06-网络流向/28-sankeydiagram/原理与反例.svg)|[CSV](./06-网络流向/28-sankeydiagram/示例数据.csv)|
|29|[冲积图](./06-网络流向/29-alluvialdiagram/原理与对照.md)|[SVG](./06-网络流向/29-alluvialdiagram/原理与反例.svg)|[CSV](./06-网络流向/29-alluvialdiagram/示例数据.csv)|
|30|[弦图](./06-网络流向/30-chorddiagram/原理与对照.md)|[SVG](./06-网络流向/30-chorddiagram/原理与反例.svg)|[CSV](./06-网络流向/30-chorddiagram/示例数据.csv)|
|31|[弧长图](./06-网络流向/31-arcdiagram/原理与对照.md)|[SVG](./06-网络流向/31-arcdiagram/原理与反例.svg)|[CSV](./06-网络流向/31-arcdiagram/示例数据.csv)|

## 可复现性
[生成脚本](./生成脚本.py) · [依赖版本](./requirements.txt) · [程序检查记录](./manifest.json)

安装依赖及 Noto Sans CJK SC 字体后，在此目录运行 `python 生成脚本.py <输出目录>`。脚本使用固定随机种子（分箱和密度图）及显式教学数据，输出可编辑文字SVG、CSV、分析文件与本地PNG预览。未对RAWGraphs图表逐一实测，不保证与其默认参数一致。

## 独立研究结论
1. 先确认数据粒度及实际读图任务；先确定比例尺和映射通道，再选择视觉形式。
2. 对称或装饰性布局不构成数据权重；面积、圆心角、粗细及流带必须按适用公式校准。
3. 零值、未知值、类别和真实时间须显式区分，避免用视觉连贯性伪造关系。
4. 原著人物档案优先保证来源、分类、查找与统计一致，复杂图表只在具有合法字段和真实量化任务时采用。
