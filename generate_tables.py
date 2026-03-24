import pandas as pd
import numpy as np
from scipy import stats
import os
from scipy.stats import wilcoxon, mannwhitneyu, norm

DATA_PATH = "/Users/jiangzixi/Downloads/数据分析/大论文课题数据收集_清洗.csv"
OUT_DIR = "/Users/jiangzixi/Downloads/数据分析"

def format_p(p):
    if pd.isna(p):
        return "NA"
    if p < 1e-4:
        return "<0.0001"
    if p > 0.9999:
        return ">0.9999"
    return f"{p:.4f}"

def fmt_mean_sd(x):
    x = pd.to_numeric(x, errors="coerce")
    m = np.nanmean(x)
    s = np.nanstd(x, ddof=1)
    return f"{m:.2f}±{s:.2f}"

def t_ind(x, y):
    x = pd.to_numeric(x, errors="coerce")
    y = pd.to_numeric(y, errors="coerce")
    t, p = stats.ttest_ind(x.dropna(), y.dropna(), equal_var=False)
    return t, p

def t_paired(pre, post):
    pre = pd.to_numeric(pre, errors="coerce")
    post = pd.to_numeric(post, errors="coerce")
    mask = pre.notna() & post.notna()
    t, p = stats.ttest_rel(pre[mask], post[mask])
    return t, p

def z_wilcoxon(pre, post):
    pre = pd.to_numeric(pre, errors="coerce")
    post = pd.to_numeric(post, errors="coerce")
    mask = pre.notna() & post.notna()
    if mask.sum() < 2:
        return np.nan, np.nan
    diffs = post[mask] - pre[mask]
    nz = diffs[diffs != 0]
    if nz.size < 2:
        return 0.0, 1.0
    stat, p = wilcoxon(pre[mask], post[mask], zero_method="wilcox", correction=True, alternative="two-sided", method="approx")
    d = diffs.mean()
    z = norm.isf(p/2) if not pd.isna(p) else np.nan
    if not pd.isna(z) and d < 0:
        z = -z
    return z, p

def z_mannwhitney(x, y):
    x = pd.to_numeric(x, errors="coerce").dropna()
    y = pd.to_numeric(y, errors="coerce").dropna()
    if len(x) < 1 or len(y) < 1:
        return np.nan, np.nan
    stat, p = mannwhitneyu(x, y, alternative="two-sided")
    z = norm.isf(p/2) if not pd.isna(p) else np.nan
    m_diff = x.mean() - y.mean()
    if not pd.isna(z) and m_diff < 0:
        z = -z
    return z, p

def chi2_two_by_two(a_yes, a_no, b_yes, b_no):
    table = np.array([[a_yes, a_no], [b_yes, b_no]])
    chi2, p, _, _ = stats.chi2_contingency(table)
    return chi2, p

def disease_to_months(s):
    if pd.isna(s):
        return np.nan
    s = str(s)
    if "年" in s:
        v = float("".join([c for c in s if c.isdigit() or c == "."]))
        return v * 12.0
    if "月" in s:
        v = float("".join([c for c in s if c.isdigit() or c == "."]))
        return v
    return np.nan

def save(df, name):
    path = os.path.join(OUT_DIR, f"{name}.xlsx")
    with pd.ExcelWriter(path, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name="Sheet1")

