import os
import re
import pandas as pd
import numpy as np

INPUT_PATH = "/Users/jiangzixi/Downloads/数据分析/大论文课题数据收集.xlsx"
OUTPUT_PATH = "/Users/jiangzixi/Downloads/数据分析/大论文课题数据收集_清洗.csv"

def _clean_name(x):
    if not isinstance(x, str):
        x = str(x)
    x = x.strip()
    x = re.sub(r"\s+", "", x)
    x = x.replace("（", "(").replace("）", ")")
    return x

def _contains_any(s, keys):
    for k in keys:
        if k in s:
            return True
    return False

def _find_col(cols, syns, indicators=None):
    res = []
    for c in cols:
        cc = _clean_name(c)
        if _contains_any(cc, syns):
            if indicators is None or _contains_any(cc, indicators):
                res.append(c)
    return res

def _pick_one(cols, syns, indicators):
    found = _find_col(cols, syns, indicators)
    if found:
        return found[0]
    return None

def _to_numeric(s):
    return pd.to_numeric(s, errors="coerce")

def _to_cm(series):
    v = _to_numeric(series)
    med = v.dropna().median() if v.notna().any() else np.nan
    if pd.notna(med) and med > 10:
        return v / 10.0
    return v

def _calc_bsa(height_cm, weight_kg):
    h = _to_numeric(height_cm)
    w = _to_numeric(weight_kg)
    return 0.006 * h + 0.013 * w - 0.153

def _calc_lvm(ivst_cm, lvpwt_cm, lvedd_cm):
    i = _to_numeric(ivst_cm)
    p = _to_numeric(lvpwt_cm)
    d = _to_numeric(lvedd_cm)
    return 0.8 * 1.04 * ((d + i + p) ** 3 - d ** 3) + 0.6

def _calc_lvmi(lvm_g, bsa_m2):
    l = _to_numeric(lvm_g)
    b = _to_numeric(bsa_m2)
    return l / b

def _classify_bp(sbp_pre, dbp_pre, sbp_post, dbp_post):
    sp0 = _to_numeric(sbp_pre)
    dp0 = _to_numeric(dbp_pre)
    sp1 = _to_numeric(sbp_post)
    dp1 = _to_numeric(dbp_post)
    if pd.isna(sp0) or pd.isna(dp0) or pd.isna(sp1) or pd.isna(dp1):
        return None
    d_dbp = dp0 - dp1
    d_sbp = sp0 - sp1
    dbp_post_normal = dp1 < 90
    if (d_dbp >= 10 and dbp_post_normal) or (d_dbp >= 20):
        return "显效"
    if (d_dbp < 10 and dbp_post_normal) or (10 <= d_dbp <= 19) or (d_sbp >= 30):
        return "有效"
    if sp1 > sp0 or dp1 > dp0:
        return "加重"
    return "无效"

def _classify_tcm(score_pre, score_post):
    s0 = _to_numeric(score_pre)
    s1 = _to_numeric(score_post)
    if pd.isna(s0) or s0 == 0 or pd.isna(s1):
        return None
    rate = (s0 - s1) / s0 * 100.0
    if rate >= 90:
        return "痊愈"
    if rate >= 70:
        return "显效"
    if rate >= 30:
        return "有效"
    return "无效"

def _sum_cols(df, cols):
    vals = []
    for c in cols:
        if c in df.columns:
            vals.append(_to_numeric(df[c]))
    if not vals:
        return pd.Series([np.nan] * len(df))
    return pd.DataFrame(vals).T.sum(axis=1, min_count=1)

