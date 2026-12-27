"""Static illustration. Inputs use one currency and unit."""
import argparse
import math
import re


def scenario(assets, spend, income, mix, reserved, drop):
    if not re.fullmatch('[0-9]{3}', mix) or sum(map(int, mix)) != 10:
        raise ValueError("配置需为三位数且各位之和为 10，例如 433")
    if not all(math.isfinite(x) and x >= 0 for x in (assets, spend, income, reserved, *drop)):
        raise ValueError("金额和跌幅须为有限非负数")
    if not assets or not spend or max(drop) > 100:
        raise ValueError("资产与年支出须大于零，跌幅不能超过 100%")
    core, lever, cash = [assets * int(i) / 10 for i in mix]
    gap = max(spend - income, 0)
    after = core * (1 - drop[0]/100) + lever * (1 - drop[1]/100) + cash
    return {
        "单倍仓": core, "两倍仓": lever, "防御仓": cash,
        "已圈定需求": reserved, "圈定缺口": max(0, reserved-cash),
        "未圈定防御余额": max(0, cash-reserved),
        "初始单日敞口倍数": (core+2*lever)/assets,
        "年度净缺口": gap, "初始净提领率%": 100*gap/assets,
        "防御仓覆盖年数（收入中断）": cash/spend,
        "防御仓覆盖年数（收入持续）": cash/gap if gap else "收入覆盖支出",
        "压力后总资产": after, "组合跌幅%": (assets-after)/assets*100,
        "压力后净提领率%": 100*gap/after if after else "资产归零，比例无定义",
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("assets", "spend", "income", "reserved"):
        p.add_argument("--"+key, type=float, required=key in ("assets", "spend"), default=0.)
    p.add_argument("--mix", required=True)
    p.add_argument("--drop", type=float, nargs=2, required=True, metavar=("CORE_PCT", "LEVER_PCT"))
    try:
        result = scenario(**vars(p.parse_args()))
    except ValueError as exc:
        p.error(str(exc))
    print("静态情景，防御仓不跌且可用于所列支出。忽略税费、汇率、通胀与融资变化。")
    for label, value in result.items():
        print(label, round(value, 4) if isinstance(value, float) else value)