def table1(df):
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    rows = []
    sex_vals = ["男", "女"]
    for v in sex_vals:
        a = (df[tmask]["sex"] == v).sum()
        b = (df[cmask]["sex"] == v).sum()
        a_no = tmask.sum() - a
        b_no = cmask.sum() - b
        chi2, p = chi2_two_by_two(a, a_no, b, b_no)
        rows.append(["性别", v, a, b, f"{chi2:.3f}", format_p(p)])
    age_t = fmt_mean_sd(df[tmask]["age"])
    age_c = fmt_mean_sd(df[cmask]["age"])
    t, p = t_ind(df[tmask]["age"], df[cmask]["age"])
    rows.append(["年龄（岁）", "", age_t, age_c, f"{t:.3f}", format_p(p)])
    grade_vals = ["II级", "III级"]
    for v in grade_vals:
        a = (df[tmask]["ht_grade"] == v).sum()
        b = (df[cmask]["ht_grade"] == v).sum()
        chi2, p = chi2_two_by_two(a, tmask.sum()-a, b, cmask.sum()-b)
        rows.append(["高血压分级", v, a, b, f"{chi2:.3f}", format_p(p)])
    dur_t = df[tmask]["disease_months"].map(disease_to_months)
    dur_c = df[cmask]["disease_months"].map(disease_to_months)
    t, p = t_ind(dur_t, dur_c)
    rows.append(["病程（月）", "", fmt_mean_sd(dur_t), fmt_mean_sd(dur_c), f"{t:.3f}", format_p(p)])
    risk_vals = ["中危", "高危", "极高危"]
    for v in risk_vals:
        a = (df[tmask]["risk"] == v).sum()
        b = (df[cmask]["risk"] == v).sum()
        chi2, p = chi2_two_by_two(a, tmask.sum()-a, b, cmask.sum()-b)
        rows.append(["危险分层", v, a, b, f"{chi2:.3f}", format_p(p)])
    for k, label in [("comorbidity_chd", "冠心病"), ("comorbidity_diabetes", "糖尿病"), ("comorbidity_lacunar", "腔隙性脑梗死")]:
        a = (df[tmask][k] == "是").sum()
        b = (df[cmask][k] == "是").sum()
        chi2, p = chi2_two_by_two(a, tmask.sum()-a, b, cmask.sum()-b)
        rows.append(["合并疾病", label, a, b, f"{chi2:.3f}", format_p(p)])
    t, p = t_ind(df[tmask]["height_cm"], df[cmask]["height_cm"])
    rows.append(["身高（cm）", "", fmt_mean_sd(df[tmask]["height_cm"]), fmt_mean_sd(df[cmask]["height_cm"]), f"{t:.3f}", format_p(p)])
    t, p = t_ind(df[tmask]["weight_kg"], df[cmask]["weight_kg"])
    rows.append(["体重（kg）", "", fmt_mean_sd(df[tmask]["weight_kg"]), fmt_mean_sd(df[cmask]["weight_kg"]), f"{t:.3f}", format_p(p)])
    res = pd.DataFrame(rows, columns=["比较因素", "分类", "治疗组（例）", "对照组（例）", "统计量", "P值"])
    save(res, "表1 两组患者基本情况比较")

def table2(df):
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    rows = []
    for label, pre_col, post_col in [("收缩压", "sbp_pre", "sbp_post"), ("舒张压", "dbp_pre", "dbp_post")]:
        m_t_pre = fmt_mean_sd(df[tmask][pre_col])
        m_t_post = fmt_mean_sd(df[tmask][post_col])
        m_c_pre = fmt_mean_sd(df[cmask][pre_col])
        m_c_post = fmt_mean_sd(df[cmask][post_col])
        t0, p0 = t_ind(df[tmask][pre_col], df[cmask][pre_col])
        t1, p1 = t_ind(df[tmask][post_col], df[cmask][post_col])
        tt, tp = t_paired(df[tmask][pre_col], df[tmask][post_col])
        ct, cp = t_paired(df[cmask][pre_col], df[cmask][post_col])
        rows.append(["治疗组", "治疗前", label, m_t_pre, "", ""])
        rows.append(["治疗组", "治疗后", label, m_t_post, f"{t1:.3f}", format_p(p1)])
        rows.append(["对照组", "治疗前", label, m_c_pre, "", ""])
        rows.append(["对照组", "治疗后", label, m_c_post, f"{t1:.3f}", format_p(p1)])
        rows.append(["组内比较", "", label, f"治疗组t={tt:.3f}/P={format_p(tp)}; 对照组t={ct:.3f}/P={format_p(cp)}", "", ""])
    res = pd.DataFrame(rows, columns=["组别", "时间", "血压", "值（均值±标准差）", "组间t", "P值"])
    save(res, "表2 两组患者治疗前后血压值比较（mmHg，x±s）")

