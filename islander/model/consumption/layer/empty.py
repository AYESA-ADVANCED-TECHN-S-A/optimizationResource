import torch


class EmptyLayer:
    def __init__(self):
        pass

    def __call__(self, x):
        return torch.empty(0)

    @staticmethod
    def forward(x):
        return torch.empty(0)
