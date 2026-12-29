import json
import shutil
import re
import os
import sys
import unicodedata
from pathlib import Path
from pydub import AudioSegment


songcounter = 0


# ==========================================
# 名前正規化
# ==========================================

def normalize_name(name):
    """
    曲名比較用。

    ・Unicode正規化
    ・大文字小文字を無視
    ・各種ハイフン/ダッシュを無視
    ・スペース類を無視
    ・前後の空白を無視
    """

    name = unicodedata.normalize(
        "NFKC",
        str(name)
    )

    name = name.casefold()

    # 各種ハイフン・ダッシュを除去
    hyphens = {
        "-",
        "‐",   # U+2010
        "-",   # U+2011
        "‒",   # U+2012
        "–",   # U+2013
        "—",   # U+2014
        "―",   # U+2015
        "−",   # U+2212
        "﹘",   # U+FE58
        "﹣",   # U+FE63
        "－",   # U+FF0D
    }

    name = "".join(
        char
        for char in name
        if char not in hyphens
    )

    # スペース・タブなどを全部無視
    name = "".join(
        char
        for char in name
        if not char.isspace()
    )

    return name

# ==========================================
# 譜面JSONを探す
# ==========================================

def find_chart_json(chartsroot, songname):
    """
    想定構成:

    chartsroot/
        曲名/
            曲名.json

    曲フォルダ名・JSON名ともに
    大文字小文字とハイフン類を無視して検索する。
    """

    target = normalize_name(songname)

    if not chartsroot.is_dir():
        return None

    # ----------------------------------
    # 曲フォルダを探す
    # ----------------------------------

    try:
        entries = sorted(
            chartsroot.iterdir(),
            key=lambda p: p.name.casefold()
        )
    except OSError:
        return None

    chartdir = None

    for candidate in entries:

        if not candidate.is_dir():
            continue

        if normalize_name(candidate.name) == target:

            chartdir = candidate
            break

    if chartdir is None:
        return None

    # ----------------------------------
    # JSONを探す
    # ----------------------------------

    try:
        chartfiles = sorted(
            chartdir.iterdir(),
            key=lambda p: p.name.casefold()
        )
    except OSError:
        return None

    for chartfile in chartfiles:

        if not chartfile.is_file():
            continue

        if chartfile.suffix.casefold() != ".json":
            continue

        if normalize_name(
            chartfile.stem
        ) == target:

            return chartfile

    return None


# ==========================================
# 5用
# weekの全JSONから曲名を集める
# ==========================================

def load_week_song_names(weekspath):
    """
    weekspath内の全JSONを読み込み、
    songsに登場する曲名を全部集める。

    weekの順番は一切使用しない。
    """

    week_song_names = set()

    print("\n========================================")
    print("weekデータを確認しています")
    print(f"weekspath: {weekspath}")
    print("========================================\n")

    try:
        weekfiles = sorted(
            weekspath.iterdir(),
            key=lambda p: p.name.casefold()
        )
    except OSError as e:

        print(
            f"weekフォルダの読み込みに失敗しました: {e}"
        )

        return week_song_names

    json_count = 0

    for fp in weekfiles:

        if not fp.is_file():
            continue

        if fp.suffix.casefold() != ".json":
            continue

        json_count += 1

        print(f"JSON確認: {fp}")

        try:

            with open(
                fp,
                "r",
                encoding="utf-8"
            ) as f:

                data = json.load(f)

        except Exception as e:

            print(
                f"  JSON読み込み失敗: "
                f"{type(e).__name__}: {e}"
            )

            continue

        if "songs" not in data:

            print(
                "  songsがないのでスキップ"
            )

            continue

        print(
            f"  songs: {len(data['songs'])}曲"
        )

        for song in data["songs"]:

            try:

                songname = song[0]

            except (
                IndexError,
                TypeError
            ):

                print(
                    f"  変なsongsデータ: {song}"
                )

                continue

            normalized = normalize_name(
                songname
            )

            print(
                f"    week登録名: {songname!r}"
                f" -> {normalized!r}"
            )

            week_song_names.add(
                normalized
            )

    print("\n----------------------------------------")
    print(
        f"読み込んだweek JSON: {json_count}個"
    )
    print(
        f"weekに登場する曲数: "
        f"{len(week_song_names)}曲"
    )
    print("----------------------------------------\n")

    return week_song_names


