yolo detect predict \
  model="$HOME/software-training-2026/runs/detect/runs/detect/basketball-player/weights/best.pt" \
  source="/mnt/hgfs/Yolo Data/Basketball-Players-Player-200/test/images" \
  conf=0.60 device=cpu save=True \
  project="$HOME/software-training-2026/runs/detect" \
  name=basketball-player-conf060

'''用 conf=0.50 在测试集复核一次'''
yolo detect val \
  model="$HOME/software-training-2026/runs/detect/runs/detect/basketball-player/weights/best.pt" \
  data="/mnt/hgfs/Yolo Data/Basketball-Players-Player-200/data.yaml" \
  split=test conf=0.50 device=cpu
  
  '''用 conf=0.50 对测试集重新生成预测图，作为最终阈值的可视化结果'''
yolo detect predict \
  model="$HOME/software-training-2026/runs/detect/runs/detect/basketball-player/weights/best.pt" \
  source="/mnt/hgfs/Yolo Data/Basketball-Players-Player-200/test/images" \
  conf=0.50 device=cpu save=True \
  project="$HOME/software-training-2026/runs/detect" \
  name=basketball-player-conf050
