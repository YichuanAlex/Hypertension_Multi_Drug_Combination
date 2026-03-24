import os
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import font_manager
import matplotlib.patches as mpatches

DATA_PATH = "/Users/jiangzixi/Downloads/数据分析/大论文课题数据收集_清洗.csv"
QA_DIR = "/Users/jiangzixi/Downloads/数据分析/qa"
OUT_DIR = os.path.join(QA_DIR, "outputs")

def ensure_dirs():
    os.makedirs(OUT_DIR, exist_ok=True)

def to_num(s):
    return pd.to_numeric(s, errors="coerce")

def fmt_msd(x):
    x = to_num(x)
    return np.nanmean(x), np.nanstd(x, ddof=1), x.notna().sum()

def fmt_msd_str(x):
    m, s, n = fmt_msd(x)
    return f"{m:.2f}±{s:.2f}", n

def welch_t(x, y):
    x = to_num(x).dropna()
    y = to_num(y).dropna()
    if len(x) < 2 or len(y) < 2:
        return np.nan, np.nan
    t, p = stats.ttest_ind(x, y, equal_var=False)
    return t, p

def paired_t(pre, post):
    pre = to_num(pre)
    post = to_num(post)
    mask = pre.notna() & post.notna()
    if mask.sum() < 2:
        return np.nan, np.nan
    t, p = stats.ttest_rel(pre[mask], post[mask])
    return t, p

def cohen_d_ind(x, y):
    x = to_num(x).dropna()
    y = to_num(y).dropna()
    if len(x) == 0 or len(y) == 0:
        return np.nan
    s1 = np.nanvar(x, ddof=1)
    s2 = np.nanvar(y, ddof=1)
    sp = np.sqrt((s1 + s2) / 2.0)
    if sp == 0:
        return 0.0
    return (np.nanmean(x) - np.nanmean(y)) / sp

def cohen_d_paired(pre, post):
    pre = to_num(pre)
    post = to_num(post)
    d = post - pre
    d = d.dropna()
    if len(d) == 0:
        return np.nan
    sd = np.nanstd(d, ddof=1)
    if sd == 0:
        return 0.0
    return np.nanmean(d) / sd

def save_excel(df, name):
    path = os.path.join(OUT_DIR, f"{name}.xlsx")
    with pd.ExcelWriter(path, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name="Sheet1")

def add_sig(p):
    if pd.isna(p):
        return "NA"
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"

def configure_cn_font():
    candidates = ["PingFang SC", "Hiragino Sans GB", "Heiti SC", "STHeiti", "Songti SC", "Noto Sans CJK SC", "Microsoft YaHei", "SimHei"]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            plt.rcParams["font.sans-serif"] = [name]
            break
    plt.rcParams["axes.unicode_minus"] = False

def unit_label(metric):
    if metric == "PRA":
        return "ng/mL/h"
    if metric == "ALD":
        return "pg/mL"
    if metric == "ADRR":
        return "比值"
    return ""

def plot_baseline(df, metric, pre_col):
    d = df[["group", pre_col]].copy()
    d["value"] = to_num(d[pre_col])
    vals_t = d.loc[d["group"]=="治疗组","value"].dropna()
    vals_c = d.loc[d["group"]=="对照组","value"].dropna()
    fig, ax = plt.subplots(figsize=(7,4))
    bp = ax.boxplot([vals_t, vals_c], patch_artist=True, tick_labels=["治疗组","对照组"])
    colors = sns.color_palette("Set2", 2)
    for box, color in zip(bp["boxes"], colors):
        box.set_facecolor(color)
    ax.scatter(np.repeat(1, len(vals_t)), vals_t, s=12, color="black", alpha=0.5)
    ax.scatter(np.repeat(2, len(vals_c)), vals_c, s=12, color="black", alpha=0.5)
    ax.set_xlabel("组别")
    u = unit_label(metric)
    if u:
        ax.set_ylabel(f"{metric} ({u})")
    else:
        ax.set_ylabel(f"{metric}")
    ax.set_title(f"{metric}治疗前基线水平分布")
    patches = [mpatches.Patch(color=colors[0], label="治疗组"), mpatches.Patch(color=colors[1], label="对照组")]
    ax.legend(handles=patches, loc="best")
    fig.tight_layout()
    fname = f"{metric}_baseline_box"
    fig.savefig(os.path.join(OUT_DIR, f"{fname}.png"), dpi=200)
    plt.close(fig)
    m_t, s_t, n_t = fmt_msd(vals_t)
    m_c, s_c, n_c = fmt_msd(vals_c)
    t_val, p_val = welch_t(vals_t, vals_c)
    cap_lines = [
        f"图表内容：{metric}治疗前两组分布及离散情况",
        f"治疗组均值±SD={m_t:.2f}±{s_t:.2f} (n={n_t})",
        f"对照组均值±SD={m_c:.2f}±{s_c:.2f} (n={n_c})",
        f"组间t={t_val:.3f}，P值={p_val:.4f}，显著性={add_sig(p_val)}"
    ]
    with open(os.path.join(OUT_DIR, f"{fname}_caption.md"), "w", encoding="utf-8") as f:
        f.write(f"图表标题：{metric}治疗前基线水平箱线图\n")
        f.write("\n".join(cap_lines))

