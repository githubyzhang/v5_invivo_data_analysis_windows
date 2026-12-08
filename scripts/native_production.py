"""Native production calibration/time helpers; historical reviewers remain frozen."""
import numpy as np

FS = 10080
UV_PER_COUNT = -0.6103515625

def validate_contract(config, settings):
    if config['data_dtype'] != 'int16' or config['channel_order'] != 'package_source_ascending':
        raise ValueError('Production requires source-ordered native int16')
    if not (config['nominal_fs_hz'] == config['physical_fs_hz'] == settings['fs'] == FS):
        raise ValueError('Production sorter and physical clocks must both be 10080 Hz')
    if settings['scale'] != -UV_PER_COUNT or settings['shift'] is not None or config['invert_sign'] is not True:
        raise ValueError('Production requires calibrated counts with one sign inversion')

def seconds(samples):
    return np.asarray(samples) / FS

def rate(events, exposure_samples):
    if exposure_samples <= 0:
        raise ValueError('Positive exposure required')
    return events * FS / exposure_samples

def second_edges(n):
    if n <= 0:raise ValueError('Positive sample count required')
    return np.r_[np.arange(0,n,FS,dtype=np.int64),n]

def short_isi(times, milliseconds):
    if milliseconds <= 0:raise ValueError('Positive interval required')
    times=np.asarray(times)
    if np.any(np.diff(times)<0):raise ValueError('Sorted sample indices required')
    return np.diff(times) < milliseconds * FS / 1000

def waveforms(raw, times, channels):
    """Complete 201-sample windows in input microvolts; returns selected times."""
    times=np.asarray(times,dtype=np.int64);times=times[(times>=100)&(times<len(raw)-100)]
    channels=np.asarray(channels,dtype=np.int64)
    w=np.asarray(raw[times[:,None]+np.arange(-100,101)][:,:,channels],dtype=np.float32)*np.float32(UV_PER_COUNT)
    w-=np.median(w[:,:70],axis=1)[:,None,:]
    return times,w

def padded_intervals(spans,n,padding=500):
    """Clip and merge half-open sample spans; preserve the audited sample policy."""
    out=[]
    for a,b in sorted((max(0,int(a)-padding),min(n,int(b)+padding)) for a,b in spans):
        if not 0<=a<b<=n:raise ValueError('Invalid interval')
        if out and a<=out[-1][1]:out[-1][1]=max(out[-1][1],b)
        else:out.append([a,b])
    return np.asarray(out,dtype=np.int64).reshape(-1,2)