# ==========================================
# 入力
# ==========================================

while True:

    songspath = Path(
        input(
            "songのデータのフルパスを入力してください: "
        )
    )

    if not songspath.is_dir():

        input(
            "songデータのフルパスがありません。\n"
            "続行するにはなにかキーを押してください…"
        )

        continue

    break


while True:

    musicpass = Path(
        input(
            "移動先フォルダのフルパスを入力してください: "
        )
    )

    if not musicpass.is_dir():

        input(
            "移動先フォルダがありません。作成してください。\n"
            "続行するにはなにかキーを押してください…"
        )

        continue

    break


# ==========================================
# モード選択
# ==========================================

while True:

    try:

        direct = int(
            input(
                "instだけなら1、"
                "voiceだけなら2、"
                "フォルダごと持ってく場合は3、"
                "instとvoiceを一つのファイルにするなら4、"
                "結合のみなら5を押してください: "
            )
        )

    except ValueError:

        continue

    if direct in (1, 2, 3, 4, 5):

        break


# ==========================================
# 5 = 結合のみ
# ==========================================

if direct == 5:

    # ----------------------------------
    # week
    # ----------------------------------

    while True:

        weekspath = Path(
            input(
                "weekのデータのフルパスを入力してください: "
            )
        )

        if not weekspath.is_dir():

            input(
                "weekデータのフルパスがありません。\n"
                "続行するにはなにかキーを押してください…"
            )

            continue

        break


    # ----------------------------------
    # 譜面
    # ----------------------------------

    while True:

        chartsroot = Path(
            input(
                "譜面がいっぱい入っているフォルダの"
                "フルパスを入力してください: "
            )
        )

        if not chartsroot.is_dir():

            input(
                "譜面フォルダがありません。\n"
                "続行するにはなにかキーを押してください…"
            )

            continue

        break


    temp2 = "結合のみ"


    ok = input(
        f"----------------\n"
        f"weekの場所: {weekspath}\n"
        f"songの場所: {songspath}\n"
        f"譜面の親フォルダ: {chartsroot}\n"
        f"出力先: {musicpass}\n"
        f"処理: {temp2}\n"
        f"出力名:\n"
        f"  譜面あり + weekあり  -> 曲名.ogg\n"
        f"  譜面なし + weekあり  -> @曲名.ogg\n"
        f"  譜面あり + weekなし  -> :曲名.ogg\n"
        f"  譜面なし + weekなし  -> @:曲名.ogg\n"
        f"曲名比較: 大文字小文字無視・ハイフン類無視\n"
        f"weekの順番: 使用しない\n"
        f"取り消す場合はNキーを押してください。\n"
        f"> "
    )


    if ok.lower() == "n":

        sys.exit(
            "処理をキャンセルしました。"
        )


# ==========================================
# 1〜4 = 通常モード
# ==========================================

else:

    while True:

        weekspath = Path(
            input(
                "weekのデータのフルパスを入力してください: "
            )
        )

        if not weekspath.is_dir():

            input(
                "weekデータのフルパスがありません。\n"
                "続行するにはなにかキーを押してください…"
            )

            continue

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

        temp2 = "フォルダごと持ってく"

    else:

        temp2 = (
            "instとvoiceを一つのファイルにする"
        )


    ok = input(
        f"----------------\n"
        f"weekの場所: {weekspath}\n"
        f"songの場所: {songspath}\n"
        f"移動先のフルパス: {musicpass}\n"
        f"もってきかた: {temp2}\n"
        f"フォルダ名に入っていたら"
        f"スペースに置き換える文字: {replace}\n"
        f"取り消す場合はNキーを押してください。\n"
        f"> "
    )


    if ok.lower() == "n":

        sys.exit(
            "処理をキャンセルしました。"
        )


# ==========================================
# 入力完了
# ==========================================