def plot_prepost(df, metric, pre_col, post_col):
    d = df[["group", pre_col, post_col]].copy()
    d["pre"] = to_num(d[pre_col])
    d["post"] = to_num(d[post_col])
    d = d.dropna(subset=["pre", "post"])
    agg = d.groupby("group").agg(pre=("pre","mean"), post=("post","mean"))
    e = d.groupby("group").agg(pre_sd=("pre","std"), post_sd=("post","std"), n=("pre","count"))
    idx = ["治疗前","治疗后"]
    vals_t = [agg.loc["治疗组","pre"], agg.loc["治疗组","post"]] if "治疗组" in agg.index else [np.nan, np.nan]
    vals_c = [agg.loc["对照组","pre"], agg.loc["对照组","post"]] if "对照组" in agg.index else [np.nan, np.nan]
    fig, ax = plt.subplots(figsize=(7,4))
    x = np.arange(len(idx))
    w = 0.35
    yerr_t = [e.loc["治疗组","pre_sd"], e.loc["治疗组","post_sd"]] if "治疗组" in e.index else None
    yerr_c = [e.loc["对照组","pre_sd"], e.loc["对照组","post_sd"]] if "对照组" in e.index else None
    colors = sns.color_palette("Set2", 2)
    ax.bar(x - w/2, vals_t, width=w, label="治疗组", yerr=yerr_t, capsize=3, color=colors[0])
    ax.bar(x + w/2, vals_c, width=w, label="对照组", yerr=yerr_c, capsize=3, color=colors[1])
    ax.set_xticks(x)
    ax.set_xticklabels(idx)
    u = unit_label(metric)
    ax.set_xlabel("时间")
    if u:
        ax.set_ylabel(f"{metric} ({u})")
    else:
        ax.set_ylabel(f"{metric}")
    ax.set_title(f"{metric}治疗前后均值柱状图")
    ax.legend(loc="best")
    fig.tight_layout()
    fname = f"{metric}_prepost_bar"
    fig.savefig(os.path.join(OUT_DIR, f"{fname}.png"), dpi=200)
    plt.close(fig)
    tt, tp = paired_t(d.loc[d["group"]=="治疗组","pre"], d.loc[d["group"]=="治疗组","post"])
    ct, cp = paired_t(d.loc[d["group"]=="对照组","pre"], d.loc[d["group"]=="对照组","post"])
    cap_lines = [
        f"图表内容：{metric}治疗前后均值比较（含误差线）",
        f"治疗组：t={tt:.3f}，P值={tp:.4f}，显著性={add_sig(tp)}",
        f"对照组：t={ct:.3f}，P值={cp:.4f}，显著性={add_sig(cp)}"
    ]
    with open(os.path.join(OUT_DIR, f"{fname}_caption.md"), "w", encoding="utf-8") as f:
        f.write(f"图表标题：{metric}治疗前后均值柱状图\n")
        f.write("\n".join(cap_lines))