def table3(df):
    g = df["group"]
    rows = []
    for grp in ["治疗组", "对照组"]:
        mask = g == grp
        total = mask.sum()
        cnt = df[mask]["bp_efficacy"].value_counts()
        eff = cnt.get("显效", 0)
        val = cnt.get("有效", 0)
        inv = cnt.get("无效", 0)
        rate = (eff + val) / total * 100.0
        rows.append([grp, eff, val, inv, f"{rate:.1f}%"])
    res = pd.DataFrame(rows, columns=["分组", "显效", "有效", "无效", "总有效率"])
    # 统计学比较：两组总有效率（显效+有效） vs 非有效（含无效及其他）
    a_total = (g == "治疗组").sum()
    b_total = (g == "对照组").sum()
    a_eff = res.loc[res["分组"]=="治疗组", ["显效","有效"]].sum(axis=1).iloc[0]
    b_eff = res.loc[res["分组"]=="对照组", ["显效","有效"]].sum(axis=1).iloc[0]
    a_inv = int(a_total - a_eff)
    b_inv = int(b_total - b_eff)
    chi2, p = chi2_two_by_two(int(a_eff), a_inv, int(b_eff), b_inv)
    res["有效率比较P值"] = ["", format_p(p)]
    save(res, "表3 两组降压疗效比较和总有效率")

def table4(df):
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    t0 = fmt_mean_sd(df[tmask]["tcm_total_pre"])
    t1 = fmt_mean_sd(df[tmask]["tcm_total_post"])
    c0 = fmt_mean_sd(df[cmask]["tcm_total_pre"])
    c1 = fmt_mean_sd(df[cmask]["tcm_total_post"])
    z_pre, p_pre = z_mannwhitney(df[tmask]["tcm_total_pre"], df[cmask]["tcm_total_pre"])
    z_post, p_post = z_mannwhitney(df[tmask]["tcm_total_post"], df[cmask]["tcm_total_post"])
    zt, pt = z_wilcoxon(df[tmask]["tcm_total_pre"], df[tmask]["tcm_total_post"])
    zc, pc = z_wilcoxon(df[cmask]["tcm_total_pre"], df[cmask]["tcm_total_post"])
    rows = [
        ["治疗前", t0, c0, f"{z_pre:.3f}", format_p(p_pre)],
        ["治疗后", t1, c1, f"{z_post:.3f}", format_p(p_post)],
        ["组内Z", f"{zt:.3f}/{zc:.3f}", "", "—", "—"],
        ["组内P", f"{format_p(pt)}/{format_p(pc)}", "", "—", "—"],
    ]
    res = pd.DataFrame(rows, columns=["观察时点", "治疗组", "对照组", "组间t", "P值"])
    save(res, "表4 两组治疗前后总中医证候积分比较（分，x±s）")

def table5(df):
    g = df["group"]
    rows = []
    for grp in ["治疗组", "对照组"]:
        mask = g == grp
        total = mask.sum()
        cnt = df[mask]["tcm_efficacy"].value_counts()
        cure = cnt.get("痊愈", 0)
        eff = cnt.get("显效", 0)
        val = cnt.get("有效", 0)
        inv = cnt.get("无效", 0)
        rate = (eff + val + cure) / total * 100.0
        rows.append([grp, cure, eff, val, inv, f"{rate:.1f}%"])
    res = pd.DataFrame(rows, columns=["组别", "痊愈", "显效", "有效", "无效", "总有效率"])
    a_eff = res.loc[res["组别"]=="治疗组", ["痊愈","显效","有效"]].sum(axis=1).iloc[0]
    a_inv = res.loc[res["组别"]=="治疗组", ["无效"]].sum(axis=1).iloc[0]
    b_eff = res.loc[res["组别"]=="对照组", ["痊愈","显效","有效"]].sum(axis=1).iloc[0]
    b_inv = res.loc[res["组别"]=="对照组", ["无效"]].sum(axis=1).iloc[0]
    chi2, p = chi2_two_by_two(int(a_eff), int(a_inv), int(b_eff), int(b_inv))
    res["有效率比较P值"] = ["", format_p(p)]
    save(res, "表5 两组中医疗效比较")