print("\n========================================")
print("入力完了")
print(f"songspath : {songspath}")
print(f"musicpass : {musicpass}")
print(f"direct    : {direct}")
print(f"weekspath : {weekspath}")

if direct == 5:
    print(f"chartsroot: {chartsroot}")
else:
    print(f"replace   : {replace!r}")

print("========================================\n")


# ==========================================
# 5 = 結合のみ
# ==========================================

def merge_only(
    songspath,
    weekspath,
    chartsroot,
    musicpass
):

    global songcounter

    songcounter = 0


    # ----------------------------------
    # 全weekの曲名を取得
    # ----------------------------------

    week_song_names = load_week_song_names(
        weekspath
    )


    print("\n========================================")
    print("結合のみモード開始")
    print(f"songspath : {songspath}")
    print(f"weekspath : {weekspath}")
    print(f"chartsroot: {chartsroot}")
    print(f"musicpass : {musicpass}")
    print("week順   : 使用しません")
    print("========================================\n")


    try:

        songfolders = sorted(
            songspath.iterdir(),
            key=lambda p: p.name.casefold()
        )

    except OSError as e:

        print(
            f"songフォルダの読み込みに失敗しました: {e}"
        )

        return


    for fp in songfolders:

        if not fp.is_dir():
            continue


        fpname = fp.name


        print("\n----------------------------------------")
        print(
            f"曲フォルダ: {fp}"
        )
        print("----------------------------------------")


        # ----------------------------------
        # 譜面JSON
        # ----------------------------------

        chartjson = find_chart_json(
            chartsroot,
            fpname
        )


        chart_exists = (
            chartjson is not None
        )


        if chart_exists:

            print(
                f"  譜面: あり"
                f" ({chartjson})"
            )

        else:

            print(
                "  譜面: なし"
            )


        # ----------------------------------
        # week
        # ----------------------------------

        normalized_song = normalize_name(
            fpname
        )


        week_exists = (
            normalized_song
            in week_song_names
        )


        if week_exists:

            print(
                "  week: あり"
            )

        else:

            print(
                "  week: なし"
            )


        # ----------------------------------
        # 出力名
        # ----------------------------------

        if chart_exists and week_exists:

            output_name = (
                f"{fpname}.ogg"
            )

        elif not chart_exists and week_exists:

            output_name = (
                f"@{fpname}.ogg"
            )

        elif chart_exists and not week_exists:

            output_name = (
                f":{fpname}.ogg"
            )

        else:

            output_name = (
                f"@:{fpname}.ogg"
            )


        print(
            f"  出力分類: {output_name}"
        )


        # ----------------------------------
        # 音声ファイル
        # ----------------------------------

        instpath = None
        voicepath = None


        try:

            files = sorted(
                fp.iterdir(),
                key=lambda p: p.name.casefold()
            )

        except OSError as e:

            print(
                f"  曲フォルダの読み込みに失敗: {e}"
            )

            continue


        for file in files:

            if not file.is_file():
                continue


            print(
                f"  ファイル発見: {file.name}"
            )


            if (
                file.name.casefold()
                == "inst.ogg"
            ):

                instpath = file


            elif (
                file.name.casefold()
                == "voices.ogg"
            ):

                voicepath = file


        # ----------------------------------
        # inst確認
        # ----------------------------------

        if instpath is None:

            print(
                "  inst.ogg がありません"
            )

            print(
                "  スキップします"
            )

            continue


        # ----------------------------------
        # voices確認
        # ----------------------------------

        if voicepath is None:

            print(
                "  voices.ogg がありません"
            )

            print(
                "  スキップします"
            )

            continue


        # ----------------------------------
        # 合成
        # ----------------------------------

        try:

            print(
                f"  inst : {instpath}"
            )

            print(
                f"  voice: {voicepath}"
            )


            print(
                "  instを読み込んでいます…"
            )

            inst = AudioSegment.from_ogg(
                instpath
            )


            print(
                "  voiceを読み込んでいます…"
            )

            voice = AudioSegment.from_ogg(
                voicepath
            )


            print(
                f"  inst長: "
                f"{len(inst) / 1000:.2f}秒"
            )

            print(
                f"  voice長: "
                f"{len(voice) / 1000:.2f}秒"
            )


            print(
                f"  inst音量: {inst.rms}"
            )

            print(
                f"  voice音量: {voice.rms}"
            )


            print(
                "  音声を結合しています…"
            )


            mixed = inst.overlay(
                voice
            )


            print(
                f"  結合後長: "
                f"{len(mixed) / 1000:.2f}秒"
            )


            print(
                f"  結合後音量: {mixed.rms}"
            )


            # ----------------------------------
            # 出力
            # ----------------------------------

            output = (
                musicpass
                / output_name
            )


            print(
                f"  OGGを書き出しています: "
                f"{output}"
            )


            mixed.export(
                output,
                format="ogg"
            )


            songcounter += 1


            print(
                "  結合完了"
            )


        except Exception as e:

            print(
                "  音声の結合に失敗しました。"
            )


            print(
                f"  エラーの種類: "
                f"{type(e).__name__}"
            )


            print(
                f"  エラー内容: {e}"
            )


    print("\n========================================")
    print("結合のみモード終了")
    print(
        f"処理成功数: {songcounter}"
    )
    print("========================================")