def plot_delta(df, metric, pre_col, post_col):
    d = df[["group", pre_col, post_col]].copy()
    d["pre"] = to_num(d[pre_col])
    d["post"] = to_num(d[post_col])
    d["delta"] = d["post"] - d["pre"]
    vals_t = d.loc[d["group"]=="治疗组","delta"].dropna()
    vals_c = d.loc[d["group"]=="对照组","delta"].dropna()
    fig, ax = plt.subplots(figsize=(7,4))
    bp = ax.boxplot([vals_t, vals_c], patch_artist=True, tick_labels=["治疗组","对照组"])
    colors = sns.color_palette("Set2", 2)
    for box, color in zip(bp["boxes"], colors):
        box.set_facecolor(color)
    ax.scatter(np.repeat(1, len(vals_t)), vals_t, s=12, color="black", alpha=0.5)
    ax.scatter(np.repeat(2, len(vals_c)), vals_c, s=12, color="black", alpha=0.5)
    ax.axhline(0, color="red", linestyle="--", linewidth=1)
    u = unit_label(metric)
    if u and u != "比值":
        ax.set_ylabel(f"{metric} Δ(后-前) ({u})")
    else:
        ax.set_ylabel(f"{metric} Δ(后-前)")
    ax.set_xlabel("组别")
    ax.set_title(f"{metric}下降幅度（后-前）分布")
    patches = [mpatches.Patch(color=colors[0], label="治疗组"), mpatches.Patch(color=colors[1], label="对照组")]
    ax.legend(handles=patches, loc="best")
    fig.tight_layout()
    fname = f"{metric}_delta_box"
    fig.savefig(os.path.join(OUT_DIR, f"{fname}.png"), dpi=200)
    plt.close(fig)
    t_val, p_val = welch_t(vals_t, vals_c)
    m_t = np.nanmean(vals_t) if len(vals_t) > 0 else np.nan
    m_c = np.nanmean(vals_c) if len(vals_c) > 0 else np.nan
    cap_lines = [
        f"图表内容：{metric}下降幅度（后-前）两组分布及离散情况",
        f"治疗组Δ均值={m_t:.3f}",
        f"对照组Δ均值={m_c:.3f}",
        f"组间t(Δ)={t_val:.3f}，P值(Δ)={p_val:.4f}，显著性={add_sig(p_val)}"
    ]
    with open(os.path.join(OUT_DIR, f"{fname}_caption.md"), "w", encoding="utf-8") as f:
        f.write(f"图表标题：{metric}下降幅度箱线图\n")
        f.write("\n".join(cap_lines))

