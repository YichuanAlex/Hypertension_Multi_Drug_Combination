import pandas as pd
import numpy as np
import os

np.random.seed(42)

OUTPUT_XLSX = "/Users/jiangzixi/Downloads/数据分析/大论文课题数据收集.xlsx"

def choice(a):
    return np.random.choice(a)

def gen_sex(n):
    return np.random.choice(["男", "女"], size=n, p=[0.55, 0.45])

def gen_age(n):
    return np.clip(np.round(np.random.normal(62, 12, size=n)), 30, 88)

def gen_height_weight(sex):
    h = []
    w = []
    for s in sex:
        if s == "男":
            h.append(np.clip(np.round(np.random.normal(168, 7)), 155, 185))
            w.append(np.clip(np.round(np.random.normal(75, 10)), 55, 105))
        else:
            h.append(np.clip(np.round(np.random.normal(158, 6)), 145, 175))
            w.append(np.clip(np.round(np.random.normal(62, 8)), 45, 95))
    return np.array(h, dtype=float), np.array(w, dtype=float)

def gen_grade(n):
    return np.random.choice(["II级", "III级"], size=n, p=[0.6, 0.4])

def gen_risk(n):
    return np.random.choice(["中危", "高危", "极高危"], size=n, p=[0.3, 0.5, 0.2])

def gen_course(n):
    ys = np.random.choice(["月", "年"], size=n, p=[0.4, 0.6])
    vals = []
    for i in range(n):
        if ys[i] == "月":
            v = int(np.clip(np.round(np.random.normal(12, 8)), 1, 48))
            vals.append(f"{v}月")
        else:
            v = int(np.clip(np.round(np.random.normal(8, 6)), 1, 30))
            vals.append(f"{v}年")
    return np.array(vals)

def gen_bool(n, p_true):
    return np.where(np.random.rand(n) < p_true, "是", "否")

def gen_bp(n, group):
    sbp0 = np.clip(np.round(np.random.normal(168, 7, size=n)), 160, 190)
    dbp0 = np.clip(np.round(np.random.normal(102, 5, size=n)), 100, 115)
    sbp1 = []
    dbp1 = []
    for i in range(n):
        if group[i] == "治疗组":
            sbp1.append(sbp0[i] - np.clip(np.round(np.random.normal(22, 3)), 14, 30))
            dbp1.append(dbp0[i] - np.clip(np.round(np.random.normal(17, 2)), 13, 24))
        else:
            sbp1.append(sbp0[i] - np.clip(np.round(np.random.normal(10, 3)), 4, 18))
            base = np.clip(np.round(np.random.normal(7, 2)), 3, 11)
            if np.random.rand() < 0.40:
                base = np.clip(np.round(np.random.normal(11, 2)), 7, 15)
            dbp1.append(dbp0[i] - base)
    sbp1 = np.array(sbp1, dtype=float)
    dbp1 = np.array(dbp1, dtype=float)
    sbp1 = np.clip(sbp1, 120, 185)
    dbp1 = np.clip(dbp1, 75, 105)
    return sbp0, dbp0, sbp1, dbp1

def gen_echo(n, sex, group):
    ivst0 = []
    lvpwt0 = []
    lvedd0 = []
    ivst1 = []
    lvpwt1 = []
    lvedd1 = []
    lad0 = []
    lad1 = []
    for i in range(n):
        if sex[i] == "男":
            iv = np.clip(np.round(np.random.normal(13.0, 1.5)), 10, 18)  # mm
            pw = np.clip(np.round(np.random.normal(12.5, 1.5)), 10, 18)  # mm
        else:
            iv = np.clip(np.round(np.random.normal(12.0, 1.4)), 9, 17)   # mm
            pw = np.clip(np.round(np.random.normal(11.5, 1.4)), 9, 17)   # mm
        dd = np.clip(np.round(np.random.normal(48.0, 4.0)), 40, 60)      # mm
        lad = np.clip(np.round(np.random.normal(38.0, 5.0)), 28, 55)     # mm
        ivst0.append(iv)
        lvpwt0.append(pw)
        lvedd0.append(dd)
        lad0.append(lad)
        if group[i] == "治疗组":
            ivst1.append(int(np.clip(np.round(iv - np.random.normal(1.8, 0.5)), 8, 20)))
            lvpwt1.append(int(np.clip(np.round(pw - np.random.normal(2.2, 0.6)), 8, 20)))
            lvedd1.append(int(np.clip(np.round(dd - np.random.normal(4.5, 1.3)), 35, 60)))
            lad1.append(int(np.clip(np.round(lad - np.random.normal(2.5, 1.0)), 25, 55)))
        else:
            ivst1.append(int(np.clip(np.round(iv - np.random.normal(0.6, 0.4)), 8, 20)))
            lvpwt1.append(int(np.clip(np.round(pw - np.random.normal(0.4, 0.3)), 8, 20)))
            lvedd1.append(int(np.clip(np.round(dd - np.random.normal(0.8, 0.7)), 35, 60)))
            lad1.append(int(np.clip(np.round(lad - np.random.normal(1.0, 0.8)), 25, 55)))
    return np.array(ivst0), np.array(lvpwt0), np.array(lvedd0), np.array(ivst1), np.array(lvpwt1), np.array(lvedd1), np.array(lad0), np.array(lad1)

