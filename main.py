import json, os; from urllib.request import Request, urlopen
U = os.getenv("MAKEFUN_ENV_URL")
KV, MATE = 190, 100000
ST, VK, NM = [], [], []
for s in range(32):
 r, f = s >> 2, (s & 3) * 2 + (s >> 2 & 1)
 for dr, df in ((1, -1), (1, 1), (-1, -1), (-1, 1)):
  a, b = r + dr, f + df
  ST += [a * 4 + b // 2 if -1 < a < 8 and -1 < b < 8 else -1]
 NM += [chr(97 + f) + chr(49 + r)]
VK = [KV] * 32
VM = (99, 108, 104, 108, 100, 100, 100, 99, 101, 105, 105, 102, 104, 107, 107, 103, 106, 110, 110, 107, 111, 114, 114, 110, 115, 116, 116, 116, 100, 100, 100, 99)
TT = {}
NODES, STOP, LIMIT, TN = 0, False, 0, 0
def pieces(us):
 while us:
  l = us & -us
  us ^= l
  yield l.bit_length() - 1
def jump(start, s, king, dirs, occ, them, taken, side, out, pth):
 n0 = len(out)
 for d in dirs:
  mid = ST[s * 4 + d]
  land = ST[mid * 4 + d] if mid >= 0 else -1
  if land < 0 or occ >> land & 1 or not them >> mid & 1:
   continue
  t = taken | 1 << mid
  q = pth + [land] if pth else None
  if not king and (land >= 28 if side == 0 else land < 4):
   out.append((start | land << 5 | 1 << 10, t, q))
  else:
   jump(start, land, king, dirs, occ & ~(1 << mid), them & ~(1 << mid), t, side, out, q)
 if len(out) == n0 and taken:
  out.append((start | s << 5, taken, pth))
def gen(P, want=0):
 B, W, K, side = P[:4]
 us, them = (B, W) if side == 0 else (W, B)
 occ, out = us | them, []
 dm = (0, 1) if side == 0 else (2, 3)
 for s in pieces(us):
  jump(s, s, K >> s & 1, (0, 1, 2, 3) if K >> s & 1 else dm, occ & ~(1 << s), them, 0, side, out, [s] if want else None)
 if out: return out
 for s in pieces(us):
  for d in (0, 1, 2, 3) if K >> s & 1 else dm:
   t = ST[s * 4 + d]
   if t >= 0 and not occ >> t & 1:
    cr = 0 if K >> s & 1 else (t >= 28 if side == 0 else t < 4)
    out.append((s | t << 5 | cr << 10, 0, [s, t] if want else None))
 return out
def neg(P, d, a, b, ply):
 global NODES, STOP
 NODES += 1
 if STOP or NODES == LIMIT:
  STOP = True
  return 0
 B, W, K, side, quiet, gply = P
 a0 = a
 if quiet >= 40 or gply >= 400: return 0
 moves = gen(P)
 if not moves: return -MATE + ply
 if d <= 0 and not moves[0][1]:
  mat = tot = 0
  for s in pieces(B | W):
   v = 1 if B >> s & 1 else -1
   q = s if v > 0 else 31 - s
   if K >> s & 1:
    mat += v * KV; tot += v * VK[q]
   else:
    mat += v * 100; tot += v * VM[q]
  sc = tot + int(mat * (24 - (B | W).bit_count()) / 96)
  return sc if side == 0 else -sc
 ent = TT.get(P[:5])
 ttm = ent[2] if ent else -1
 if d > 0 and ent and ent[0] >= d and (not ent[3] or ent[3] == 1 and ent[1] >= b or ent[3] == 2 and ent[1] <= a): return ent[1]
 moves.sort(key=lambda mc: (mc[0] != ttm, -mc[1].bit_count()))
 best, bmv = -MATE - 1, moves[0][0]
 for mv, c, *x in moves:
  fr, to = mv & 31, mv >> 5 & 31
  B2 = B & ~(1 << fr) | 1 << to if side == 0 else B & ~c
  W2 = W & ~c if side == 0 else W & ~(1 << fr) | 1 << to
  K2 = K & ~c
  if K2 >> fr & 1: K2 ^= (1 << fr) | (1 << to)
  elif mv >> 10 & 1: K2 |= 1 << to
  P2 = (B2, W2, K2, side ^ 1, 0 if c else quiet + 1, gply + 1)
  s = -neg(P2, d - 1, -b, -a, ply + 1)
  if STOP: return 0
  if s > best:
   best, bmv = s, mv
   if s > a: a = s
  if a >= b: break
 TT[P[:5]] = (d, best, bmv, (best <= a0) * 2 or (best >= b))
 return best
def post(p, b):
 return json.load(urlopen(Request(U + p, data=json.dumps(b).encode())))
if U:
 while True:
  g = post("/game", {})
  if g["status"] == "done":
   break
  while g["status"] == "your_move":
   f = g["position"].split()
   B = W = K = 0
   for i, ch in enumerate(f[0]):
    B |= (ch in "bB") << i
    W |= (ch in "wW") << i
    K |= (ch in "BW") << i
   P = (B, W, K, 1 - (f[1] == "b"), int(f[2]), g["plies"])
   TT, NODES = {}, 0
   moves = gen(P, 1)
   best, d = moves[0], 1
   while len(moves) > 1 and d < 99:
    LIMIT = (20000, 7000)[TN > 8e6]
    STOP = False
    neg(P, d, -MATE - 1, MATE + 1, 0)
    if STOP: break
    if ent := TT.get(P[:5]):
     best = next((m for m in moves if m[0] == ent[2]), best)
     if ent[1] > 99871:
      break
    d += 1
   g = post("/move", {"game": g["game"], "move": "".join(NM[x] for x in best[2])}); TN += NODES