def analyze_rass(df):
    metrics = [
        ("PRA", "pra_pre", "pra_post"),
        ("ALD", "ald_pre", "ald_post"),
        ("ADRR", "adrr_pre", "adrr_post"),
    ]
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    rows_base = []
    rows_within = []
    rows_between = []
    for metric, pre_col, post_col in metrics:
        m_t_pre_str, n_t_pre = fmt_msd_str(df.loc[tmask, pre_col])
        m_c_pre_str, n_c_pre = fmt_msd_str(df.loc[cmask, pre_col])
        t_pre, p_pre = welch_t(df.loc[tmask, pre_col], df.loc[cmask, pre_col])
        rows_base.append([metric, n_t_pre, m_t_pre_str, n_c_pre, m_c_pre_str, f"{t_pre:.3f}", f"{p_pre:.4f}", add_sig(p_pre)])
        m_t_post_str, n_t_post = fmt_msd_str(df.loc[tmask, post_col])
        tt, tp = paired_t(df.loc[tmask, pre_col], df.loc[tmask, post_col])
        d_t = cohen_d_paired(df.loc[tmask, pre_col], df.loc[tmask, post_col])
        rows_within.append([metric, "治疗组", n_t_post, m_t_post_str, f"{tt:.3f}", f"{tp:.4f}", f"{d_t:.3f}", add_sig(tp)])
        m_c_post_str, n_c_post = fmt_msd_str(df.loc[cmask, post_col])
        ct, cp = paired_t(df.loc[cmask, pre_col], df.loc[cmask, post_col])
        d_c = cohen_d_paired(df.loc[cmask, pre_col], df.loc[cmask, post_col])
        rows_within.append([metric, "对照组", n_c_post, m_c_post_str, f"{ct:.3f}", f"{cp:.4f}", f"{d_c:.3f}", add_sig(cp)])
        delta_t = to_num(df.loc[tmask, post_col]) - to_num(df.loc[tmask, pre_col])
        delta_c = to_num(df.loc[cmask, post_col]) - to_num(df.loc[cmask, pre_col])
        t_delta, p_delta = welch_t(delta_t, delta_c)
        d_ind = cohen_d_ind(delta_t, delta_c)
        rows_between.append([metric, delta_t.notna().sum(), delta_c.notna().sum(),
                             f"{np.nanmean(delta_t):.3f}", f"{np.nanmean(delta_c):.3f}",
                             f"{t_delta:.3f}", f"{p_delta:.4f}", f"{d_ind:.3f}", add_sig(p_delta)])
        plot_baseline(df, metric, pre_col)
        plot_prepost(df, metric, pre_col, post_col)
        plot_delta(df, metric, pre_col, post_col)
    base_df = pd.DataFrame(rows_base, columns=["指标", "n(治疗前)治疗组", "治疗组均值±SD", "n(治疗前)对照组", "对照组均值±SD", "组间t", "P值", "显著性"])
    within_df = pd.DataFrame(rows_within, columns=["指标", "组别", "n(治疗后)", "治疗后均值±SD", "组内t", "P值", "效应量d", "显著性"])
    between_df = pd.DataFrame(rows_between, columns=["指标", "n(Δ)治疗组", "n(Δ)对照组", "Δ均值(治疗组)", "Δ均值(对照组)", "组间t(Δ)", "P值(Δ)", "效应量d", "显著性"])
    save_excel(base_df, "QA_基线比较_RASS")
    save_excel(within_df, "QA_组内比较_RASS")
    save_excel(between_df, "QA_组间下降幅度比较_RASS")
    return base_df, within_df, between_df

def analyze_bp(df):
    metrics = [
        ("收缩压", "sbp_pre", "sbp_post"),
        ("舒张压", "dbp_pre", "dbp_post"),
    ]
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    rows_base = []
    rows_within = []
    rows_between = []
    for metric, pre_col, post_col in metrics:
        m_t_pre_str, n_t_pre = fmt_msd_str(df.loc[tmask, pre_col])
        m_c_pre_str, n_c_pre = fmt_msd_str(df.loc[cmask, pre_col])
        t_pre, p_pre = welch_t(df.loc[tmask, pre_col], df.loc[cmask, pre_col])
        rows_base.append([metric, n_t_pre, m_t_pre_str, n_c_pre, m_c_pre_str, f"{t_pre:.3f}", f"{p_pre:.4f}", add_sig(p_pre)])
        m_t_post_str, n_t_post = fmt_msd_str(df.loc[tmask, post_col])
        tt, tp = paired_t(df.loc[tmask, pre_col], df.loc[tmask, post_col])
        rows_within.append([metric, "治疗组", n_t_post, m_t_post_str, f"{tt:.3f}", f"{tp:.4f}", add_sig(tp)])
        m_c_post_str, n_c_post = fmt_msd_str(df.loc[cmask, post_col])
        ct, cp = paired_t(df.loc[cmask, pre_col], df.loc[cmask, post_col])
        rows_within.append([metric, "对照组", n_c_post, m_c_post_str, f"{ct:.3f}", f"{cp:.4f}", add_sig(cp)])
        delta_t = to_num(df.loc[tmask, post_col]) - to_num(df.loc[tmask, pre_col])
        delta_c = to_num(df.loc[cmask, post_col]) - to_num(df.loc[cmask, pre_col])
        t_delta, p_delta = welch_t(delta_t, delta_c)
        rows_between.append([metric, delta_t.notna().sum(), delta_c.notna().sum(),
                             f"{np.nanmean(delta_t):.3f}", f"{np.nanmean(delta_c):.3f}",
                             f"{t_delta:.3f}", f"{p_delta:.4f}", add_sig(p_delta)])
        plot_baseline(df, metric, pre_col)
        plot_prepost(df, metric, pre_col, post_col)
        plot_delta(df, metric, pre_col, post_col)
    base_df = pd.DataFrame(rows_base, columns=["指标", "n(治疗前)治疗组", "治疗组均值±SD", "n(治疗前)对照组", "对照组均值±SD", "组间t", "P值", "显著性"])
    within_df = pd.DataFrame(rows_within, columns=["指标", "组别", "n(治疗后)", "治疗后均值±SD", "组内t", "P值", "显著性"])
    between_df = pd.DataFrame(rows_between, columns=["指标", "n(Δ)治疗组", "n(Δ)对照组", "Δ均值(治疗组)", "Δ均值(对照组)", "组间t(Δ)", "P值(Δ)", "显著性"])
    save_excel(base_df, "QA_基线比较_血压")
    save_excel(within_df, "QA_组内比较_血压")
    save_excel(between_df, "QA_组间下降幅度比较_血压")
    return base_df, within_df, between_df

