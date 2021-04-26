import tensorflow as tf
from tensorflow.keras import layers, losses


class DigitalTwin(tf.keras.models.Model):
    def __init__(self, neurons):
        super(DigitalTwin, self).__init__()
        self.latent_dim = neurons
        self.layers = tf.keras.Sequential([
            layers.Dense(neurons, activation='relu'),
            layers.Dense(neurons // 2, activation='relu'),
            layers.Dense(1, activation='linear'),
        ])

    def call(self, x):
        P = self.layers(x)
        print('Minimum P in forward method =', tf.math.reduce_min(P))
        P = tf.clip_by_value(
            P, 0.0, tf.math.reduce_max(P)
        )

        return P


if __name__ == '__main__':
    x = tf.random.uniform((96, 6))
    model = DigitalTwin(neurons=12)
    P = model(x)
    print('Minimum final P =', tf.math.reduce_min(P))