# ==========================================
# songsfor
# ==========================================

def songsfor(
    s,
    songspath,
    musicpass
):

    global direct

    found = False


    print(
        f"\n[曲処理開始] {s}"
    )


    try:

        songfolders = songspath.iterdir()

    except OSError as e:

        print(
            f"songフォルダの読み込みに失敗: {e}"
        )

        return


    for fp in songfolders:

        if not fp.is_dir():
            continue


        fpname = fp.name


        # ----------------------------------
        # フォルダ名の置換
        # ----------------------------------

        if replace:

            pattern = (
                f"{re.escape(replace)}(?!(side))"
            )


            nom = re.sub(
                pattern,
                " ",
                fpname,
                flags=re.IGNORECASE
            )

        else:

            nom = fpname


        # ----------------------------------
        # 曲名比較
        # ----------------------------------

        if (
            normalize_name(nom)
            != normalize_name(s)
        ):

            continue


        found = True


        print(
            f"  曲フォルダ発見: {fp}"
        )


        # ----------------------------------
        # フォルダごと
        # ----------------------------------

        if direct == 3:

            output = (
                musicpass
                / f"---{songcounter}-{fpname}"
            )


            print(
                f"  フォルダコピー: {output}"
            )


            shutil.copytree(
                fp,
                output
            )


            print(
                "  完了"
            )

            return


        # ----------------------------------
        # 音声ファイル
        # ----------------------------------

        instpath = None
        voicepath = None


        for file in fp.iterdir():

            if not file.is_file():
                continue


            print(
                f"  ファイル発見: {file.name}"
            )


            if (
                file.name.casefold()
                == "inst.ogg"
            ):

                instpath = file


            elif (
                file.name.casefold()
                == "voices.ogg"
            ):

                voicepath = file


        # ----------------------------------
        # instのみ
        # ----------------------------------

        if direct == 1:

            if instpath is None:

                print(
                    "  inst.ogg がありません"
                )

                return


            output = (
                musicpass
                / f"---{songcounter}-{fpname}.ogg"
            )


            shutil.copy(
                instpath,
                output
            )


            print(
                f"  instコピー完了: {output}"
            )

            return


        # ----------------------------------
        # voiceのみ
        # ----------------------------------

        if direct == 2:

            if voicepath is None:

                print(
                    "  voices.ogg がありません"
                )

                return


            output = (
                musicpass
                / f"---{songcounter}-{fpname}.ogg"
            )


            shutil.copy(
                voicepath,
                output
            )


            print(
                f"  voiceコピー完了: {output}"
            )

            return


        # ----------------------------------
        # inst + voice
        # ----------------------------------

        if direct == 4:

            if instpath is None:

                print(
                    "  inst.ogg がありません"
                )


                if voicepath is not None:

                    print(
                        "  voiceしかありません。"
                        "スキップします。"
                    )


                return


            if voicepath is None:

                print(
                    "  voices.ogg がありません"
                )


                print(
                    "  instのみ抽出します…"
                )


                output = (
                    musicpass
                    / f"---{songcounter}-{fpname}.ogg"
                )


                shutil.copy(
                    instpath,
                    output
                )


                print(
                    f"  instコピー完了: {output}"
                )

                return


            try:

                print(
                    f"  inst: {instpath}"
                )

                print(
                    f"  voice: {voicepath}"
                )


                print(
                    "  instを読み込んでいます…"
                )

                inst = AudioSegment.from_ogg(
                    instpath
                )


                print(
                    "  voiceを読み込んでいます…"
                )

                voice = AudioSegment.from_ogg(
                    voicepath
                )


                mixed = inst.overlay(
                    voice
                )


                output = (
                    musicpass
                    / f"---{songcounter}-{fpname}.ogg"
                )


                print(
                    f"  OGGを書き出しています: "
                    f"{output}"
                )


                mixed.export(
                    output,
                    format="ogg"
                )


                print(
                    "  結合完了"
                )


            except Exception as e:

                print(
                    "  音声の結合に失敗しました。"
                )


                print(
                    f"  エラーの種類: "
                    f"{type(e).__name__}"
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
            f"  曲フォルダが見つかりませんでした: "
            f"{s!r}"
        )


