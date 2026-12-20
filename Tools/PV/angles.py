# PV: 建設前 / 完成後の比較と全景用のカメラ移動 (同じアングルを 2 回撮る) (2026-09-29)
#   import angles; P.seq(angles.steps(P, "W_after"))
WIDE = [  # (l0, r0, l1, r1)  r = (pitch, yaw)
    ((-41973, -16000, 15000), (-32, 90), (-41973, -12500, 13500), (-32, 90)),        # タイトル画面と同じ向き
    ((3563, -21249, 13020), (-40, 90), (3563, -17500, 11500), (-42, 90)),           # 中央の川と橋
    ((27000, -31000, 20000), (-35, 90), (23000, -27000, 18000), (-36, 95)),         # 東側
    ((35012, 13436, 8200), (-44, 69), (33500, 11500, 7200), (-44, 72)),             # スタート付近
    ((3563, -12000, 7000), (-35, 90), (3563, -52000, 32000), (-33, 90)),            # 大きく引く (S2)
]
SEC = 6.0


def steps(P, name, sec=SEC):
    out = [("rec " + name, lambda: P.rec_start(name), 1.0)]
    for i, (l0, r0, l1, r1) in enumerate(WIDE):
        d = sec + (2.0 if i == len(WIDE) - 1 else 0.0)
        out.append((f"angle {i}", (lambda a=(l0, r0, l1, r1), dd=d: P.cam_move(a[0], a[1], a[2], a[3], dd)), d + 0.5))
    out.append(("stop", P.rec_stop, 0.5))
    out.append(("board camera", P.cam_release, 0.5))
    return out