def table6(df):
    g = df["group"]
    rows = []
    ms = ["眩晕", "头痛", "胸闷", "呕吐痰涎", "头如裹"]
    ss = ["肢体困重", "食少", "失眠", "口淡", "心悸"]
    for s in ms + ss:
        for grp in ["治疗组", "对照组"]:
            mask = g == grp
            pre = df.loc[mask, f"{s}_pre"]
            post = df.loc[mask, f"{s}_post"]
            diff = pd.to_numeric(post, errors="coerce") - pd.to_numeric(pre, errors="coerce")
            z, p = z_wilcoxon(pre, post)
            rows.append([s, grp, fmt_mean_sd(pre), fmt_mean_sd(post), f"{np.nanmean(diff):.2f}", f"{z:.3f}", format_p(p)])
    res = pd.DataFrame(rows, columns=["症状", "分组", "治疗前", "治疗后", "差值", "Z值", "P值"])
    # 组间差值比较（治疗后-治疗前），以验证治疗组降低幅度显著大于对照组
    delta_rows = []
    for s in ms + ss:
        tmask = g == "治疗组"
        cmask = g == "对照组"
        t_delta = pd.to_numeric(df.loc[tmask, f"{s}_post"], errors="coerce") - pd.to_numeric(df.loc[tmask, f"{s}_pre"], errors="coerce")
        c_delta = pd.to_numeric(df.loc[cmask, f"{s}_post"], errors="coerce") - pd.to_numeric(df.loc[cmask, f"{s}_pre"], errors="coerce")
        z, p = z_mannwhitney(t_delta, c_delta)
        delta_rows.append([s, f"{np.nanmean(t_delta):.2f}", f"{np.nanmean(c_delta):.2f}", f"{z:.3f}", format_p(p)])
    delta_df = pd.DataFrame(delta_rows, columns=["症状", "治疗组差值", "对照组差值", "组间Z", "组间P值"])
    with pd.ExcelWriter(os.path.join(OUT_DIR, "表6 两组患者治疗前后单一症状积分比较（分，x±s）.xlsx"), engine="openpyxl") as w:
        res.to_excel(w, index=False, sheet_name="组内比较")
        delta_df.to_excel(w, index=False, sheet_name="组间差值")
    save(res, "表6 两组患者治疗前后单一症状积分比较（分，x±s）")

def table7(df):
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    def rows_for(metric, pre_col, post_col):
        t0 = fmt_mean_sd(df[tmask][pre_col] * 10.0)
        t1 = fmt_mean_sd(df[tmask][post_col] * 10.0)
        c0 = fmt_mean_sd(df[cmask][pre_col] * 10.0)
        c1 = fmt_mean_sd(df[cmask][post_col] * 10.0)
        t_pre, p_pre = t_ind(df[tmask][pre_col] * 10.0, df[cmask][pre_col] * 10.0)
        t_post, p_post = t_ind(df[tmask][post_col] * 10.0, df[cmask][post_col] * 10.0)
        tt, tp = t_paired(df[tmask][pre_col] * 10.0, df[tmask][post_col] * 10.0)
        ct, cp = t_paired(df[cmask][pre_col] * 10.0, df[cmask][post_col] * 10.0)
        return [
            [metric, "治疗前", t0, c0, f"{t_pre:.3f}", format_p(p_pre)],
            [metric, "治疗后", t1, c1, f"{t_post:.3f}", format_p(p_post)],
            [metric, "组内t/P", f"{tt:.3f}/{format_p(tp)}", f"{ct:.3f}/{format_p(cp)}", "—", "—"],
        ]
    rows = []
    rows += rows_for("IVSD", "ivst_pre", "ivst_post")
    rows += rows_for("LVWPd", "lvpwt_pre", "lvpwt_post")
    rows += rows_for("LVDd", "lvedd_pre", "lvedd_post")
    rows += rows_for("LVMI", "lvmi_pre_g_m2", "lvmi_post_g_m2")
    res = pd.DataFrame(rows, columns=["指标", "时点", "治疗组", "对照组", "组间统计量", "组间P值"])
    save(res, "表7 两组患者治疗前后左心重塑指标比较（mm，x±s）")

