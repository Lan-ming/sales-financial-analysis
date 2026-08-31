#%%
import pandas as pd
import matplotlib.pyplot as plt

# 展示中文
# 设置 中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Noto Sans CJK SC']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
DATA_FILE = r"D:\我的项目\项目一 数据集\sales_data.csv"   # 数据文件（相对路径，放在项目根目录下的 data/ 里）
EXCEL_FILE = r"D:\我的项目\项目一\financial_report.xlsx"   # Excel 报表输出位置

df = pd.read_csv(DATA_FILE)
df.columns         # 查看全部的列名
df.shape           # 查看多少行多少列
# ===== 只保留2023年数据（删掉2024年1月1日的3条）=====
df['Sale_Date'] = pd.to_datetime(df['Sale_Date'])
df = df[df['Sale_Date'].dt.year == 2023]
# 数据体检
# ============================================================
print("\n=== 缺失值检查 ===")
print(df.isnull().sum())
# 关键检查：实际收入 Sales_Amount 跟"单价×数量"和"折扣"对不对得上
theory = df['Unit_Price'] * df['Quantity_Sold']   # 原价总额
print("\n=== 收入口径诊断（相关系数接近0说明对不上，二者没有关系）===")
print("实际收入 与 原价总额 相关系数:", round(df['Sales_Amount'].corr(theory), 3))   #corr相关性 （实际收入与原价总额的相关性）
print("实际收入 与 折扣率  相关系数:", round(df['Sales_Amount'].corr(df['Discount']), 3)) #corr相关性 （实际收入与折扣的相关性）

# ============================================================
# 原数据 Sales_Amount 跟业务对不上（相关系数≈0，是随机数），
# 所以按正常业务规则重建：实际收入 = 单价 × 数量 × (1 - 折扣率)
# 计算财务指标 (考虑折扣)
# 实际到手收入  Sales_Amount
df['理论金额'] = df['Unit_Price'] * df['Quantity_Sold']  # 原价总额
df['实际收入'] = (df['理论金额'] * (1 - df['Discount'])).round(2)  # 折扣后
df['折扣损失'] = df['理论金额'] - df['实际收入']  # 让利金额 = 原价总额 - 折扣后实际收入
df['成本总额'] = df['Unit_Cost'] * df['Quantity_Sold']  # 总成本
df['实际利润'] = df['实际收入'] - df['成本总额']  # 利润 = 实际收入 - 总成本
df['毛利率'] = (df['实际利润'] / df['实际收入'] * 100).round(1)  # 毛利率% = 利润 / 实际收入
df['成本率'] = (df['Unit_Cost'] / df['Unit_Price']).round(3)      # 成本占单价比重 成本/标价
df['盈亏平衡折扣'] = (1 - df['成本率']).round(3)                   # 保本最大折扣
#        "盈亏平衡" 就是让 利润 = 0
#        实际收入 = 原价 × 数量 × (1 - 折扣率)
#        原价 × (1 - 折扣率) = 单位成本
#        原价 × 数量 × (1 - 折扣率) = 单位成本 × 数量
#        1 - 折扣率 = 单位成本 ÷ 原价
#        折扣率 = 1 - 单位成本 ÷ 原价
print(df)
print('-----------------------------------------------------------------------')

# 实际经营情况
# ============================================================
profit = df['实际利润']
loss_count = df[df['实际利润'] < 0]  # 亏损订单
total_count = len(df)  # 总订单数
print("\n=== 整体经营概况 ===")
print(f'总订单数: {total_count}')
print(f"总收入: {df['实际收入'].sum():,.0f} 元")
print(f"总成本: {df['成本总额'].sum():,.0f} 元")
print(f"总利润: {profit.sum():,.0f} 元")
print(f"整体毛利率: {profit.sum()/df['实际收入'].sum()*100:.1f}%")
print(f"亏损订单数: {len(loss_count)}")
print(f'亏损订单数占比：{len(loss_count)/total_count*100:.1f}%')
print(f"平均成本率: {df['成本率'].mean()*100:.1f}%  (即毛利空间约 {100-df['成本率'].mean()*100:.1f}%)")
print(f"平均折扣率: {df['Discount'].mean()*100:.1f}%")
print(f"盈亏平衡折扣中位数: {df['盈亏平衡折扣'].median()*100:.1f}%")
# 只保留有利润的订单（实际利润>0) 盈利订单
df_profit = df[df['实际利润'] > 0]
print(f'总订单数:{len(df)}')
print(f'盈利订单数:{len(df_profit)}')
print(f'盈利占比订单数:{len(df_profit)/len(df)*100:.1f}%')
print('-----------------------------------------------------------------------')

