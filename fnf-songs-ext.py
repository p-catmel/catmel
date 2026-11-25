import json
import shutil
import re
import os
import sys
from pathlib import Path
from pydub import AudioSegment


songcounter = 0


# ==========================================
# 入力
# ==========================================

while True:
    weekspath = Path(input("weekのデータのフルパスを入力してください: "))

    if not os.path.isdir(weekspath):
        input(
            "weekデータのフルパスがありません。\n"
            "続行するにはなにかキーを押してください…"
        )
        continue

    break


while True:
    songspath = Path(input("songのデータのフルパスを入力してください: "))

    if not os.path.isdir(songspath):
        input(
            "songデータのフルパスがありません。\n"
            "続行するにはなにかキーを押してください…"
        )
        continue

    break


while True:
    musicpass = Path(input("移動先フォルダのフルパスを入力してください: "))

    if not os.path.isdir(musicpass):
        input(
            "移動先フォルダがありません。作成してください。\n"
            "続行するにはなにかキーを押してください…"
        )
        continue

    break


while True:
    try:
        direct = int(
            input(
                "instだけなら1、voiceだけなら2、"
                "フォルダごと持ってく場合は3、"
                "instとvoiceを一つのファイルにするなら4を押してください: "
            )
        )
    except ValueError:
        continue

    if direct in (1, 2, 3, 4):
        break


replace = input(
    "フォルダ名に入っていたらスペースに置き換える文字は？\n"
    "（なければそのままEnterキーを押してください）: "
)


if direct == 1:
    temp2 = "instのみ抽出"
elif direct == 2:
    temp2 = "voiceのみ抽出"
elif direct == 3:
    temp2 = "フォルダごと持っていく"
else:
    temp2 = "instとvoiceを一つのファイルにする"


ok = input(
    f"----------------\n"
    f"移動先のフルパス: {musicpass}\n"
    f"もってきかた: {temp2}\n"
    f"フォルダ名に入っていたらスペースに置き換える文字: {replace}\n"
    f"取り消す場合はNキーを押してください。\n"
    f"> "
)


if ok.lower() == "n":
    sys.exit("処理をキャンセルしました。")


print("\n========================================")
print("入力完了")
print(f"weekspath : {weekspath}")
print(f"songspath : {songspath}")
print(f"musicpass : {musicpass}")
print(f"direct    : {direct}")
print(f"replace   : {replace!r}")
print("========================================\n")


# ==========================================
# songsfor
# ==========================================