def _standardize(df):
    df = df.copy()
    df.columns = [_clean_name(c) for c in df.columns]
    pre_inds = ["治疗前", "初诊", "基线", "入组前"]
    post_inds = ["治疗后", "12周", "末次", "随访后"]
    base_map = {
        "patient_id": ["患者编号", "编号", "ID", "病历号"],
        "group": ["分组", "组别"],
        "sex": ["性别"],
        "age": ["年龄", "年龄(岁)", "年龄（岁）"],
        "height_cm": ["身高", "身高cm", "身高（cm）"],
        "weight_kg": ["体重", "体重kg", "体重（kg）"],
        "ht_grade": ["高血压分级"],
        "risk": ["危险分层"],
        "disease_months": ["病程", "病程(月)", "病程（月）"],
        "comorbidity_chd": ["冠心病"],
        "comorbidity_diabetes": ["糖尿病"],
        "comorbidity_lacunar": ["腔隙性脑梗死"],
    }
    for k, syns in base_map.items():
        c = _pick_one(df.columns, syns, None)
        if c and k not in df.columns:
            df.rename(columns={c: k}, inplace=True)
    sbp_pre_col = _pick_one(df.columns, ["收缩压", "SBP"], pre_inds)
    dbp_pre_col = _pick_one(df.columns, ["舒张压", "DBP"], pre_inds)
    sbp_post_col = _pick_one(df.columns, ["收缩压", "SBP"], post_inds)
    dbp_post_col = _pick_one(df.columns, ["舒张压", "DBP"], post_inds)
    if sbp_pre_col:
        df.rename(columns={sbp_pre_col: "sbp_pre"}, inplace=True)
    if dbp_pre_col:
        df.rename(columns={dbp_pre_col: "dbp_pre"}, inplace=True)
    if sbp_post_col:
        df.rename(columns={sbp_post_col: "sbp_post"}, inplace=True)
    if dbp_post_col:
        df.rename(columns={dbp_post_col: "dbp_post"}, inplace=True)
    ivst_pre_col = _pick_one(df.columns, ["IVST", "IVSd", "室间隔厚度"], pre_inds)
    ivst_post_col = _pick_one(df.columns, ["IVST", "IVSd", "室间隔厚度"], post_inds)
    lvpwt_pre_col = _pick_one(df.columns, ["LVPWT", "LVPWd", "左室后壁厚度"], pre_inds)
    lvpwt_post_col = _pick_one(df.columns, ["LVPWT", "LVPWd", "左室后壁厚度"], post_inds)
    lvedd_pre_col = _pick_one(df.columns, ["LVEDD", "LVDd", "左室舒张末期内径"], pre_inds)
    lvedd_post_col = _pick_one(df.columns, ["LVEDD", "LVDd", "左室舒张末期内径"], post_inds)
    if ivst_pre_col:
        df.rename(columns={ivst_pre_col: "ivst_pre"}, inplace=True)
    if ivst_post_col:
        df.rename(columns={ivst_post_col: "ivst_post"}, inplace=True)
    if lvpwt_pre_col:
        df.rename(columns={lvpwt_pre_col: "lvpwt_pre"}, inplace=True)
    if lvpwt_post_col:
        df.rename(columns={lvpwt_post_col: "lvpwt_post"}, inplace=True)
    if lvedd_pre_col:
        df.rename(columns={lvedd_pre_col: "lvedd_pre"}, inplace=True)
    if lvedd_post_col:
        df.rename(columns={lvedd_post_col: "lvedd_post"}, inplace=True)
    lad_pre_col = _pick_one(df.columns, ["LAD", "左心房内径"], pre_inds)
    lad_post_col = _pick_one(df.columns, ["LAD", "左心房内径"], post_inds)
    if lad_pre_col:
        df.rename(columns={lad_pre_col: "lad_pre"}, inplace=True)
    if lad_post_col:
        df.rename(columns={lad_post_col: "lad_post"}, inplace=True)
    pra_pre_col = _pick_one(df.columns, ["PRA", "肾素"], pre_inds)
    pra_post_col = _pick_one(df.columns, ["PRA", "肾素"], post_inds)
    ald_pre_col = _pick_one(df.columns, ["ALD", "醛固酮"], pre_inds)
    ald_post_col = _pick_one(df.columns, ["ALD", "醛固酮"], post_inds)
    adrr_pre_col = _pick_one(df.columns, ["ADRR", "肾素/醛固酮"], pre_inds)
    adrr_post_col = _pick_one(df.columns, ["ADRR", "肾素/醛固酮"], post_inds)
    if pra_pre_col:
        df.rename(columns={pra_pre_col: "pra_pre"}, inplace=True)
    if pra_post_col:
        df.rename(columns={pra_post_col: "pra_post"}, inplace=True)
    if ald_pre_col:
        df.rename(columns={ald_pre_col: "ald_pre"}, inplace=True)
    if ald_post_col:
        df.rename(columns={ald_post_col: "ald_post"}, inplace=True)
    if adrr_pre_col:
        df.rename(columns={adrr_pre_col: "adrr_pre"}, inplace=True)
    if adrr_post_col:
        df.rename(columns={adrr_post_col: "adrr_post"}, inplace=True)
    ast_pre_col = _pick_one(df.columns, ["AST", "天冬氨酸转氨酶"], pre_inds)
    ast_post_col = _pick_one(df.columns, ["AST", "天冬氨酸转氨酶"], post_inds)
    alt_pre_col = _pick_one(df.columns, ["ALT", "丙氨酸转氨酶"], pre_inds)
    alt_post_col = _pick_one(df.columns, ["ALT", "丙氨酸转氨酶"], post_inds)
    bun_pre_col = _pick_one(df.columns, ["BUN", "尿素"], pre_inds)
    bun_post_col = _pick_one(df.columns, ["BUN", "尿素"], post_inds)
    crea_pre_col = _pick_one(df.columns, ["CREA", "肌酐"], pre_inds)
    crea_post_col = _pick_one(df.columns, ["CREA", "肌酐"], post_inds)
    if ast_pre_col:
        df.rename(columns={ast_pre_col: "ast_pre"}, inplace=True)
    if ast_post_col:
        df.rename(columns={ast_post_col: "ast_post"}, inplace=True)
    if alt_pre_col:
        df.rename(columns={alt_pre_col: "alt_pre"}, inplace=True)
    if alt_post_col:
        df.rename(columns={alt_post_col: "alt_post"}, inplace=True)
    if bun_pre_col:
        df.rename(columns={bun_pre_col: "bun_pre"}, inplace=True)
    if bun_post_col:
        df.rename(columns={bun_post_col: "bun_post"}, inplace=True)
    if crea_pre_col:
        df.rename(columns={crea_pre_col: "crea_pre"}, inplace=True)
    if crea_post_col:
        df.rename(columns={crea_post_col: "crea_post"}, inplace=True)
    main_sym = ["眩晕", "头痛", "胸闷", "呕吐痰涎", "头如裹"]
    second_sym = ["肢体困重", "食少", "失眠", "口淡", "心悸"]
    for s in main_sym + second_sym:
        pre_c = _pick_one(df.columns, [s], pre_inds)
        post_c = _pick_one(df.columns, [s], post_inds)
        if pre_c:
            df.rename(columns={pre_c: f"{s}_pre"}, inplace=True)
        if post_c:
            df.rename(columns={post_c: f"{s}_post"}, inplace=True)
    return df