# 品类汇总
# ============================================================
Category_Summary = df.groupby('Product_Category').agg(
    订单数=('Product_ID', 'count'),
    实际收入=('实际收入', 'sum'),
    成本总额=('成本总额', 'sum'),
    实际利润=('实际利润', 'sum'),
    亏损占比=('实际利润', lambda s: round((s < 0).mean() * 100, 1)),
).reset_index()
Category_Summary['毛利率'] = (Category_Summary['实际利润'] / Category_Summary['实际收入'] * 100).round(1)
Category_Summary = Category_Summary.sort_values('毛利率', ascending=False)
Category_Summary.columns = ['品类', '订单数', '实际收入', '成本总额', '实际利润', '亏损占比%', '毛利率%']
print("\n=== 品类经营汇总 ===")
print(Category_Summary.to_string(index=False))

# 区域汇总
# ============================================================
Regional = df.groupby('Region').agg(
    订单数=('Product_ID', 'count'),
    实际收入=('实际收入', 'sum'),
    实际利润=('实际利润', 'sum'),
    亏损占比=('实际利润', lambda s: round((s < 0).mean() * 100, 1)),
).reset_index()
Regional['毛利率'] = (Regional['实际利润'] / Regional['实际收入'] * 100).round(1)
Regional = Regional.sort_values('实际收入', ascending=False)
Regional.columns = ['区域', '订单数', '实际收入', '实际利润', '亏损占比%', '毛利率%']
print("\n=== 区域经营汇总 ===")
print(Regional.to_string(index=False))

# 月度销售趋势
# ============================================================
df['月份'] = pd.to_datetime(df['Sale_Date']).dt.month
monthly = df.groupby('月份')['实际收入'].sum().round(2).reset_index()
monthly.columns = ['月份', '销售额']
print("\n=== 月度销售趋势 ===")
print(monthly.to_string(index=False))

# ============================================================
# 折扣风险分析（折扣越高越容易亏）
# ============================================================
bins = [-0.001, 0.05, 0.10, 0.15, 0.20, 0.25, 0.301]         # 分箱（bins + labels）
labels = ['0-5%', '5-10%', '10-15%', '15-20%', '20-25%', '25-30%']
# [-0.001, 0.05) → '0-5%'     折扣 0 到 5%
df['折扣档'] = pd.cut(df['Discount'], bins=bins, labels=labels)   # `cut` 是 左开右闭
#   比如某订单折扣 0.03 → 归到 `'0-5%'`；折扣 0.12 → 归到 `'10-15%'`。
disc_risk = df.groupby('折扣档', observed=True)['实际利润'].agg(
    订单数='size',  # 每组里的 "实际利润" .mean() 算出亏损比例
    亏损占比=lambda s: round((s < 0).mean() * 100, 1),  # 冒号右边：算出结果并返回；冒号左边：参数
).reset_index()
disc_risk.columns = ['折扣档位', '订单数', '亏损占比%']
print("\n=== 折扣档位 vs 亏损占比 ===")
print(disc_risk.to_string(index=False))

# 折扣控制情景模拟（如果折扣统一控制在10%以内）
# ============================================================
scenario = []   # 场景
for name, cap in [('现状（不控制）', 1.0), ('折扣统一≤10%', 0.10), ('折扣统一≤9.4%', 0.094)]:
    # cap=1.0，折扣不限制；cap=0.10，规定最多打 9 折；cap=0.094，规定最多打约 9.04折
    if cap < 1.0:
        d = df['Discount'].clip(upper=cap)  # clip(upper=cap) 把超过 0.10 的折扣全部压成 0.10
    else:
        d = df['Discount']  # `clip` 直译是 "裁剪 / 夹住"，把超出边界的值，硬压回边界上
    rev = df['理论金额'] * (1 - d)  # 每单重新算实际收入
    pro = rev - df['成本总额']      # 每单重新算利润
    scenario.append({
        '情景': name,
        '总利润': round(pro.sum(), 0),
        '毛利率%': round(pro.sum() / rev.sum() * 100, 1),
        '亏损占比%': round((pro < 0).mean() * 100, 1),  # 亏钱订单比例
        '利润改善': round(pro.sum() - df['实际利润'].sum(), 0),  # 比现在多赚多少
    })
scenario = pd.DataFrame(scenario)
print("\n=== 折扣控制情景模拟 ===")
print(scenario.to_string(index=False))

# ============================================================
## 图1：品类毛利率柱状图
plt.figure(figsize=(7, 4.5))
plt.bar(Category_Summary['品类'], Category_Summary['毛利率%'], width=0.45, color='steelblue')
plt.title('各品类毛利率对比')
plt.xlabel('产品类别', loc='right')
plt.ylabel('毛利率%', loc='top')
plt.grid(axis='y', linestyle='--', alpha=0.3)
for i, v in enumerate(Category_Summary['毛利率%']):
    plt.text(i, v + 0.4 if v >= 0 else v - 1.4, f'{v}%', ha='center', fontsize=9)
