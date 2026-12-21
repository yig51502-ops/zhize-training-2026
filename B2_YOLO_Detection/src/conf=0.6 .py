yolo detect predict \
  model="$HOME/software-training-2026/runs/detect/runs/detect/basketball-player/weights/best.pt" \
  source="/mnt/hgfs/Yolo Data/Basketball-Players-Player-200/test/images" \
  conf=0.60 device=cpu save=True \
  project="$HOME/software-training-2026/runs/detect" \
  name=basketball-player-conf060