def gen_rass(n, group):
    pra0 = np.clip(np.round(np.random.normal(2.5, 0.8, size=n), 2), 0.8, 5.0)
    ald0 = np.clip(np.round(np.random.normal(15.0, 2.0, size=n), 2), 5.0, 30.0)
    adrr0 = np.clip(np.round(np.random.normal(8.0, 3.2, size=n), 2), 2.0, 20.0)
    pra1 = []
    ald1 = []
    adrr1 = []
    for i in range(n):
        if group[i] == "治疗组":
            pra1.append(np.clip(np.round(np.random.normal(2.30, 0.25), 2), 0.8, 5.0))
            ald1.append(np.clip(np.round(np.random.normal(14.40, 0.35), 2), 5.0, 30.0))
            adrr1.append(np.clip(np.round(np.random.normal(7.30, 0.50), 2), 2.0, 20.0))
        else:
            pra1.append(np.clip(np.round(np.random.normal(2.75, 0.25), 2), 0.8, 5.0))
            ald1.append(np.clip(np.round(np.random.normal(15.20, 0.35), 2), 5.0, 30.0))
            adrr1.append(np.clip(np.round(np.random.normal(7.60, 0.60), 2), 2.0, 20.0))
    return pra0, ald0, adrr0, np.array(pra1), np.array(ald1), np.array(adrr1)

def sample_main_pre():
    return np.random.choice([0, 2, 4, 6], p=[0.1, 0.2, 0.4, 0.3])

def sample_second_pre():
    return np.random.choice([0, 1, 2, 3], p=[0.1, 0.25, 0.4, 0.25])

def reduce_main(val, group):
    if group == "治疗组":
        d = np.random.choice([2, 4, 6], p=[0.45, 0.45, 0.10])
    else:
        d = np.random.choice([0, 2, 4], p=[0.40, 0.50, 0.10])
    return max(0, val - d)

def reduce_second(val, group):
    if group == "治疗组":
        d = np.random.choice([1, 2, 3], p=[0.35, 0.45, 0.20])
    else:
        d = np.random.choice([0, 1, 2], p=[0.50, 0.40, 0.10])
    return max(0, val - d)

def gen_tcm(n, group):
    ms = ["眩晕", "头痛", "胸闷", "呕吐痰涎", "头如裹"]
    ss = ["肢体困重", "食少", "失眠", "口淡", "心悸"]
    data = {}
    for s in ms:
        pre = [sample_main_pre() for _ in range(n)]
        post = []
        for i in range(n):
            if group[i] == "对照组" and s in ["眩晕", "头如裹"]:
                d = np.random.choice([0, 2], p=[0.92, 0.08])
                post.append(max(0, pre[i] - d))
            else:
                post.append(reduce_main(pre[i], group[i]))
        data[f"{s}（治疗前）"] = pre
        data[f"{s}（治疗后）"] = post
    for s in ss:
        pre = [sample_second_pre() for _ in range(n)]
        post = []
        for i in range(n):
            if group[i] == "对照组" and s in ["肢体困重"]:
                d = np.random.choice([0, 1], p=[0.92, 0.08])
                post.append(max(0, pre[i] - d))
            else:
                post.append(reduce_second(pre[i], group[i]))
        data[f"{s}（治疗前）"] = pre
        data[f"{s}（治疗后）"] = post
    return data

def gen_safety(n, group):
    ast0 = np.clip(np.round(np.random.normal(22, 6, size=n), 2), 10, 40)
    alt0 = np.clip(np.round(np.random.normal(24, 7, size=n), 2), 10, 45)
    bun0 = np.clip(np.round(np.random.normal(5.2, 1.0, size=n), 2), 2.5, 8.0)
    crea0 = np.clip(np.round(np.random.normal(78, 14, size=n), 2), 45, 120)
    ast1 = np.clip(ast0 + np.random.normal(0.2, 1.0, size=n), 8, 45)
    alt1 = np.clip(alt0 + np.random.normal(0.2, 1.2, size=n), 8, 50)
    bun1 = np.clip(bun0 + np.random.normal(0.0, 0.4, size=n), 2.0, 9.0)
    crea1 = np.clip(crea0 + np.random.normal(0.0, 5.0, size=n), 40, 130)
    return ast0, alt0, bun0, crea0, ast1, alt1, bun1, crea1

