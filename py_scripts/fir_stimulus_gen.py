import numpy as np

F_FS_VALUES = [round(i * 0.02, 4) for i in range(1, 25)]

def gen_sin_samples(Amp: float=1000, F_FS: float=0.15, num_samples: int=200, starting_phase: float=0): 
    n = np.arange(num_samples, dtype=np.float64)
    segment = {"Frequency": F_FS, "data": []}
    #round .5 away from zero, turn into an int then mask to ensure 12 assignment 
    x = np.floor(Amp * np.sin(2.0 * np.pi * F_FS * n + starting_phase) + 0.5).astype(int)        
    #limit data to 12 signed fixed point
    assert np.all((x >= -2048) & (x <= 2047)), "Stimulus overflow" 
    segment["data"] = [int(v) for v in x]
    return segment

def stimulus_gen():
    segments = []
    for F_FS in F_FS_VALUES[0:23]:
        segments.append(gen_sin_samples(1000, F_FS))
    segments.append(gen_sin_samples(1000,0.5,200,np.pi/4.0))
    return segments