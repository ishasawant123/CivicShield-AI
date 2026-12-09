import json
import os
import random

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset, random_split
from torchvision import datasets, models, transforms

random.seed(42)
torch.manual_seed(42)

DATA_DIR = "dataset"
OUT_MODEL = os.path.join("models", "infrastructure_model.pt")
OUT_LABELS = os.path.join("models", "labels.json")
EPOCHS = 8
BATCH = 16

MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]

train_tf = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.6, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(brightness=0.3, contrast=0.3),
    transforms.ToTensor(),
    transforms.Normalize(MEAN, STD),
])
val_tf = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(MEAN, STD),
])


class Subset(Dataset):
    def __init__(self, base, indices, tf):
        self.base, self.indices, self.tf = base, indices, tf

    def __len__(self):
        return len(self.indices)

    def __getitem__(self, i):
        path, label = self.base.samples[self.indices[i]]
        img = self.base.loader(path).convert("RGB")
        return self.tf(img), label


def main():
    base = datasets.ImageFolder(DATA_DIR)
    labels = base.classes
    print("Classes:", labels)
    counts = {c: 0 for c in labels}
    for _, y in base.samples:
        counts[labels[y]] += 1
    print("Images per class:", counts)
    if min(counts.values()) < 20:
        print("WARNING: some classes have fewer than 20 images. Results will be poor.")

    n = len(base)
    idx = list(range(n))
    random.shuffle(idx)
    n_val = max(1, int(n * 0.2))
    val_idx, train_idx = idx[:n_val], idx[n_val:]

    train_dl = DataLoader(Subset(base, train_idx, train_tf), batch_size=BATCH, shuffle=True)
    val_dl = DataLoader(Subset(base, val_idx, val_tf), batch_size=BATCH)

    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
    for p in model.features.parameters():
        p.requires_grad = False
    model.classifier[1] = nn.Linear(model.last_channel, len(labels))

    opt = torch.optim.Adam(model.classifier.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()

    best = 0.0
    for epoch in range(EPOCHS):
        model.train()
        for x, y in train_dl:
            opt.zero_grad()
            loss_fn(model(x), y).backward()
            opt.step()

        model.eval()
        right = 0
        with torch.no_grad():
            for x, y in val_dl:
                right += (model(x).argmax(1) == y).sum().item()
        acc = right / len(val_idx)
        print(f"Epoch {epoch + 1}/{EPOCHS}  validation accuracy: {acc:.1%}")

        if acc >= best:
            best = acc
            model.eval()
            traced = torch.jit.trace(model, torch.randn(1, 3, 224, 224))
            os.makedirs("models", exist_ok=True)
            traced.save(OUT_MODEL)
            with open(OUT_LABELS, "w", encoding="utf-8") as f:
                json.dump(labels, f)

    print(f"\nBest validation accuracy: {best:.1%}")
    print("Saved:", OUT_MODEL, "and", OUT_LABELS)


if __name__ == "__main__":
    main()