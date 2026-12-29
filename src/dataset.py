import os
import cv2
import torch
import pandas as pd
from torch.utils.data import Dataset

from preprocessing.image_preprocessing import preprocess_image


class APTOSDataset(Dataset):

    def __init__(self, csv_file, image_dir):
        self.data = pd.read_csv(csv_file)
        self.image_dir = image_dir

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        row = self.data.iloc[index]

        image_name = row["id_code"] + ".png"
        label = int(row["diagnosis"])

        image_path = os.path.join(self.image_dir, image_name)

        image = preprocess_image(image_path)

        # OpenCV uses H x W x C; PyTorch expects C x H x W
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image = torch.tensor(image, dtype=torch.float32)
        image = image.permute(2, 0, 1)
        image = image / 255.0


        mean = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
        std = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)

        image = (image - mean) / std

        return image, label
