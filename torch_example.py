import torch
from torch import nn


class DigitalTwin(nn.Module):
    def __init__(self, dim, neurons):
        super(DigitalTwin, self).__init__()
        self.layers = nn.Sequential(
            nn.Linear(dim, neurons),
            nn.ReLU(inplace=True),
            nn.Linear(neurons, neurons // 2),
            nn.ReLU(inplace=True),
            nn.Linear(neurons // 2, 1),
        )

    def forward(self, x):
        P = self.layers(x)
        print('Minimum P in forward method =', torch.min(P))
        P[P < 0] = 0.0
        return P


if __name__ == '__main__':
    N = 100
    dim = 6
    neurons = dim * 2
    x = torch.rand((N, dim))
    model = DigitalTwin(dim=dim,
                     neurons=neurons)
    P = model(x)
    print('Minimum final P =', torch.min(P))