def songsfor(s, songspath, musicpass):
    global direct

    found = False

    print(f"\n[曲処理開始] {s}")

    for fp in songspath.iterdir():

        if not fp.is_dir():
            continue

        fpname = fp.name

        # ----------------------------------
        # フォルダ名の置換
        # ----------------------------------

        if replace:
            pattern = f"{re.escape(replace)}(?!(side))"
            nom = re.sub(
                pattern,
                " ",
                fpname,
                flags=re.IGNORECASE
            )
        else:
            nom = fpname

        # 大文字小文字を無視して比較
        if nom.strip().casefold() != str(s).strip().casefold():
            continue

        found = True

        print(f"  曲フォルダ発見: {fp}")

        # ----------------------------------
        # フォルダごと
        # ----------------------------------

        if direct == 3:

            output = musicpass / f"---{songcounter}-{fpname}"

            print(f"  フォルダコピー: {output}")

            shutil.copytree(
                fp,
                output
            )

            print("  完了")
            return

        # ----------------------------------
        # 音声ファイルを探す
        # ----------------------------------

        instpath = None
        voicepath = None

        for file in fp.iterdir():

            if not file.is_file():
                continue

            print(f"  ファイル発見: {file.name}")

            if file.name.casefold() == "inst.ogg":
                instpath = file

            elif file.name.casefold() == "voices.ogg":
                voicepath = file

        # ----------------------------------
        # instのみ
        # ----------------------------------

        if direct == 1:

            if instpath is None:
                print("  inst.ogg がありません")
                return

            output = musicpass / f"---{songcounter}-{fpname}.ogg"

            shutil.copy(
                instpath,
                output
            )

            print(f"  instコピー完了: {output}")
            return

        # ----------------------------------
        # voiceのみ
        # ----------------------------------

        if direct == 2:

            if voicepath is None:
                print("  voices.ogg がありません")
                return

            output = musicpass / f"---{songcounter}-{fpname}.ogg"

            shutil.copy(
                voicepath,
                output
            )

            print(f"  voiceコピー完了: {output}")
            return

        # ----------------------------------
        # inst + voice
        # ----------------------------------

        if direct == 4:

            # instがない
            if instpath is None:

                print("  inst.ogg がありません")

                if voicepath is not None:
                    print("  voiceしかありません。スキップします。")

                return

            # voiceがない
            if voicepath is None:

                print("  voices.ogg がありません")
                print("  instのみ抽出します…")

                output = musicpass / f"---{songcounter}-{fpname}.ogg"

                shutil.copy(
                    instpath,
                    output
                )

                print(f"  instコピー完了: {output}")
                return

            # ----------------------------------
            # 音声結合
            # ----------------------------------

            try:

                print(f"  inst: {instpath}")
                print(f"  voice: {voicepath}")

                print("  instを読み込んでいます…")
                inst = AudioSegment.from_ogg(instpath)

                print("  voiceを読み込んでいます…")
                voice = AudioSegment.from_ogg(voicepath)

                print(
                    f"  inst長: {len(inst) / 1000:.2f}秒"
                )

                print(
                    f"  voice長: {len(voice) / 1000:.2f}秒"
                )

                print(
                    f"  inst音量: {inst.rms}"
                )

                print(
                    f"  voice音量: {voice.rms}"
                )

                print("  音声を結合しています…")

                mixed = inst.overlay(voice)

                print(
                    f"  結合後長: {len(mixed) / 1000:.2f}秒"
                )

                print(
                    f"  結合後音量: {mixed.rms}"
                )

                output = (
                    musicpass
                    / f"---{songcounter}-{fpname}.ogg"
                )

                print(
                    f"  OGGを書き出しています: {output}"
                )

                mixed.export(
                    output,
                    format="ogg"
                )

                print("  結合完了")

            except Exception as e:

                print("  音声の結合に失敗しました。")
                print(
                    f"  エラーの種類: {type(e).__name__}"
                )
                print(
                    f"  エラー内容: {e}"
                )

            return

    # ----------------------------------
    # 曲フォルダが無かった
    # ----------------------------------

    if not found:
        print(
            f"  曲フォルダが見つかりませんでした: {s!r}"
        )


# ==========================================
# weeksfor
# ==========================================

def weeksfor(weekspath, songspath, musicpass):

    global songcounter

    print("\n========================================")
    print("weeksfor開始")
    print(f"weekspath: {weekspath}")
    print("========================================\n")

    weeklist = []
    later = []

    # ----------------------------------
    # JSON探し
    # ----------------------------------

    for fp in weekspath.iterdir():

        print(f"weekフォルダ内: {fp}")

        if (
            fp.is_file()
            and fp.suffix.lower() == ".json"
        ):
            print(f"  JSONとして認識: {fp}")
            weeklist.append(fp)

    print(f"\n見つかったJSON: {len(weeklist)}個")

    # ----------------------------------
    # ソート
    # ----------------------------------

    weeklist.sort()

    # ----------------------------------
    # weekから始まらないもの
    # ----------------------------------

    for l in weeklist[:]:

        if not l.stem.lower().startswith("week"):

            later.append(l)

    for la in later:
        weeklist.remove(la)

    # ----------------------------------
    # 特殊なweekを挿入
    # ----------------------------------

    for la in later:

        while True:

            try:

                howins = int(
                    input(
                        f"{la}という名前のweekが見つかりました。"
                        f"これは何番目のウィークですか? "
                    )
                )

                howins -= 1

                if howins < 0:
                    continue

                if howins > len(weeklist):
                    howins = len(weeklist)

                weeklist.insert(
                    howins,
                    la
                )

                break

            except ValueError:
                continue

    # ----------------------------------
    # 最終的なweek一覧
    # ----------------------------------

    print("\n最終的なweeklist:")

    for i, l in enumerate(
        weeklist,
        start=1
    ):
        print(f"  {i}: {l}")

    # ----------------------------------
    # week処理
    # ----------------------------------

    for l in weeklist:

        print(f"\n--------------------------------")
        print(f"JSONを読み込みます: {l}")
        print("--------------------------------")

        try:

            with open(
                l,
                "r",
                encoding="utf-8"
            ) as f:

                data = json.load(f)

        except Exception as e:

            print("JSON読み込み失敗")
            print(
                f"{type(e).__name__}: {e}"
            )

            continue

        # ----------------------------------
        # songs確認
        # ----------------------------------

        if "songs" not in data:

            print(
                "このJSONにはsongsがありません。"
            )

            continue

        print(
            f"このweekの曲数: "
            f"{len(data['songs'])}"
        )

        # ----------------------------------
        # 曲処理
        # ----------------------------------

        for song in data["songs"]:

            try:
                s = song[0]
            except (IndexError, TypeError):

                print(
                    f"変なsongsデータがあります: "
                    f"{song}"
                )

                continue

            songcounter += 1

            print(
                f"\n曲番号: {songcounter}"
            )
            print(
                f"曲名: {s}"
            )

            songsfor(
                s,
                songspath,
                musicpass
            )


