import numpy as np 
def rms_gain(x,y):
    x_rms = np.sqrt(np.mean(np.square(x)))
    y_rms = np.sqrt(np.mean(np.square(y)))
    gain  = x_rms/y_rms
    return [x_rms, y_rms, gain]


def measure(stim_segments, meas_segments):
    