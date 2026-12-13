from pathlib import Path
import csv
import random

import matplotlib.pyplot as plt
import torch
from torch import nn
from torch.optim import Adam
from torch.utils.data import DataLoader
from torchvision import datasets, transforms


# 1. 实验设置
SEED = 42
BATCH_SIZE = 64
EPOCHS = 5
LEARNING_RATE = 0.001

# 先使用 CPU，方便复现我们目前的学习过程
DEVICE = torch.device("cpu")


def set_seed(seed):
    random.seed(seed)
    torch.manual_seed(seed)


#2. 两种网络
def build_mlp():
    return nn.Sequential(
        nn.Flatten(start_dim=1),  # [N, 1, 28, 28] -> [N, 784]
        nn.Linear(784, 128),      # -> [N, 128]
        nn.ReLU(),
        nn.Linear(128, 10),       # -> [N, 10]
    )


def build_cnn():
    return nn.Sequential(
        nn.Conv2d(1, 8, kernel_size=3),    # -> [N, 8, 26, 26]
        nn.ReLU(),
        nn.MaxPool2d(kernel_size=2),      # -> [N, 8, 13, 13]

        nn.Conv2d(8, 16, kernel_size=3),   # -> [N, 16, 11, 11]
        nn.ReLU(),
        nn.MaxPool2d(kernel_size=2),      # -> [N, 16, 5, 5]

        nn.Flatten(start_dim=1),          # -> [N, 400]
        nn.Linear(16 * 5 * 5, 128),       # -> [N, 128]
        nn.ReLU(),
        nn.Linear(128, 10),              # -> [N, 10]
    )


#3. 检查单张图像的维度流转
def show_shapes(model):
    model.eval()
    x = torch.zeros(1, 1, 28, 28, device=DEVICE)
    print("输入：", tuple(x.shape))

    with torch.no_grad():
        for layer in model:
            x = layer(x)
            print(f"{type(layer).__name__:12s} -> {tuple(x.shape)}")


#4. 训练一轮
def train_one_epoch(model, loader, loss_fn, optimizer):
    model.train()
    total_loss = 0.0
    total_samples = 0

    for images, labels in loader:
        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        optimizer.zero_grad()          # 准备：清空旧梯度
        logits = model(images)         # ① 前向传播
        loss = loss_fn(logits, labels)  # ② 损失计算
        loss.backward()                # ③ 反向传播
        optimizer.step()               # ④ 参数更新

        batch_size = images.size(0)
        total_loss += loss.item() * batch_size
        total_samples += batch_size

    return total_loss / total_samples


# 5. 测试：只评估，不更新参数 
def evaluate(model, loader):
    model.eval()
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(DEVICE)
            labels = labels.to(DEVICE)

            logits = model(images)
            predictions = logits.argmax(dim=1)

            correct += (predictions == labels).sum().item()
            total += labels.size(0)

    return correct / total


#  6. 保存曲线、准确率图和数值记录
def save_results(histories, accuracies, output_dir):
    epochs = range(1, EPOCHS + 1)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    for name, losses in histories.items():
        axes[0].plot(epochs, losses, marker="o", label=name)

    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Mean training loss")
    axes[0].set_title("Training loss comparison")
    axes[0].set_xticks(list(epochs))
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    names = list(accuracies)
    values = [accuracies[name] * 100 for name in names]
    bars = axes[1].bar(names, values, color=["steelblue", "orange"])

    axes[1].set_ylabel("Test accuracy (%)")
    axes[1].set_title(f"Test accuracy after {EPOCHS} epochs")
    axes[1].set_ylim(0, 105)

    for bar, value in zip(bars, values):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            value + 1,
            f"{value:.2f}%",
            ha="center",
        )

    fig.tight_layout()
    figure_path = output_dir / "comparison.png"
    fig.savefig(figure_path, dpi=200)
    plt.close(fig)

    with (output_dir / "training_loss.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["epoch", "MLP_loss", "CNN_loss"])
        for index in range(EPOCHS):
            writer.writerow([
                index + 1,
                histories["MLP"][index],
                histories["CNN"][index],
            ])

    with (output_dir / "test_accuracy.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["model", "test_accuracy"])
        writer.writerows(accuracies.items())

    print(f"\n对比图已保存至：{figure_path.resolve()}")


#7. 主程序
def main():
    output_dir = Path("results")
    output_dir.mkdir(parents=True, exist_ok=True)

    transform = transforms.ToTensor()

    train_set = datasets.MNIST(
        root="./data",
        train=True,
        download=True,
        transform=transform,
    )
    test_set = datasets.MNIST(
        root="./data",
        train=False,
        download=True,
        transform=transform,
    )
    test_loader = DataLoader(
        test_set,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
    )

    print(f"PyTorch 版本：{torch.__version__}")
    print(f"运行设备：{DEVICE}")
    print(f"训练样本：{len(train_set)}；测试样本：{len(test_set)}")

    histories = {}
    accuracies = {}

    for name, builder in [("MLP", build_mlp), ("CNN", build_cnn)]:
        set_seed(SEED)

        # 为两个模型设置相同的训练数据打乱顺序
        generator = torch.Generator().manual_seed(SEED)
        train_loader = DataLoader(
            train_set,
            batch_size=BATCH_SIZE,
            shuffle=True,
            generator=generator,
            num_workers=0,
        )

        model = builder().to(DEVICE)
        loss_fn = nn.CrossEntropyLoss()
        optimizer = Adam(model.parameters(), lr=LEARNING_RATE)

        print(f"\n{name} 单张图片的维度流转：")
        show_shapes(model)

        losses = []
        for epoch in range(1, EPOCHS + 1):
            mean_loss = train_one_epoch(
                model, train_loader, loss_fn, optimizer
            )
            losses.append(mean_loss)
            print(
                f"{name} 第 {epoch}/{EPOCHS} 轮 "
                f"平均 Loss：{mean_loss:.4f}"
            )

        # 固定训练轮数完成后，再进行测试
        accuracy = evaluate(model, test_loader)
        histories[name] = losses
        accuracies[name] = accuracy

        print(f"{name} 最终测试准确率：{accuracy:.2%}")
        torch.save(model.state_dict(), output_dir / f"{name.lower()}.pt")

    print("\n任务书准确率验收：")
    for name, threshold in [("MLP", 0.95), ("CNN", 0.98)]:
        status = "达到" if accuracies[name] > threshold else "未达到"
        print(
            f"{name}：{accuracies[name]:.2%}，"
            f"{status} >{threshold:.0%} 的要求"
        )

    save_results(histories, accuracies, output_dir)


if __name__ == "__main__":
    main()