def _compute_derived(df):
    df = df.copy()
    if "height_cm" in df.columns and "weight_kg" in df.columns:
        df["bsa_m2"] = _calc_bsa(df["height_cm"], df["weight_kg"])
    ivst_pre_cm = _to_cm(df["ivst_pre"]) if "ivst_pre" in df.columns else pd.Series([np.nan] * len(df))
    lvpwt_pre_cm = _to_cm(df["lvpwt_pre"]) if "lvpwt_pre" in df.columns else pd.Series([np.nan] * len(df))
    lvedd_pre_cm = _to_cm(df["lvedd_pre"]) if "lvedd_pre" in df.columns else pd.Series([np.nan] * len(df))
    ivst_post_cm = _to_cm(df["ivst_post"]) if "ivst_post" in df.columns else pd.Series([np.nan] * len(df))
    lvpwt_post_cm = _to_cm(df["lvpwt_post"]) if "lvpwt_post" in df.columns else pd.Series([np.nan] * len(df))
    lvedd_post_cm = _to_cm(df["lvedd_post"]) if "lvedd_post" in df.columns else pd.Series([np.nan] * len(df))
    if "ivst_pre" in df.columns:
        df["ivst_pre"] = ivst_pre_cm
    if "lvpwt_pre" in df.columns:
        df["lvpwt_pre"] = lvpwt_pre_cm
    if "lvedd_pre" in df.columns:
        df["lvedd_pre"] = lvedd_pre_cm
    if "ivst_post" in df.columns:
        df["ivst_post"] = ivst_post_cm
    if "lvpwt_post" in df.columns:
        df["lvpwt_post"] = lvpwt_post_cm
    if "lvedd_post" in df.columns:
        df["lvedd_post"] = lvedd_post_cm
    df["lvm_pre_g"] = _calc_lvm(ivst_pre_cm, lvpwt_pre_cm, lvedd_pre_cm)
    df["lvm_post_g"] = _calc_lvm(ivst_post_cm, lvpwt_post_cm, lvedd_post_cm)
    if "bsa_m2" in df.columns:
        df["lvmi_pre_g_m2"] = _calc_lvmi(df["lvm_pre_g"], df["bsa_m2"])
        df["lvmi_post_g_m2"] = _calc_lvmi(df["lvm_post_g"], df["bsa_m2"])
    bp_eff = []
    for i in range(len(df)):
        sbp0 = df["sbp_pre"].iloc[i] if "sbp_pre" in df.columns else np.nan
        dbp0 = df["dbp_pre"].iloc[i] if "dbp_pre" in df.columns else np.nan
        sbp1 = df["sbp_post"].iloc[i] if "sbp_post" in df.columns else np.nan
        dbp1 = df["dbp_post"].iloc[i] if "dbp_post" in df.columns else np.nan
        bp_eff.append(_classify_bp(sbp0, dbp0, sbp1, dbp1))
    df["bp_efficacy"] = bp_eff
    main_sym = ["眩晕", "头痛", "胸闷", "呕吐痰涎", "头如裹"]
    second_sym = ["肢体困重", "食少", "失眠", "口淡", "心悸"]
    main_pre_cols = [f"{s}_pre" for s in main_sym if f"{s}_pre" in df.columns]
    main_post_cols = [f"{s}_post" for s in main_sym if f"{s}_post" in df.columns]
    second_pre_cols = [f"{s}_pre" for s in second_sym if f"{s}_pre" in df.columns]
    second_post_cols = [f"{s}_post" for s in second_sym if f"{s}_post" in df.columns]
    df["tcm_main_pre"] = _sum_cols(df, main_pre_cols)
    df["tcm_main_post"] = _sum_cols(df, main_post_cols)
    df["tcm_second_pre"] = _sum_cols(df, second_pre_cols)
    df["tcm_second_post"] = _sum_cols(df, second_post_cols)
    df["tcm_total_pre"] = df[["tcm_main_pre", "tcm_second_pre"]].sum(axis=1, min_count=1)
    df["tcm_total_post"] = df[["tcm_main_post", "tcm_second_post"]].sum(axis=1, min_count=1)
    df["tcm_efficacy"] = [_classify_tcm(df["tcm_total_pre"].iloc[i], df["tcm_total_post"].iloc[i]) for i in range(len(df))]
    df["lvmi_delta"] = df["lvmi_post_g_m2"] - df["lvmi_pre_g_m2"] if "lvmi_post_g_m2" in df.columns and "lvmi_pre_g_m2" in df.columns else np.nan
    df["sbp_delta"] = _to_numeric(df["sbp_post"]) - _to_numeric(df["sbp_pre"]) if "sbp_post" in df.columns and "sbp_pre" in df.columns else np.nan
    df["dbp_delta"] = _to_numeric(df["dbp_post"]) - _to_numeric(df["dbp_pre"]) if "dbp_post" in df.columns and "dbp_pre" in df.columns else np.nan
    df["pra_delta"] = _to_numeric(df["pra_post"]) - _to_numeric(df["pra_pre"]) if "pra_post" in df.columns and "pra_pre" in df.columns else np.nan
    df["ald_delta"] = _to_numeric(df["ald_post"]) - _to_numeric(df["ald_pre"]) if "ald_post" in df.columns and "ald_pre" in df.columns else np.nan
    df["adrr_delta"] = _to_numeric(df["adrr_post"]) - _to_numeric(df["adrr_pre"]) if "adrr_post" in df.columns and "adrr_pre" in df.columns else np.nan
    df["ast_delta"] = _to_numeric(df["ast_post"]) - _to_numeric(df["ast_pre"]) if "ast_post" in df.columns and "ast_pre" in df.columns else np.nan
    df["alt_delta"] = _to_numeric(df["alt_post"]) - _to_numeric(df["alt_pre"]) if "alt_post" in df.columns and "alt_pre" in df.columns else np.nan
    df["bun_delta"] = _to_numeric(df["bun_post"]) - _to_numeric(df["bun_pre"]) if "bun_post" in df.columns and "bun_pre" in df.columns else np.nan
    df["crea_delta"] = _to_numeric(df["crea_post"]) - _to_numeric(df["crea_pre"]) if "crea_post" in df.columns and "crea_pre" in df.columns else np.nan
    return df

