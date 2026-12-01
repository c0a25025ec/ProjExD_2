import math
import os
import random
import sys
import pygame as pg
import time


WIDTH, HEIGHT = 1100, 650
# 練習１：辞書の定義
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
    }
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_imgs = get_kk_imgs()  # 移動量タプルとこうかとん画像の辞書
    kk_img = kk_imgs[(0, 0)]  # 最初はキー押下なしの画像
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    # bb_img = pg.Surface((20, 20))  # 空のSurface作成
    # pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円を描く
    # bb_img.set_colorkey((0, 0, 0))  # 黒を透過色に設定
    # bb_rct = bb_img.get_rect()  # 爆弾rectの取得
    bb_imgs, bb_accs = init_bb_imgs()  # 10段階の爆弾Surfaceと加速度のリスト
    bb_img = bb_imgs[0]  # 最初は一番小さい爆弾
    bb_rct = bb_img.get_rect()  # 爆弾rectの取得
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期横座標 
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期縦座標 
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        if kk_rct.colliderect(bb_rct):  # こうかとんrctと爆弾rctが重なったら
            gameover(screen)  # ゲームオーバー関数呼び出し
            return  # ゲームオーバー
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        # 練習１：辞書の呼び出し
        for key,mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横移動量
                sum_mv[1] += mv[1]  # 縦移動量
        kk_rct.move_ip(sum_mv)
        yoko, tate = check_bound(kk_rct)
        if not yoko:  # 横方向にはみ出たら横の移動だけ戻す
            kk_rct.move_ip(-sum_mv[0], 0)
        if not tate:  # 縦方向にはみ出たら縦の移動だけ戻す
            kk_rct.move_ip(0, -sum_mv[1])
        kk_img = kk_imgs[tuple(sum_mv)]  # 飛ぶ方向に応じた画像に切り替える
        screen.blit(kk_img, kk_rct)
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))  # こうかとんの方向へ向きを変える
        stage = min(tmr // 500, 9)  # 500フレームごとに1段階上がる（最大9）
        bb_img = bb_imgs[stage]  # 段階に応じた大きさの爆弾
        bb_rct.width = bb_img.get_rect().width  # 画像に合わせてRectも大きくする
        bb_rct.height = bb_img.get_rect().height
        bb_rct.clamp_ip(screen.get_rect())  # 大きくなって画面外にはみ出た分を戻す
        avx, avy = vx * bb_accs[stage], vy * bb_accs[stage]  # 加速後の速度
        bb_rct.move_ip(avx, avy)
        yoko,tate = check_bound(bb_rct)  # 横か縦のはみ出し判定結果受け取り
        if not yoko:  # 横方向にはみ出ていたら
            vx *= -1  # vxの符号を反転
        if not tate:  # 縦方向にはみ出ていたら
            vy *= -1  # vyの符号を反転
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


# はみ出し判定関数
def check_bound(rct: pg.Rect) -> tuple[bool, bool]: 
    """
    引数：こうかとんRectかばくだんRect (Surfaceではない)
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみ出し判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみ出し判定
        tate = False
    return yoko, tate


# ゲームオーバー関数
def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面（半透明の黒画面，泣いているこうかとん，Game Over）を5秒間表示する
    引数:画面Surface
    戻り値:なし
    """
    black_img = pg.Surface((WIDTH, HEIGHT))  # 黒い矩形Surface
    pg.draw.rect(black_img, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    black_img.set_alpha(200)  # 透明度を設定する（0：透明～255：不透明）

    # 文字の描画
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = WIDTH // 2, HEIGHT // 2
    black_img.blit(txt, txt_rct)

    # 泣いているこうかとんの描画
    cry_img = pg.image.load("fig/8.png")  # 泣いているこうかとん
    cry_rct = cry_img.get_rect()
    cry_rct.center = txt_rct.left - 50, HEIGHT // 2  # 文字の左側
    black_img.blit(cry_img, cry_rct)
    cry_rct.center = txt_rct.right + 50, HEIGHT // 2  # 文字の右側
    black_img.blit(cry_img, cry_rct)

    screen.blit(black_img, [0, 0])
    pg.display.update()  # 時間の設定
    time.sleep(5)  # 5秒間表示する


# 時間とともに爆弾が拡大，加速する
def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    大きさの異なる10段階の爆弾Surfaceと，それに対応する加速度を準備する
    引数：なし
    戻り値：爆弾Surfaceのリスト，加速度のリスト のタプル
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))  # 四隅の黒を透過させる
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


# 飛ぶ方向に従ってこうかとん画像を切り替える。
def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量の合計値タプルと，その向きに回転させたこうかとんSurfaceの辞書を作る
    引数：なし
    戻り値：キーが移動量タプル，値がこうかとんSurfaceの辞書
    """
    kk_img = pg.image.load("fig/3.png")  # 左向きのこうかとん
    kk_flip = pg.transform.flip(kk_img, True, False)  # 右向きのこうかとん
    return {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # キー押下なし
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # 左
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 0.9),  # 左上
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 0.9),  # 左下
        (+5, 0): pg.transform.rotozoom(kk_flip, 0, 0.9),  # 右
        (+5, -5): pg.transform.rotozoom(kk_flip, 45, 0.9),  # 右上
        (+5, +5): pg.transform.rotozoom(kk_flip, -45, 0.9),  # 右下
        (0, -5): pg.transform.rotozoom(kk_flip, 90, 0.9),  # 上
        (0, +5): pg.transform.rotozoom(kk_flip, -90, 0.9),  # 下
    }


# 追従型爆弾
def calc_orientation(org: pg.Rect, dst: pg.Rect,
                     current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    orgから見てdstがある方向へ進むための速度ベクトルを計算する
    引数：org 移動元のRect（爆弾），dst 移動先のRect（こうかとん），
          current_xy 計算前の速度ベクトル
    戻り値：ノルムが√50になるように正規化した速度ベクトル
            （ただし距離が300未満の場合は，慣性として計算前の速度ベクトル）
    """
    x_diff = dst.centerx - org.centerx
    y_diff = dst.centery - org.centery
    norm = math.sqrt(x_diff ** 2 + y_diff ** 2)
    if norm < 300:  # 近すぎる場合はすぐに当たらないよう，向きを変えない
        return current_xy
    return x_diff / norm * math.sqrt(50), y_diff / norm * math.sqrt(50)
if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
