"""De-rock a quadruped walk cycle: measure per-pose displacement of body control regions, remove the
once-per-cycle (odd-harmonic, half-cycle antisymmetric) part, warp the body with the legs pinned at the ground.
derock.py SRC_DIR idx_list OUT_DIR belly_y ground_y [regions]"""
import sys, json, numpy as np
from scipy import ndimage
src, idx, out = sys.argv[1], eval(sys.argv[2]), sys.argv[3]
belly, ground = int(sys.argv[4]), int(sys.argv[5])
REG = eval(sys.argv[6])  # list of (y0,y1,x0,x1)
K = np.load(src + "/keyed.npy", mmap_mode='r')
F = [np.array(K[i]).astype(np.float32) for i in idx]
N = len(F); assert N % 2 == 0
def prem(k): a = k[..., 3:4] / 255.; return np.concatenate([k[..., :3] * a, k[..., 3:4]], -1)
P = [prem(f) for f in F]
def match(a, b, r, dprev):
    y0, y1, x0, x1 = r; R = a[y0:y1, x0:x1]; best = None
    for dy in range(dprev[1] - 10, dprev[1] + 11):
        for dx in range(dprev[0] - 14, dprev[0] + 15):
            e = np.abs(b[y0 + dy:y1 + dy, x0 + dx:x1 + dx] - R).mean()
            if best is None or e < best[0]: best = (e, dx, dy)
    return best[1], best[2]
# displacement of each region in each pose, chained pose to pose (small steps), relative to pose 0
D = np.zeros((len(REG), N, 2))
for j, r in enumerate(REG):
    for p in range(1, N):
        y0, y1, x0, x1 = r; d0 = D[j, p - 1].astype(int)
        rr = (y0 + d0[1], y1 + d0[1], x0 + d0[0], x1 + d0[0])
        dx, dy = match(P[p - 1], P[p], rr, (0, 0))
        D[j, p] = D[j, p - 1] + (dx, dy)
    # close the loop: drift so that pose N ≡ pose 0
    rr = (r[0] + int(D[j, N - 1, 1]), r[1] + int(D[j, N - 1, 1]), r[2] + int(D[j, N - 1, 0]), r[3] + int(D[j, N - 1, 0]))
    dx, dy = match(P[N - 1], P[0], rr, (0, 0)); drift = D[j, N - 1] + (dx, dy)
    D[j] -= np.outer(np.arange(N) / N, drift)
H = N // 2
corr = np.zeros_like(D)
for p in range(N): corr[:, p] = -(D[:, p] - D[:, (p + H) % N]) / 2
cent = np.array([((r[2] + r[3]) / 2, (r[0] + r[1]) / 2) for r in REG])
yy, xx = np.mgrid[0:F[0].shape[0], 0:F[0].shape[1]].astype(np.float32)
t = np.clip((ground - yy) / (ground - belly), 0, 1); legw = t * t * (3 - 2 * t)
sig = 110.
W = [np.exp(-((xx - c[0]) ** 2 + (yy - c[1]) ** 2) / (2 * sig ** 2)) + 1e-6 for c in cent]
Ws = sum(W)
outF = []
for p in range(N):
    dx = sum(W[j] * corr[j, p, 0] for j in range(len(REG))) / Ws * legw
    dy = sum(W[j] * corr[j, p, 1] for j in range(len(REG))) / Ws * legw
    f = P[p]; o = np.empty_like(f)
    for c in range(4): o[..., c] = ndimage.map_coordinates(f[..., c], [yy - dy, xx - dx], order=1, mode='constant')
    a = o[..., 3:4]; rgb = np.where(a > 0, o[..., :3] / np.maximum(a, 1e-3) * 255., 0)
    outF.append(np.concatenate([np.clip(rgb, 0, 255), a], -1).round().astype(np.uint8))
import os; os.makedirs(out, exist_ok=True)
np.save(out + "/keyed.npy", np.stack(outF))
json.dump({"idx": idx, "D": D.round(1).tolist(), "corr": corr.round(1).tolist()}, open(out + "/derock.json", "w"))
for j in range(len(REG)): print("reg", REG[j], "disp", [tuple(x) for x in D[j].round(0).astype(int)])
for j in range(len(REG)): print("corr", j, [tuple(x) for x in corr[j].round(1)])