# ==========================================
# weeksなしの場合
# ==========================================

def noweeksfor(musicpass, songspath):

    global songcounter

    songcounter = 0

    print("\nweeksなしで処理します。")

    for fp in songspath.iterdir():

        if not fp.is_dir():
            continue

        fpname = fp.name

        print(f"\n処理中: {fpname}")

        # ----------------------------------
        # フォルダごと
        # ----------------------------------

        if direct == 3:

            output = (
                musicpass
                / f"---{songcounter + 1}-{fpname}"
            )

            shutil.copytree(
                fp,
                output
            )

            songcounter += 1

            print(
                f"コピー完了: {output}"
            )

            continue

        # ----------------------------------
        # 音声ファイルを探す
        # ----------------------------------

        instpath = None
        voicepath = None

        for file in fp.iterdir():

            if not file.is_file():
                continue

            if file.name.casefold() == "inst.ogg":
                instpath = file

            elif file.name.casefold() == "voices.ogg":
                voicepath = file

        # ----------------------------------
        # instのみ
        # ----------------------------------

        if direct == 1:

            if instpath is None:
                continue

            songcounter += 1

            output = (
                musicpass
                / f"---{songcounter}-{fpname}.ogg"
            )

            shutil.copy(
                instpath,
                output
            )

            print(
                f"コピー完了: {output}"
            )

            continue

        # ----------------------------------
        # voiceのみ
        # ----------------------------------

        if direct == 2:

            if voicepath is None:
                continue

            songcounter += 1

            output = (
                musicpass
                / f"---{songcounter}-{fpname}.ogg"
            )

            shutil.copy(
                voicepath,
                output
            )

            print(
                f"コピー完了: {output}"
            )

            continue

        # ----------------------------------
        # inst + voice
        # ----------------------------------

        if direct == 4:

            if instpath is None:
                print(
                    "inst.oggがないのでスキップ"
                )
                continue

            if voicepath is None:

                print(
                    "voices.oggがないので"
                    "instのみ抽出します"
                )

                songcounter += 1

                output = (
                    musicpass
                    / f"---{songcounter}-{fpname}.ogg"
                )

                shutil.copy(
                    instpath,
                    output
                )

                continue

            try:

                inst = AudioSegment.from_ogg(
                    instpath
                )

                voice = AudioSegment.from_ogg(
                    voicepath
                )

                mixed = inst.overlay(
                    voice
                )

                songcounter += 1

                output = (
                    musicpass
                    / f"---{songcounter}-{fpname}.ogg"
                )

                mixed.export(
                    output,
                    format="ogg"
                )

                print(
                    f"結合完了: {output}"
                )

            except Exception as e:

                print(
                    f"音声の結合に失敗: "
                    f"{type(e).__name__}: {e}"
                )


# ==========================================
# 実行
# ==========================================

print("\n========================================")
print("処理開始")
print("========================================\n")


if not os.path.isdir(weekspath):

    print(
        "weekspathが存在しません。"
    )

    ok = input(
        "weeksフォルダがありません。"
        "振り分けせずに移動しますがよろしいですか？\n"
        "中止する場合はNキーを押してください: "
    )

    if ok.lower() == "n":

        sys.exit(
            "weeksフォルダが見つかりませんでした。"
        )

    noweeksfor(
        musicpass,
        songspath
    )

else:

    print(
        "weekspathは存在します。"
    )

    weeksfor(
        weekspath,
        songspath,
        musicpass
    )


print("\n========================================")
print("処理終了")
print(f"最終songcounter: {songcounter}")
print("========================================")

input("Enterキーで終了します…")