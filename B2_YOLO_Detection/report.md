[B.2 基于 YOLO 的目标检测全流程实战.md](https://github.com/user-attachments/files/36636179/B.2.YOLO.md)
# B\.2 基于 YOLO 的目标检测全流程实战

# **全局认识**

## 概念

目标检测是计算机视觉中的一项基础任务，目的是同时识别图像中的目标类别，并确定每个目标的位置。模型通常为每个目标输出类别名称、置信度和边界框坐标。与只判断整张图像类别的图像分类不同，目标检测能够在一张图像中同时定位多个目标。

YOLO（You Only Look Once）是一类单阶段目标检测模型。它将整张图像输入神经网络，通过一次前向推理同时预测目标的位置、类别和置信度，因此具有较快的推理速度，适合视频分析、机器人视觉和具身智能系统。

在篮球运动员检测任务中，模型需要识别画面中的每位球员并绘制边界框。检测结果可以进一步用于球员数量统计、视频目标跟踪、场上区域分析和战术行为研究。在机器人系统中，目标检测还可以为后续的跟踪、抓取、避障和运动决策提供目标位置与类别信息。

## 实验概况

- 检测对象：篮球运动员（Player）

- 数据集：Basketball Players，YOLO 格式（来源：[Roboffow Universe](https://universe.roboflow.com/)）

- 数据划分：训练集 160 张，验证集 20 张，测试集 20 张

- 类别数：1

- 类别名称：Player

- 训练模型：Ultralytics YOLOv8n 预训练模型

- 训练环境：Ubuntu 虚拟机，Python 虚拟环境，CPU 训练

- 训练轮数：30 epochs

- 主要权重：best\.pt

- 参考文档：[Ultralytics YOLO 中文文档](https://docs.ultralytics.com/zh)

## 实验流程

目标检测任务的完整过程包括：

1. 获取篮球运动员图像数据集。

2. 使用 Roboflow 等平台完成边界框标注并导出 YOLO 格式。

3. 检查图像、标签和类别编号是否对应。

4. 配置训练集、验证集、测试集路径和类别信息。

5. 使用 YOLOv8n 预训练权重进行微调训练。

6. 使用验证集观察模型训练效果。

7. 使用测试集评估模型的泛化能力。

8. 使用训练得到的 best\.pt 对图片进行推理。

9. 结合 Precision、Recall、mAP 和预测图分析模型的误检与漏检情况。

# 重点步骤知识总结

## 数据集格式

本次实验使用 Ultralytics YOLO 目标检测数据格式。数据集按训练集、验证集和测试集划分，每个部分都有 \`images\` 和 \`labels\` 目录：

```Plain Text
```text
Basketball-Players-Player-200/
├── train/
│   ├── images/
│   └── labels/
├── valid/
│   ├── images/
│   └── labels/
├── test/
│   ├── images/
│   └── labels/
└── data.yaml
```

图像与标签按文件名对应。例如，`train/images/example.jpg` 对应 `train/labels/example.txt`。标签文件每行描述一个目标，格式为：

```Plain Text
class_id x_center y_center width height
//类别编号0 边界框中心点的归一化横坐标 归一化纵坐标 归一化宽度 归一化高度
```

本实验只有 `Player` 一个类别，因此类别编号统一为 `0`。归一化坐标可以适配不同图像分辨率；若图像经过裁剪或增强，边界框也要同步变换。

数据集包含训练集 160 张、验证集 20 张和测试集 20 张图像。

## `data.yaml `配置

实验配置：

```Plain Text
train: train/images
val: valid/images
test: test/images
//train、val 和 test 指定各数据划分的图像目录

nc: 1 //类别数量
names: ['Player'] //按类别编号顺序保存名称
```

原始数据中 `Player` 的类别编号为 `3`，因此需要将标签中的编号统一改为 `0`，并同步设置 `nc: 1` 和 `names: ['Player']`。只改配置而不改标签，会让标签类别编号超出单类数据集的有效范围。

在 Linux 虚拟机中，数据集挂载路径为：

```Plain Text
/mnt/hgfs/Yolo Data/Basketball-Players-Player-200
```

## 训练、验证和预测命令

训练时加载 YOLOv8n 预训练权重，并使用篮球运动员数据进行微调：

```Plain Text
DATA="/mnt/hgfs/Yolo Data/Basketball-Players-Player-200/data.yaml"

yolo detect train \
  model=yolov8n.pt \
  data="$DATA" \
  epochs=30 \
  device=cpu
```

使用训练得到的最佳权重评估测试集：

```Plain Text
MODEL="$HOME/software-training-2026/runs/detect/runs/detect/basketball-player/weights/best.pt"

yolo detect val \
  model="$MODEL" \
  data="$DATA" \
  split=test \
  conf=0.50 \
  device=cpu
```

对测试集图像进行预测并保存结果图：

```Plain Text
yolo detect predict \
  model="$MODEL" \
  source="/mnt/hgfs/Yolo Data/Basketball-Players-Player-200/test/images" \
  conf=0.50 \
  device=cpu \
  save=True \
  project="$HOME/software-training-2026/runs/detect" \
  name=basketball-player-conf050
```

`model` 指定权重，`data` 指定数据配置，`split` 选择验证集或测试集，`source` 指定预测输入，`conf` 设置置信度阈值，`save=True` 保存预测图。测试集适合用于最终评估，尽量不要反复依据测试结果调参。

## 结果文件和指标说明

训练结果目录为：

```Plain Text
/home/yitong-gao/software-training-2026/runs/detect/runs/detect/basketball-player
```

结果文件包括：

- `weights/best.pt`：验证表现较好的模型权重

- `weights/last.pt`：最后一个训练轮次的模型权重

- `results.csv`：各轮训练与验证指标

- `results.svg`：训练结果曲线

- `BoxP_curve.svg`、`BoxR_curve.svg`、`BoxF1_curve.svg`、`BoxPR_curve.svg`：Precision、Recall、F1 和 PR 曲线

- `confusion_matrix.svg`：混淆矩阵

- `val_batch*_labels.jpg`、`val_batch*_pred.jpg`：验证集真实标签和预测结果

测试集在不同置信度阈值下的指标如下：

最终选择 `conf=0.50`，因为 Precision 仍高于 90%，而 Recall 高于 `conf=0.60` 时的结果。

- **Loss** 反映预测与标注之间的差异。结合训练和验证曲线，可以观察收敛情况及过拟合迹象。

- **Precision** 表示预测为球员的框中，实际是球员的比例。较低时通常误检较多。

- **Recall** 表示真实球员中被模型检出的比例。较低时通常漏检较多。

- **IoU** 衡量预测框与真实框的重叠程度。

- **mAP50** 是 IoU 阈值为 0\.50 时的平均精度指标。

- **mAP50\-95** 在多个 IoU 阈值下计算平均精度，定位要求更严格。

本实验中，小目标、遮挡、模糊、画面边缘截断和低光照情况更容易漏检；复杂背景中的观众、裁判或人物局部可能造成误检。

# 问题及解决方案

## 数据集类别编号不一致

### **问题描述**

原始数据集包含多个类别，其中篮球运动员 `Player` 的类别编号为 `3`。本实验只需要检测篮球运动员，如果直接修改 `data.yaml` 中的类别数量，会导致标签编号越界。

### **解决方案**

- 删除标签文件中其他类别的标注行。

- 将原始 `Player` 类别编号从 `3` 修改为 `0`。

- 同步修改 `data.yaml` 配置。

```Plain Text
nc: 1
names: ['Player']
```

检查修改后的标签文件，确保类别编号与配置文件一致。

## Linux 虚拟机无法访问 Windows 数据集

### **问题描述**

数据集保存在 Windows 系统中，而模型训练在 Ubuntu 虚拟机中进行，Linux 无法直接识别 Windows 的磁盘路径。

### **解决方案**

通过 VMware 共享文件夹功能，将 Windows 中的数据集挂载到 Ubuntu 系统，挂载后的路径为：

```Plain Text
/mnt/hgfs/Yolo Data/Basketball-Players-Player-200
```

由于路径中包含空格，运行命令时需要使用双引号包裹完整路径。

## 找不到训练结果曲线

### **问题描述**

训练完成后，尝试打开 `results.png`，系统提示文件不存在。

### **解决方案**

使用以下命令查看训练结果目录中的实际文件。

```Plain Text
ls -lah "$HOME/software-training-2026/runs/detect/runs/detect/basketball-player"
```

发现当前版本生成的训练曲线文件为 `results.svg`，因此使用以下命令打开：

```Plain Text
xdg-open results.svg
```

该命令需要在训练结果目录下执行。通过查看实际输出文件，解决了文件格式与预期不一致的问题。

## 验证集与测试集指标存在差异

### **问题描述**

使用相同模型权重进行默认评估时，测试集的各项指标均低于验证集。

### **原因分析**

- 数据集规模较小，评估结果容易受到个别样本影响。

- 不同数据集之间可能存在目标大小、拍摄角度和背景差异。

- 遮挡、运动模糊及标注质量可能影响检测效果。

### **解决方案**

使用未参与训练的测试图片进行推理，对照真实标注检查检测结果。后续可以通过增加多样化训练样本、补充困难样本标注等方式提高模型的泛化能力。

## 置信度阈值与误检、漏检之间的矛盾

### **问题描述**

置信度阈值较高时，部分真实球员的检测框被过滤，出现漏检现象。降低阈值后，虽然能够找回部分球员，但也可能增加误检。

### **解决方案**

保持模型权重不变，分别设置三个置信度阈值进行实验。

在同一张测试图片 `youtube-15` 中，将置信度阈值从 `0.60` 降低至 `0.50` 后，检测到的球员数量由 6 个增加至 9 个。

综合考虑误检与漏检，最终选择 `conf=0.50`，在 Precision 不低于 90% 的前提下，尽可能提高 Recall。

调整置信度阈值只能改变预测结果的筛选条件，无法直接提高模型本身的识别能力。后续实验应优先在验证集上选择阈值，再使用测试集进行最终评估。

# 心得感悟

目标检测从数据准备到推理输出的完整流程中，步步重要。仅运行一条训练命令并不能完成目标检测：数据集、标签文件、类别编号、data\.yaml、模型训练、验证和推理必须保持一致，任一环节出错都可能让后续结果失去意义。在仅有 160 张训练图的条件下，YOLOv8n 预训练权重提供通用视觉特征，30 轮微调使模型适应篮球场景，也展现了预训练和微调在小数据任务中的作用。

过程中最耗时的是数据配置和环境问题。原始数据包含 9 个类别，Player 的编号是 3；整理成单类数据时，如果只把 data\.yaml 改成 nc: 1 而不同时修改标签，标签中的 3 就会超出合法范围。所以，类别名称和实际标签编号必须一起检查。Linux 虚拟机需要通过 VMware 共享文件夹访问 Windows 上的数据集，路径中的空格也要在命令中正确处理；第一次运行时，由于没有进入虚拟环境，系统报出 ModuleNotFoundError: No module named 'torch'；训练结果实际为 results\.svg、BoxP\_curve\.svg 等 SVG 文件，而非我刚开始查找的 results\.png。通过查看实际目录、激活 \.venv、核对报错和输出文件，逐渐学会了根据证据定位问题，而不是凭猜测反复尝试。环境配置和文件管理虽然不直接属于模型算法，却直接影响实验能否复现。

这次实验也让我理解了 Precision、Recall 和置信度阈值之间的关系。conf=0\.60 时 Precision 为 96\.4%、Recall 为 68\.6%，误检较少，但漏检较多；放宽到 0\.50 后，Precision 为 92\.8%、Recall 为 74\.4%，仍满足 Precision ≥ 90% 的要求；继续降到 0\.40，Recall 虽提高到 78\.2%，但 Precision 降到 88\.4%，已不满足验收目标。最终选择 conf=0\.50，体现“召回优先、精度保底”的取舍：在不突破 Precision 底线的前提下尽量少漏球员。降低阈值只是把更多低分候选框纳入结果，并没有提高模型本身的识别能力。

比较验证集和测试集后，我发现指标会随数据分布变化而产生差异。默认设置下，验证集 mAP50 为 92\.0%、mAP50\-95 为 52\.5%，测试集分别降到 87\.9% 和 47\.8%；测试集只有 20 张图像、156 个实例，样本较小，单个实例的变化也会影响百分比。结合预测图检查，模型在小目标、相互遮挡、运动模糊、边缘截断、光照不足和复杂背景下更容易漏检；观众、裁判等场边人物、人物局部和背景中的人形区域则可能造成误检。即使在 conf=0\.50 下，仍有约 25\.6% 的真实球员未被检出，这说明当前应用的主要问题是漏检，也说明模型指标必须和实际预测结果、具体应用场景结合分析。

这次实验的最大收获，是从“模型跑通”进一步转向关注数据是否可信、指标是否符合约定、结果是否有证据、应用是否合适，初步建立了目标检测的工程意识。



