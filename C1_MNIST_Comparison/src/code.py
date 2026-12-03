from torchvision import datasets, transforms
from torch.utils.data import DataLoader

train_set = datasets.MNIST(
    root="./data",
    train=True,
    download=True,
    transform=transforms.ToTensor(),
)
train_loader = DataLoader(train_set, batch_size=64, shuffle=True)

images, labels = next(iter(train_loader))
print(images.shape, labels.shape)

'''torch.Size([64, 1, 28, 28]) torch.Size([64])'''

from torch import nn

mlp = nn.Sequential(
    nn.Flatten(start_dim=1),  # [64, 1, 28, 28]   [64, 784]
    nn.Linear(784, 128),      #  [64, 128]
    nn.ReLU(),               # 形状不变
    nn.Linear(128, 10),       #  [64, 10]
)

x = images
for layer in mlp:
    x = layer(x)
    print(type(layer).__name__, x.shape)

'''torch.Size([64, 1, 28, 28]) torch.Size([64])
Flatten torch.Size([64, 784])
Linear torch.Size([64, 128])
ReLU torch.Size([64, 128])
Linear torch.Size([64, 10])'''

from torch.optim import Adam

loss_fn = nn.CrossEntropyLoss()
optimizer = Adam(mlp.parameters(), lr=0.001)

mlp.train()
optimizer.zero_grad()
logits = mlp(images)           # 前向传播
loss = loss_fn(logits, labels) # 损失计算
loss.backward()               # 反向传播
optimizer.step()              # 参数更新

print("本批次 Loss：", loss.item())

'''orch.Size([64, 1, 28, 28]) torch.Size([64])
Flatten torch.Size([64, 784])
Linear torch.Size([64, 128])
ReLU torch.Size([64, 128])
Linear torch.Size([64, 10])
本批次 Loss： 2.3066091537475586'''

mlp.train()
total_loss = 0.0
total_samples = 0

for images, labels in train_loader:
    optimizer.zero_grad()
    logits = mlp(images)
    loss = loss_fn(logits, labels)
    loss.backward()
    optimizer.step()

    batch_size = images.size(0)
    total_loss += loss.item() * batch_size
    total_samples += batch_size

print("本轮平均 Loss：", total_loss / total_samples)

'''torch.Size([64, 1, 28, 28]) torch.Size([64])
Flatten torch.Size([64, 784])
Linear torch.Size([64, 128])
ReLU torch.Size([64, 128])
Linear torch.Size([64, 10])
本批次 Loss： 2.3181164264678955
本轮平均 Loss： 0.34045020683606464'''

import torch

test_set = datasets.MNIST(
    root="./data",
    train=False,               # 加载测试集
    download=True,
    transform=transforms.ToTensor(), 
)
test_loader = DataLoader(test_set, batch_size=64, shuffle=False)

mlp.eval()
correct = 0
total = 0

with torch.no_grad():
    for images, labels in test_loader:
        logits = mlp(images)
        predictions = logits.argmax(dim=1)
        correct += (predictions == labels).sum().item()
        total += labels.size(0)

print(f"测试准确率：{correct / total:.2%}")


'''torch.Size([64, 1, 28, 28]) torch.Size([64])
Flatten torch.Size([64, 784])
Linear torch.Size([64, 128])
ReLU torch.Size([64, 128])
Linear torch.Size([64, 10])
本批次 Loss： 2.315969705581665
本轮平均 Loss： 0.3383009404579798
测试准确率：94.26%'''