def _select_columns(df):
    cols = [
        "patient_id", "group", "sex", "age", "height_cm", "weight_kg",
        "ht_grade", "risk", "disease_months", "comorbidity_chd", "comorbidity_diabetes", "comorbidity_lacunar",
        "sbp_pre", "dbp_pre", "sbp_post", "dbp_post", "bp_efficacy",
        "ivst_pre", "lvpwt_pre", "lvedd_pre", "ivst_post", "lvpwt_post", "lvedd_post",
        "bsa_m2", "lvm_pre_g", "lvmi_pre_g_m2", "lvm_post_g", "lvmi_post_g_m2", "lvmi_delta",
        "lad_pre", "lad_post",
        "pra_pre", "ald_pre", "adrr_pre", "pra_post", "ald_post", "adrr_post",
        "pra_delta", "ald_delta", "adrr_delta",
        "眩晕_pre", "眩晕_post", "头痛_pre", "头痛_post", "胸闷_pre", "胸闷_post", "呕吐痰涎_pre", "呕吐痰涎_post", "头如裹_pre", "头如裹_post",
        "肢体困重_pre", "肢体困重_post", "食少_pre", "食少_post", "失眠_pre", "失眠_post", "口淡_pre", "口淡_post", "心悸_pre", "心悸_post",
        "tcm_main_pre", "tcm_second_pre", "tcm_total_pre",
        "tcm_main_post", "tcm_second_post", "tcm_total_post", "tcm_efficacy",
        "ast_pre", "alt_pre", "bun_pre", "crea_pre", "ast_post", "alt_post", "bun_post", "crea_post",
        "ast_delta", "alt_delta", "bun_delta", "crea_delta",
        "sbp_delta", "dbp_delta",
    ]
    existing = [c for c in cols if c in df.columns]
    return df[existing]

def main():
    df = pd.read_excel(INPUT_PATH, sheet_name=0)
    df = _standardize(df)
    df = _compute_derived(df)
    df = _select_columns(df)
    df.to_csv(OUTPUT_PATH, index=False)

if __name__ == "__main__":
    main()