plt.tight_layout()
plt.savefig('品类毛利率对比.png', dpi=200, bbox_inches='tight')

# 图2：区域销售占比饼图
plt.figure(figsize=(6.5, 4.5))
plt.pie(Regional['实际收入'], labels=Regional['区域'], autopct='%1.1f%%', startangle=90)
plt.title('各区域销售占比')
plt.legend(loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.12))
plt.tight_layout()
plt.savefig('区域销售占比.png', dpi=200, bbox_inches='tight')

# 图3：月度销售趋势折线图
plt.figure(figsize=(7, 4.5))
plt.plot(monthly['月份'], monthly['销售额'], color='purple', marker='o', linewidth=1.5)
plt.title('月度销售额趋势')
plt.xlabel('月份', loc='right')
plt.ylabel('销售额', loc='top')
plt.xticks(range(1, 13))
plt.grid(axis='y', linestyle='--', alpha=0.3)
plt.tight_layout()
plt.savefig('月度销售趋势.png', dpi=200, bbox_inches='tight')

# 图4：折扣风险曲线（折扣越高亏损占比越高）
plt.figure(figsize=(7, 4.5))
x = list(range(len(disc_risk)))
plt.plot(x, disc_risk['亏损占比%'], color='crimson', marker='o', linewidth=2)
plt.xticks(x, disc_risk['折扣档位'])
plt.title('折扣档位 vs 亏损占比（折扣风险曲线）')
plt.xlabel('折扣档位', loc='right')
plt.ylabel('亏损占比%', loc='top')
plt.grid(axis='y', linestyle='--', alpha=0.3)
for xi, v in zip(x, disc_risk['亏损占比%']):
    plt.text(xi, v + 2, f'{v}%', ha='center', fontsize=9)
plt.tight_layout()
plt.savefig('折扣风险曲线.png', dpi=200, bbox_inches='tight')

print("\n✅ 4 张图已保存")

# ============================================================
# 输出为Excel财务报表
detail = df[['Product_ID', 'Sale_Date', 'Region', 'Product_Category',
             'Unit_Price', 'Quantity_Sold', 'Discount', '理论金额',
             '实际收入', '折扣损失', '成本总额', '实际利润', '毛利率']]
detail.columns = ['订单号', '销售日期', '区域', '品类', '单价', '数量',
                  '折扣率', '理论金额', '实际收入', '折扣损失', '成本总额',
                  '实际利润', '毛利率%']
with pd.ExcelWriter(EXCEL_FILE) as writer:
    Category_Summary.to_excel(writer, sheet_name='品类汇总', index=False)
    Regional.to_excel(writer, sheet_name='销售区域', index=False)
    monthly.to_excel(writer, sheet_name='月度趋势', index=False)
    disc_risk.to_excel(writer, sheet_name='折扣风险', index=False)
    scenario.to_excel(writer, sheet_name='折扣情景模拟', index=False)
    detail.to_excel(writer, sheet_name='订单明细', index=False)
print(f"✅ Excel 财务报表已导出：{EXCEL_FILE}")

# ============================================================
# 结论与建议
print("\n" + "=" * 60)
print("【结论与建议】")
print("=" * 60)
print(f"1. 整体毛利率 {profit.sum()/df['实际收入'].sum()*100:.1f}%，亏损订单占 "
      f"{len(loss_count)/len(df)*100:.1f}%，经营处于亏损区间，问题集中在定价与折扣。")
print(f"2. 平均成本率 {df['成本率'].mean()*100:.1f}%（毛利空间仅约 "
      f"{100-df['成本率'].mean()*100:.1f}%），属高成本低毛利结构。")
print(f"3. 平均折扣 {df['Discount'].mean()*100:.1f}% 超过盈亏平衡中位数 "
      f"{df['盈亏平衡折扣'].median()*100:.1f}%，折扣失控是亏损主因。")
print(f"4. 折扣红线：0-5% 折扣亏损占比 {disc_risk.iloc[0,2]}%，25-30% 档高达 "
      f"{disc_risk.iloc[-1,2]}%，建议折扣控制在 10% 以内。")
sc = scenario[scenario['情景'] == '折扣统一≤10%'].iloc[0]
print(f"5. 量化改善：折扣统一≤10%，利润从 {profit.sum():,.0f} 变为 "
      f"{sc['总利润']:,.0f}（改善 {sc['利润改善']:,.0f}），毛利率由 "
      f"{profit.sum()/df['实际收入'].sum()*100:.1f}% 转正至 {sc['毛利率%']}%。")
print("6. 落地：①折扣压回10%以内；②按品类设折扣上限；③建折扣-亏损监控看板。")
print("=" * 60)
print("\n全部完成！")

try:
    input('\n\n运行完成！按回车键退出...')
except EOFError:
    pass