"""Spectral noise reduction: learn the room noise from the quietest moments, subtract it. In/out: 48 kHz mono f32 wav."""
import sys, subprocess, os
import numpy as np
FF = os.path.expanduser("~/.local/bin/ffmpeg")
src, dst = sys.argv[1], sys.argv[2]
raw = subprocess.run([FF,"-v","error","-i",src,"-map","0:a:0","-ac","1","-ar","48000","-af","highpass=f=85","-f","f32le","-"],capture_output=True,check=True).stdout
x = np.frombuffer(raw, np.float32)
N, H = 2048, 512
win = np.hanning(N)
x = np.pad(x, (N, N))
S = np.array([np.fft.rfft(x[i:i+N]*win) for i in range(0, len(x)-N, H)])
P = np.abs(S)**2
e = P.sum(1)
quiet = (e > np.percentile(e, 1)) & (e < np.percentile(e, 12))
noise = P[quiet].mean(0)
# decision-directed Wiener gain: smooth over time, so no "musical" chirping
G = np.empty_like(P); prev = np.zeros(P.shape[1])
for i in range(len(P)):
    post = P[i] / (noise*1.8 + 1e-12)
    prio = 0.96*prev + 0.04*np.maximum(post-1, 0)
    g = np.maximum(prio/(1+prio), 0.1)        # never remove more than 20 dB
    G[i] = g; prev = g*g*post
k = np.ones(5)/5
G = np.array([np.convolve(g, k, "same") for g in G])
y = np.zeros(len(x)); w = np.zeros(len(x))
for n, i in enumerate(range(0, len(x)-N, H)):
    y[i:i+N] += np.fft.irfft(S[n]*G[n])*win; w[i:i+N] += win**2
y = (y/np.maximum(w, 1e-6))[N:-N].astype(np.float32)
subprocess.run([FF,"-y","-v","error","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_f32le",dst],input=y.tobytes(),check=True)