# ==========================================
# weeksfor
# ==========================================

def weeksfor(
    weekspath,
    songspath,
    musicpass
):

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

        print(
            f"weekフォルダ内: {fp}"
        )


        if (
            fp.is_file()
            and fp.suffix.lower() == ".json"
        ):

            print(
                f"  JSONとして認識: {fp}"
            )

            weeklist.append(fp)


    print(
        f"\n見つかったJSON: {len(weeklist)}個"
    )


    # ----------------------------------
    # ソート
    # ----------------------------------

    weeklist.sort()


    # ----------------------------------
    # weekから始まらないもの
    # ----------------------------------

    for l in weeklist[:]:

        if not l.stem.lower().startswith(
            "week"
        ):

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

    print(
        "\n最終的なweeklist:"
    )


    for i, l in enumerate(
        weeklist,
        start=1
    ):

        print(
            f"  {i}: {l}"
        )


    # ----------------------------------
    # week処理
    # ----------------------------------

    for l in weeklist:

        print(
            "\n--------------------------------"
        )


        print(
            f"JSONを読み込みます: {l}"
        )


        print(
            "--------------------------------"
        )


        try:

            with open(
                l,
                "r",
                encoding="utf-8"
            ) as f:

                data = json.load(f)


        except Exception as e:

            print(
                "JSON読み込み失敗"
            )


            print(
                f"{type(e).__name__}: {e}"
            )


            continue


        if "songs" not in data:

            print(
                "このJSONにはsongsがありません。"
            )


            continue


        print(
            f"このweekの曲数: "
            f"{len(data['songs'])}"
        )


        for song in data["songs"]:

            try:

                s = song[0]


            except (
                IndexError,
                TypeError
            ):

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

def noweeksfor(
    musicpass,
    songspath
):

    global songcounter

    songcounter = 0


    print(
        "\nweeksなしで処理します。"
    )


    for fp in songspath.iterdir():

        if not fp.is_dir():
            continue


        fpname = fp.name


        print(
            f"\n処理中: {fpname}"
        )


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
        # 音声ファイル
        # ----------------------------------

        instpath = None
        voicepath = None


        for file in fp.iterdir():

            if not file.is_file():
                continue


            if (
                file.name.casefold()
                == "inst.ogg"
            ):

                instpath = file


            elif (
                file.name.casefold()
                == "voices.ogg"
            ):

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


            continue


# ==========================================
# 実行
# ==========================================

print("\n========================================")
print("処理開始")
print("========================================\n")


# ------------------------------------------
# 5 = 結合のみ
# ------------------------------------------

if direct == 5:

    merge_only(
        songspath,
        weekspath,
        chartsroot,
        musicpass
    )


# ------------------------------------------
# 1〜4
# ------------------------------------------

else:

    if not weekspath.is_dir():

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
print(
    f"最終songcounter: {songcounter}"
)
print("========================================")


input(
    "Enterキーで終了します…"
)