import streamlit as st
import random
import time
from datetime import datetime

st.set_page_config(page_title="michikusa", layout="centered")


# ============================================
# 🔧 セッション初期化
# ============================================
def init_session():
    defaults = {
        "show_tutorial": True,   # アプリ初回はチュートリアルへ
        "page": "input",
        "result_parts": [],
        "result_sentence": "",
        "diary": [],
        "favorites": set(),
        "input_who": "",
        "input_when": "",
        "input_where": "",
        "input_what": "",
        "particle": "で",
        "fixed_when": False,
        "fixed_where": False,
        "fixed_what": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    
    if 'gacha' not in st.session_state:
        st.session_state.gacha = []


init_session()


# ============================================
# CSS
# ============================================
st.markdown("""
<style>
body { background: #ffffff; color:#111; }
h1 { font-size:1.4rem; text-align:center; margin-bottom:6px; }

.info-box {
    background:#f8fafc;
    border:1px solid #eef2ff;
    padding:10px;
    border-radius:8px;
    font-size:0.95rem;
}

.stTextInput>div>div>input {
    font-size:1.02rem;
    padding:8px 10px;
}

.stButton>button {
    padding:8px 12px;
    border-radius:8px;
    font-weight:600;
}

.result-box {
    background:#fff;
    border:1px solid #eee;
    padding:12px;
    border-radius:10px;
    margin-top:8px;
}

.pop-step {
    opacity:0;
    transform: scale(0.85);
    animation: popIn 0.36s forwards;
}

@keyframes popIn {
  to { opacity:1; transform: scale(1); }
}

.final {
    font-weight:800;
    font-size:1.15rem;
    text-align:center;
    margin-top:12px;
}

.small-note {
    color:#666;
    font-size:0.9rem;
    margin-top:6px;
}

.flip-card {
    background-color: transparent;
    width: 100%;
    perspective: 1000px;
    margin-bottom: 10px;
}

.flip-card-inner {
    position: relative;
    width: 100%;
    transform-style: preserve-3d;
    transition: transform 0.6s;
}

.flip-card.show {
    cursor: pointer;
}

.flip-card.show .flip-card-inner {
    transform: rotateY(180deg);
}

.flip-card-front, .flip-card-back {
    position: absolute;
    width: 100%;
    backface-visibility: hidden;
    padding: 15px;
    border-radius: 8px;
    text-align: center;
    font-size: 18px;
}

.flip-card-front {
    background: #ddd;
    color: #222;
}

.flip-card-back {
    background: #ffe4b5;
    color: black;
    transform: rotateY(180deg);
    border: 2px solid #ffcf66;
}
</style>
""", unsafe_allow_html=True)


# ============================================
# 📚 語録（WHEN / WHERE / WHAT / ENDINGS）
# ============================================
WHEN_LIST = [
    "今朝","さっき","昨日","今日のお昼","帰り道で",
    "電車の中で","学校で","仕事中に","歩いてる途中で","休憩中に","家を出る前に","寝る前に",
    "起きた直後に","信号待ちのとき","並んでいる最中に","エレベーターで","トイレに向かう途中で",
    "コンビニで","廊下で","部屋の中で","カフェで","レジ前で","バス待ちのとき",
    "座った瞬間に","立ち上がった直後に","手を洗ったあとに","帰宅してすぐに",
    "お風呂上がりに","洗濯物を取り込んだとき","ご飯を食べてる途中で","スマホ見てたら",
    "靴を履いた直後に","飲み物を開けた瞬間に","テレビをつけた直後に","部屋を片付けてたら",
    "財布を出そうとしたとき","忘れ物に気づいたタイミングで","噛んだ瞬間に","深呼吸したら"
]

WHERE_LIST = [
    "コンビニ","駅前","道の真ん中",
    "玄関","リビング","トイレの前","カフェ","レジ横","エレベーター",
    "職場","教室","バス停","公園","駐輪場","スーパー","廊下","交差点",
    "部屋の隅","鏡の前","階段","駐車場","ベッドの上","ソファ","コンロの前",
    "キッチン","洗濯機の横","道路脇","図書館","校門の前","バイト先",
    "ロッカー前","レジ前","ホームセンター","ドラッグストア","駅のホーム",
    "コンビニの入り口","自販機の前","スマホを取り出した場所","信号待ち","カーテンの近く"
]

WHAT_LIST = [
    "影の歩く速さが急に変わって小走りになっていた",
    "ページを3枚まとめてめくってボールペンに文句を言われていた",
    "階段の段差を読み間違えて一段余計に足を上げていた",
    "カバンが重さに抗議して肩からずり落ちていた",
    "靴が行き先を迷って足元で方向転換していた",
    "くしゃみが止まらず手元のメモがふわふわ揺れていた",
    "ドアを押すか引くか迷って一瞬フリーズしていた",
    "歩幅のリズムを失って足だけ先に進んでいた",
    "スマホの向きを間違えて画面が反乱を起こしていた",
    "ストローが口の位置を見失って空中をさまよっていた",
    "エスカレーターに乗るタイミングを外して足が空振りしていた",
    "袖をまくり上げたのに気づいたら戻ってきていた",
    "カーテンの隙間から気配に肩をすくませていた",
    "イスを引く距離をミスって腰が途中で止まっていた",
    "ペットボトルの蓋を空回りさせて慎重に持ち替えていた",
    "書類を揃えようとして叩くタイミングを失っていた",
    "急に風にあおられて髪が一斉に暴れだしていた",
    "リュックの片方だけ肩から落ちて何度も直していた",
    "机の角を避けようとして変なステップになっていた",
    "腕時計の向きがわからず手首をくるくる回していた",
    "窓の鍵の向きを2回確認してから回していた",
    "ノートをめくる勢いが良すぎて別のページまで開いていた",
    "ポケットの中で鍵が迷子になって指がさまよっていた",
    "スマホの明るさが急に変わって画面と喧嘩していた",
    "イスを押し込む力をミスってガタッと音を立てていた",
    "ページの角を折るのに失敗してため息をついていた",
    "充電ケーブルが逃げ回って差し込み口が見つからなかった",
    "袖口に指が引っかかって軽くもがいていた",
    "靴紐を踏んでしまって足元で小さくつまずいていた",
    "カバンのチャックが途中で止まって微調整していた",
    "バッグの中から目的のもの以外が次々出てきて焦っていた",
    "マスクのひもがねじれて頬の横で格闘していた",
    "傘を開こうとして指を挟みかけて止まっていた",
    "机の下でペンが逃げて腕を伸ばし続けていた",
    "飲み物を置く位置を間違えてコースターを探していた",
    "スニーカーのかかとを踏んで足首が変な角度になっていた",
    "ポストの投入口に手紙が入りきらず押し戻されていた",
    "ペンケースの向きを間違えてこぼれそうになっていた",
    "イスが想定より軽くて後ろに少し滑っていた",
    "段差を読み損ねてつま先がバタついていた",
    "ストールが勝手に肩から落ちて拾い直していた",
    "自動ドアの反応が遅くて一歩止まっていた",
    "ペンのキャップを逆に持って軽く戸惑っていた",
    "ティッシュを引き抜く力をミスって2枚出てきていた",
    "ファイルのリングに紙が引っかかって慎重に外していた",
    "手すりを掴もうとして空振りして姿勢を整えていた",
    "ショッピング袋の口が開かず指先でこすり続けていた",
    "靴下のかかとが回転して位置を直していた",
    "扉を閉めたと思ったら少し空いていて押し直していた",
    "イヤホンの左右を間違えて持ち替えていた",
    "机の上の小物が倒れてそっと立て直していた",
    "コンロのつまみを逆に回して火がつかず焦っていた",
    "財布の小銭をポロポロ落として拾い集めていた",
    "腕まくりが不揃いで片方だけ再調整していた",
    "スマホのロックが解除できず親指が何度も往復していた",
    "上着のチャックが噛んで肩をすくませていた",
    "キーボードのテンキーを押し間違えて戻していた",
    "飲み物のラベルを剥がそうとして途中でやめていた",
    "レジ袋が腕に引っかかって歩きながら調整していた",
    "階段の手前でピッチが合わず足踏みしていた",
    "マグカップを持つ位置がズレて持ち直していた",
    "ボタンを留めようとして穴を探して指をうろつかせていた",
    "メガネのつるの向きを間違えて付け直していた",
    "テープを切ろうとして長さをミスって眉が上がっていた",
    "ポケットの中のレシートが手にまとわりついていた",
    "買い物カゴの持ち手が片方だけ固くて持ち替えていた",
    "蛇口を閉め損ねて一滴落ちる音に気まずそうにしていた",
    "カーテンを閉めるとき布が引っかかって止まっていた",
    "手首のスナップをミスって書類をちょっと跳ねさせていた",
    "階段の残り段数を勘違いして最上段でよろけていた",
    "イスを回しすぎて向きがずれて戻していた",
    "キッチンタイマーを押し間違えて変な秒数で鳴らしていた",
    "マウスのケーブルを引っ張って机の上を掃除してしまっていた",
    "広げた地図が戻ってくるのを押さえていた",
    "ストローが沈んでドリンクの氷に弾かれていた",
    "封筒ののり付けを弱くして貼り直していた",
    "窓を開けるとき力を入れすぎて勢いよく開いていた",
    "椅子の脚が床に引っかかって変な音を立てていた",
    "リモコンの電池の向きを間違えてもう一度全部開けていた",
    "ポケットに手を入れたまま収まりが悪くて直していた",
    "買い物袋の持ち手がねじれて手が痛くなり持ち替えていた",
    "タオルを畳み損ねて角がずれてため息をついていた",
    "電気のスイッチを押した感触が弱くて押し直していた",
    "メモの書き出しを間違えてすぐ線で消していた",
    "ネックレスの留め具を後ろ手で探して空を泳いでいた",
    "クッションが倒れて座り直すたび整えていた",
    "スマホの通知を消そうとして別アプリが開いて焦っていた",
    "本を閉じる角度をミスってパタッと強めに閉じていた",
    "水道の水が跳ねて少し肩をすくませていた"
]
ENDINGS = [
    "今日は、空気がちょっとだけ気まずそうにしてたよ。",
    "たぶん世界が少し寝ぼけてただけだから、あなたのせいじゃないよ。",
    "今日の運勢、ドアノブが決めたらしいから気にしなくてOK。",
    "道があなたに優しくない日って、たまにあるよね。",
    "小さなズレは、明日のおもしろポイントらしいよ。",
    "今日のあなた、ちょっと風に振り回されてただけだと思う。",
    "無理に元気出さなくて大丈夫。靴だって迷う日があるしね。",
    "気配がざわつく日は、早く帰ってお茶して正解だよ。",
    "今日すれ違った人たち、みんなボタンを掛け違えてたらしいよ。",
    "世界がほんの少し揺れてただけ。あなたはいつもどおり。",
    "ドリンクのフタすらうまくいかない日は、何しても可愛いよ。",
    "今日はページのめくり方があなたに厳しかっただけ。",
    "思ったより大変だったね。イスもたぶん応援してたよ。",
    "風の機嫌が悪くて、あなたの髪だけ狙われてたらしい。",
    "今日の疲れは、明日のあなたに返してあげるって世界が言ってた。",
    "あなたの今日の不調、たぶん天気が勝手に決めたんだと思う。",
    "うまくいかない日は、ドアもだいたい固いんだよね。",
    "少しズレてたのは世界のほう。あなたはよくやったよ。",
    "今日のあなた、静かにがんばってて好きだよ。",
    "ちょっとだけ、気持ちが追いつかない時間だったね。",
    "無理しないでいいよ。ペンですら休みたがってた日だし。",
    "今日のモヤは、世界があなたに“ゆっくりしていいよ”って言ってる合図。",
    "あれこれ考えなくても大丈夫。歩幅が戻れば全部うまくいくよ。",
    "気づいてないかもだけど、今日もちゃんとあなた可愛いよ。",
    "大丈夫、今日のあなた柔らかくてすごく良かったよ。",
    "今日は、空がちょっとだけあなたを見守り損ねてただけ。",
    "変な日だったね。でもそれ、あなたのせいじゃないよ。",
    "疲れたら、景色に頼っていいんだよ。たぶん助けてくれるから。",
    "今日のモヤ、明日の光に変換される予定だよ。",
    "お疲れさま。ページがうまくめくれない日もあるよね。"
]

# ---------------------------
# 称号（簡易）
# ---------------------------
def get_title(count):
    if count < 3:
        return "初期化の民"
    if count < 7:
        return "視点ハッカー"
    if count < 15:
        return "モヤの観測者"
    return "ズレの達人"

# ============================================
# 🪄 ランダム混合
# ============================================
def mix_value(user_value, list_values, keep_ratio=0.2):
    if user_value and random.random() < keep_ratio:
        return user_value
    return random.choice(list_values)


# ============================================
# 📝 文章組み立て
# ============================================
def build_sentence(when, who, where, what, particle):
    pieces = []
    if when:
        pieces.append(f"{when}、")
    pieces.append(f"{who}が")
    if where:
        pieces.append(f"{where}{particle}")
    if what:
        pieces.append(f"{what}")

    sentence = " ".join(pieces)
    if not sentence.endswith("。"):
        sentence += "。"
    return sentence


# ============================================
# 🎬 チュートリアルページ
# ============================================
def tutorial_page():
    st.markdown("""
    <h2 style='text-align:center;'>ようこそ</h2>
    <p style='text-align:center; margin-top:1rem;'>
        ここは、モヤモヤをそっと受け止める場所です。<br>
    </p>
    <p style='text-align:center; margin-top:1.2rem;'>
        入力した内容をもとに、<br>
        日常の「ちょっとしたズレ」や「気配のようなできごと」へと変換します。<br>
        あなたの感情そのものではなく、<br>
        “出来事の受け取り方” を少しだけズラすための場所です。
        気が向いたら、ピコンと押してみて。
    </p>
    """, unsafe_allow_html=True)

    # 使い方
    st.markdown("---")
    st.markdown("### 使い方")
    st.markdown(" 1 最近気になったモヤモヤを入力！(「なに」以外は空欄でもOK)")
    st.markdown(" 2 変換するを押してみよう！(10連にすると、同じ入力から10パターン出現)")
    st.markdown(" 3 日記に残すと、変換記録が見れるよ")
    st.markdown(" 4 気持ちがスッキリしたら「おしまい」を押してね")
    st.markdown("- 空欄部分は “日常のどこか” からランダムに補います。")
    st.markdown("- 固定をオンにすると、入力されたシーンとリンクするよ！")
    st.markdown("---")

    if st.button("▶ はじめる", use_container_width=True):
        st.session_state.show_tutorial = False
        st.session_state.page = "input"
        st.rerun()

    st.stop()   # ← 決定打：チュートリアルが表示されたら他を描画させない


# ============================================
# ✏️ 入力ページ
# ============================================
def page_input():
    st.title("michikusa")

    st.markdown(
        '<div class="info-box">モヤっとした出来事を、書き出してみて！</div>',
        unsafe_allow_html=True
    )

    
    # 入力欄
    c1, c2, c3, c4 = st.columns([2,2,2,2])
    with c1:
        st.session_state.input_who = st.text_input("なに（必須）", value=st.session_state.input_who,
                                                   placeholder="例：上司／塾長／猫")
        st.markdown('<span class="inline-small">が</span>', unsafe_allow_html=True)

    with c2:
        st.session_state.input_when = st.text_input("いつ（任意）", value=st.session_state.input_when,
                                                    placeholder="例：昨日の朝")

    with c3:
        colA, colB = st.columns([3,1])
        with colA:
            st.session_state.input_where = st.text_input("どこ（任意）", value=st.session_state.input_where,
                                                         placeholder="例：駅前／カフェ")
        with colB:
            st.session_state.particle = st.radio("", ["で", "に"], index=["で","に"].index(st.session_state.particle))
            st.markdown('<div class="small-note">助詞</div>', unsafe_allow_html=True)

    with c4:
        st.session_state.input_what = st.text_input("なにをした（任意）", value=st.session_state.input_what,
                                                    placeholder="例：大声で電話していた")

    # 固定
    st.markdown(" **入力を固定**（オンにすると次回もそのまま使います）")
    t1, t2, t3 = st.columns(3)
    with t1:
        st.session_state.fixed_when = st.checkbox("いつ", value=st.session_state.fixed_when)
    with t2:
        st.session_state.fixed_where = st.checkbox("どこ", value=st.session_state.fixed_where)
    with t3:
        st.session_state.fixed_what = st.checkbox("なにをした", value=st.session_state.fixed_what)

    # ボタン
    a1, a2 = st.columns(2)
    with a1:
        if st.button(" 変換する"):
            do_transform(times=1)
    with a2:
        if st.button("🔟 10連ガチャ", key="gacha_button"):
            who = st.session_state.input_who.strip()
            
            if not who:
                st.warning("10連ガチャをするには「なに」を入力してください。")
                st.rerun()
                
            gacha_results = []
            
            for _ in range(10):
                w = st.session_state.input_when if st.session_state.fixed_when else None
                loc = st.session_state.input_where if st.session_state.fixed_where else None
                act = st.session_state.input_what if st.session_state.fixed_what else None
                
                used_when = w if w else mix_value(None, WHEN_LIST, 0.0)
                used_where = loc if loc else mix_value(None, WHERE_LIST, 0.0)
                used_what = act if act else mix_value(None, WHAT_LIST, 0.0)
                
                sentence = build_sentence(
                    used_when, who, used_where, used_what, st.session_state.particle
                    )
                
                gacha_results.append({
                    "sentence": sentence,
                    "when": used_when,
                    "where": used_where,
                    "what": used_what
                })

            st.session_state.gacha = gacha_results
            st.session_state.page = "gacha10"
            st.rerun()



# ============================================
# 🎲 変換
# ============================================
def do_transform(times=1):
    who = st.session_state.input_who.strip()
    if not who:
        st.warning("「なに（必須）」を入力してください。")
        return

    batch = []

    for _ in range(times):
        w = st.session_state.input_when if st.session_state.fixed_when else None
        loc = st.session_state.input_where if st.session_state.fixed_where else None
        act = st.session_state.input_what if st.session_state.fixed_what else None

        used_when = w if w else mix_value(None, WHEN_LIST, 0.0)
        used_where = loc if loc else mix_value(None, WHERE_LIST, 0.0)
        used_what = act if act else mix_value(None, WHAT_LIST, 0.0)

        sentence = build_sentence(used_when, who, used_where, used_what, st.session_state.particle)
        parts = [used_when, f"{who}が", f"{used_where}{st.session_state.particle}", used_what]

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        batch.append({"sentence": sentence, "parts": parts, "time": now})

    st.session_state.generated_batch = batch

    # 日記に残す
    for b in reversed(batch):
        st.session_state.diary.insert(0, {"text": b["sentence"], "time": b["time"]})
    st.session_state.diary = st.session_state.diary[:500]

    st.session_state.page = "result"
    st.rerun()


# ============================================
# 📄 結果ページ
# ============================================
def page_result():
    st.title("変換結果")
    batch = st.session_state.get("generated_batch", [])

    if not batch:
        st.info("結果がありません。")
        if st.button("戻る"):
            st.session_state.page = "input"
            st.rerun()
        return

    for idx, item in enumerate(batch):
        st.markdown(f"### 〜 変換 {idx+1} / {len(batch)} 〜")

        for label, part in zip(["いつ", "なに", "どこ", "なにをした"], item["parts"]):
            st.markdown(f"<div class='result-box pop-step'>{label} → {part}</div>",
                        unsafe_allow_html=True)
            time.sleep(0.28)

        st.markdown(f"<div class='final'>{item['sentence']}</div>",
                    unsafe_allow_html=True)

        if st.button(f"☆ お気に入り ", key=f"fav_{idx}"):
            st.session_state.favorites.add(item["sentence"])

        if idx < len(batch) - 1:
            if st.button(f"次へ {idx}", key=f"next_{idx}"):
                st.experimental_rerun()

        st.markdown("---")

def page_gacha10():
    import time

    st.title(" 10連ガチャ結果")

    results = st.session_state.get("gacha", [])
    if not results:
        st.info("結果がありません")
        if st.button("戻る"):
            st.session_state.page = "input"
            st.rerun()
        return

    placeholders = [st.empty() for _ in range(10)]

    for i, item in enumerate(results):
        box = placeholders[i]

        # まず裏面（カードの裏）を表示
        with box.container():
            st.markdown(
                f"""
                <div class="flip-card show">
                    <div class="flip-card-inner" id="card{i}">
                        <div class="flip-card-front">
                            🚪 カードを開封中…
                        </div>
                        <div class="flip-card-back">
                            <b>{i+1} 回目</b><br><br>
                            いつ：{item.get('when', '---')}<br>
                            どこ：{item.get('where', '---')}<br>
                            なにをした：{item.get('what', '---')}<br><br>
                            <b>{item.get('sentence', '---')}</b>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # 時間差で flip 演出（CSS クラスを削除 → 再挿入）
        time.sleep(0.15)

        # flip animation 用に再描画
        box.markdown(
            f"""
            <div class="flip-card show">
                <div class="flip-card-inner" style="transform: rotateY(180deg);">
                    <div class="flip-card-front">
                        🚪 カードを開封中…
                    </div>
                    <div class="flip-card-back">
                        <b>{i+1} 回目</b><br><br>
                        いつ：{item.get('when', '---')}<br>
                        どこ：{item.get('where', '---')}<br>
                        なにをした：{item.get('what', '---')}<br><br>
                        <b>{item.get('sentence', '---')}</b>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        time.sleep(0.2)

    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("戻る", key="gacha10_back"):
            st.session_state.page = "input"
            st.rerun()
    with c2:
        if st.button("もう一度", key="gacha10_again"):
            st.session_state.page = "input"
            st.rerun()
    with c3:
        if st.button("10連ガチャ", key="gacha10_10pull"):
            st.session_state.page = "gacha10"
            st.rerun()
    with c4:
        if st.button("日記を見る", key="gacha10_diary"):
            st.session_state.page = "diary"
            st.rerun()



# ============================================
# ✉️ お手紙ページ
# ============================================
def page_letter():
    st.title("おしまい")
    ending = random.choice(ENDINGS)

    st.markdown(f"<div class='info-box'>{ending}</div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("戻る"):
            st.session_state.page = "input"
            st.rerun()
    with c2:
        if st.button("日記を見る"):
            st.session_state.page = "diary"
            st.rerun()


# ============================================
# 📚 日記ページ
# ============================================
def page_diary():
    st.title("みちくさ日記")

    count = len(st.session_state.diary)
    st.markdown(f"変換回数：**{count}**")

    if count == 0:
        st.info("まだ記録がありません。")
    else:
        for e in st.session_state.diary:
            st.markdown(
                f"- <b>{e['time']}</b> — {e['text']}",
                unsafe_allow_html=True
            )

    if st.button("戻る"):
        st.session_state.page = "input"
        st.rerun()


# ============================================
# 🔀 ページルーティング
# ============================================
if st.session_state.show_tutorial:
    tutorial_page()

elif st.session_state.page == "input":
    page_input()

elif st.session_state.page == "result":
    page_result()

elif st.session_state.page == "letter":
    page_letter()

elif st.session_state.page == "diary":
    page_diary()

elif st.session_state.page == "gacha10":
    page_gacha10()