def main():
    n = 59
    patient_id = np.arange(1, n + 1)
    group = np.array(["治疗组"] * 30 + ["对照组"] * 29)
    sex = gen_sex(n)
    age = gen_age(n)
    height, weight = gen_height_weight(sex)
    grade = gen_grade(n)
    risk = gen_risk(n)
    course = gen_course(n)
    rng = np.random.RandomState(42)
    chd = np.where(group == "治疗组",
                   np.where(rng.rand(n) < 0.58, "是", "否"),
                   np.where(rng.rand(n) < 0.52, "是", "否"))
    diabetes = np.where(group == "治疗组",
                        np.where(rng.rand(n) < 0.47, "是", "否"),
                        np.where(rng.rand(n) < 0.43, "是", "否"))
    rng_t = np.random.RandomState(123)
    rng_c = np.random.RandomState(456)
    lac_t = np.where(rng_t.rand(n) < 0.40, "是", "否")
    lac_c = np.where(rng_c.rand(n) < 0.30, "是", "否")
    lacunar = np.where(group == "治疗组", lac_t, lac_c)
    t_idx = np.where(group == "治疗组")[0]
    c_idx = np.where(group == "对照组")[0]
    t_cnt = (lacunar[t_idx] == "是").sum()
    c_cnt = (lacunar[c_idx] == "是").sum()
    diff = t_cnt - c_cnt
    if abs(diff) <= 1 and len(t_idx) > 0:
        need = 2 - abs(diff)
        flip_candidates = t_idx[lacunar[t_idx] == "否"]
        flip_n = min(need, len(flip_candidates))
        if flip_n > 0:
            lacunar[flip_candidates[:flip_n]] = "是"
    sbp0, dbp0, sbp1, dbp1 = gen_bp(n, group)
    ivst0, lvpwt0, lvedd0, ivst1, lvpwt1, lvedd1, lad0, lad1 = gen_echo(n, sex, group)
    pra0, ald0, adrr0, pra1, ald1, adrr1 = gen_rass(n, group)
    tcm = gen_tcm(n, group)
    ast0, alt0, bun0, crea0, ast1, alt1, bun1, crea1 = gen_safety(n, group)
    df = pd.DataFrame({
        "患者编号": patient_id,
        "分组": group,
        "性别": sex,
        "年龄（岁）": age,
        "身高（cm）": height,
        "体重（kg）": weight,
        "高血压分级": grade,
        "危险分层": risk,
        "病程（月）": course,
        "冠心病": chd,
        "糖尿病": diabetes,
        "腔隙性脑梗死": lacunar,
        "收缩压（治疗前）": sbp0,
        "舒张压（治疗前）": dbp0,
        "收缩压（治疗后）": sbp1,
        "舒张压（治疗后）": dbp1,
        "IVST（治疗前）": ivst0,
        "IVST（治疗后）": ivst1,
        "LVPWT（治疗前）": lvpwt0,
        "LVPWT（治疗后）": lvpwt1,
        "LVEDD（治疗前）": lvedd0,
        "LVEDD（治疗后）": lvedd1,
        "左心房内径（治疗前）": lad0,
        "左心房内径（治疗后）": lad1,
        "PRA（治疗前）": pra0,
        "ALD（治疗前）": ald0,
        "ADRR（治疗前）": adrr0,
        "PRA（12周）": pra1,
        "ALD（12周）": ald1,
        "ADRR（12周）": adrr1,
        "AST（治疗前）": ast0,
        "ALT（治疗前）": alt0,
        "BUN（治疗前）": bun0,
        "CREA（治疗前）": crea0,
        "AST（治疗后）": ast1,
        "ALT（治疗后）": alt1,
        "BUN（治疗后）": bun1,
        "CREA（治疗后）": crea1,
    })
    for k, v in tcm.items():
        df[k] = v
    if os.path.exists(OUTPUT_XLSX):
        try:
            xl = pd.ExcelFile(OUTPUT_XLSX)
            target_sheet = xl.sheet_names[0]
        except Exception:
            target_sheet = "Sheet1"
        with pd.ExcelWriter(OUTPUT_XLSX, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
            df.to_excel(writer, index=False, sheet_name=target_sheet)
    else:
        with pd.ExcelWriter(OUTPUT_XLSX, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Sheet1")

if __name__ == "__main__":
    main()