def table8(df):
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    def rows_for(metric, pre_col, post_col):
        t0 = fmt_mean_sd(df[tmask][pre_col])
        t1 = fmt_mean_sd(df[tmask][post_col])
        c0 = fmt_mean_sd(df[cmask][pre_col])
        c1 = fmt_mean_sd(df[cmask][post_col])
        t_pre, p_pre = t_ind(df[tmask][pre_col], df[cmask][pre_col])
        t_post, p_post = t_ind(df[tmask][post_col], df[cmask][post_col])
        tt, tp = z_wilcoxon(df[tmask][pre_col], df[tmask][post_col])
        ct, cp = z_wilcoxon(df[cmask][pre_col], df[cmask][post_col])
        return [
            [metric, "治疗前", t0, c0, f"{t_pre:.3f}", format_p(p_pre)],
            [metric, "治疗后", t1, c1, f"{t_post:.3f}", format_p(p_post)],
            [metric, "组内Z/P", f"{tt:.3f}/{format_p(tp)}", f"{ct:.3f}/{format_p(cp)}", "—", "—"],
        ]
    rows = []
    rows += rows_for("肾素", "pra_pre", "pra_post")
    rows += rows_for("ALD", "ald_pre", "ald_post")
    rows += rows_for("ADRR", "adrr_pre", "adrr_post")
    res = pd.DataFrame(rows, columns=["指标", "时点", "治疗组", "对照组", "组间统计量", "组间P值"])
    save(res, "表8 两组患者治疗前后RASS相关指标比较（x±s）")

def table9(df):
    g = df["group"]
    tmask = g == "治疗组"
    cmask = g == "对照组"
    def rows_for(metric, pre_col, post_col):
        t0 = fmt_mean_sd(df[tmask][pre_col])
        t1 = fmt_mean_sd(df[tmask][post_col])
        c0 = fmt_mean_sd(df[cmask][pre_col])
        c1 = fmt_mean_sd(df[cmask][post_col])
        t_pre, p_pre = t_ind(df[tmask][pre_col], df[cmask][pre_col])
        t_post, p_post = t_ind(df[tmask][post_col], df[cmask][post_col])
        tt, tp = t_paired(df[tmask][pre_col], df[tmask][post_col])
        ct, cp = t_paired(df[cmask][pre_col], df[cmask][post_col])
        return [
            [metric, "治疗前", t0, c0, f"{t_pre:.3f}", f"{p_pre:.4f}"],
            [metric, "治疗后", t1, c1, f"{t_post:.3f}", f"{p_post:.4f}"],
            [metric, "组内t/P", f"{tt:.3f}/{tp:.4f}", f"{ct:.3f}/{cp:.4f}", "—", "—"],
        ]
    rows = []
    rows += rows_for("AST", "ast_pre", "ast_post")
    rows += rows_for("ALT", "alt_pre", "alt_post")
    rows += rows_for("BUN", "bun_pre", "bun_post")
    rows += rows_for("CREA", "crea_pre", "crea_post")
    res = pd.DataFrame(rows, columns=["指标", "时点", "治疗组", "对照组", "组间统计量", "组间P值"])
    save(res, "表9 两组患者治疗前后安全性指标比较（x±s）")

def main():
    df = pd.read_csv(DATA_PATH)
    table1(df)
    table2(df)
    table3(df)
    table4(df)
    table5(df)
    table6(df)
    table7(df)
    table8(df)
    table9(df)

if __name__ == "__main__":
    main()