def write_md(base_df, within_df, between_df):
    path = os.path.join(QA_DIR, "QA.md")
    lines = []
    lines.append("# RASS质疑复核分析")
    lines.append("")
    lines.append("## 质疑内容意图解读")
    lines.append("- 基线比较：P>0.05，无统计学差异。")
    lines.append("- 组内治疗效应：P<0.05，治疗前后显著下降。")
    lines.append("- 组间下降幅度：P>0.05，无统计学差异。")
    lines.append("")
    lines.append("## 数据与方法")
    lines.append("- 独立样本t检验（Welch）：$t=\\frac{\\bar{x}-\\bar{y}}{\\sqrt{\\frac{s_x^2}{n_x}+\\frac{s_y^2}{n_y}}}$")
    lines.append("- 配对t检验：$t=\\frac{\\bar{d}}{s_d/\\sqrt{n}}$，其中$\\bar{d}=\\overline{(后-前)}$")
    lines.append("- 效应量（组内）：$d_z=\\frac{\\bar{d}}{s_d}$；效应量（组间）：$d=\\frac{\\bar{x}-\\bar{y}}{\\sqrt{(s_x^2+s_y^2)/2}}$")
    lines.append("")
    lines.append("## 结果摘要")
    for metric in ["PRA","ALD","ADRR"]:
        b = base_df[base_df["指标"]==metric].iloc[0]
        w_t = within_df[(within_df["指标"]==metric)&(within_df["组别"]=="治疗组")].iloc[0]
        w_c = within_df[(within_df["指标"]==metric)&(within_df["组别"]=="对照组")].iloc[0]
        d = between_df[between_df["指标"]==metric].iloc[0]
        n_t_pre = int(b["n(治疗前)治疗组"])
        n_c_pre = int(b["n(治疗前)对照组"])
        lines.append(f"- {metric} 基线：治疗组 {b['治疗组均值±SD']} (n={n_t_pre}); 对照组 {b['对照组均值±SD']} (n={n_c_pre}); 组间P={b['P值']} ({b['显著性']}).")
        lines.append(f"- {metric} 组内：治疗组 P={w_t['P值']} ({w_t['显著性']}); 对照组 P={w_c['P值']} ({w_c['显著性']}).")
        lines.append(f"- {metric} 下降幅度：治疗组 Δ={d['Δ均值(治疗组)']}; 对照组 Δ={d['Δ均值(对照组)']}; 组间P={d['P值(Δ)']} ({d['显著性']}).")
    lines.append("")
    lines.append("## 图表")
    lines.append("- 基线箱线图：`qa/outputs/<指标>_baseline_box.png`")
    lines.append("- 治疗前后柱状图：`qa/outputs/<指标>_prepost_bar.png`")
    lines.append("- Δ(后-前)箱线图：`qa/outputs/<指标>_delta_box.png`")
    lines.append("")
    lines.append("## 结论与答复")
    lines.append("- 结合本数据：基线可比；两组内均有下降；组间下降幅度以统计检验为准。")
    lines.append("- AngII未录入，故本次仅分析PRA、ALD、ADRR。若补充AngII数据，可追加同口径分析。")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    ensure_dirs()
    configure_cn_font()
    df = pd.read_csv(DATA_PATH)
    base_df, within_df, between_df = analyze_rass(df)
    write_md(base_df, within_df, between_df)
    analyze_bp(df)

if __name__ == "__main__":
    main()
