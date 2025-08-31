#!/usr/bin/env python3
import os
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import html

def parse_xbrl_file(xbrl_file):
    """使用XML解析XBRL文件并提取所有数据点"""
    # 定义命名空间
    namespaces = {
        'xbrli': 'http://www.xbrl.org/2003/instance',
        'us-gaap': 'http://fasb.org/us-gaap/2024',
        'aapl': 'http://www.apple.com/20240928',
        'dei': 'http://xbrl.sec.gov/dei/2024',
        'link': 'http://www.xbrl.org/2003/linkbase',
        'xlink': 'http://www.w3.org/1999/xlink'
    }
    
    # 尝试解析XML文件
    try:
        tree = ET.parse(xbrl_file)
        root = tree.getroot()
    except ET.ParseError as e:
        print(f"XML解析错误: {e}")
        print("请确保XML文件格式正确")
        return {}
    
    # 创建数据字典
    data = {}
    
    # 提取所有上下文ID和对应的期间信息
    contexts = {}
    for context in root.findall('.//{http://www.xbrl.org/2003/instance}context'):
        context_id = context.get('id')
        period = context.find('.//{http://www.xbrl.org/2003/instance}period')
        
        # 检查是否有开始和结束日期（期间）
        start_date = period.find('.//{http://www.xbrl.org/2003/instance}startDate')
        end_date = period.find('.//{http://www.xbrl.org/2003/instance}endDate')
        
        if start_date is not None and end_date is not None:
            contexts[context_id] = {
                'start_date': start_date.text,
                'end_date': end_date.text
            }
        # 检查是否为即时日期
        instant = period.find('.//{http://www.xbrl.org/2003/instance}instant')
        if instant is not None:
            contexts[context_id] = {
                'instant': instant.text
            }
    
    # 提取所有财务数据
    for ns_prefix, ns_uri in namespaces.items():
        # 查找所有带有单位引用的元素
        for elem in root.findall('.//{' + ns_uri + '}*[@unitRef]'):
            tag = elem.tag.split('}')[-1]  # 移除命名空间前缀
            context_ref = elem.get('contextRef')
            unit_ref = elem.get('unitRef')
            decimals = elem.get('decimals')
            
            # 只处理有文本内容的元素
            if elem.text and elem.text.strip():
                # 创建完整的标签（包含命名空间前缀）
                full_tag = f"{ns_prefix}:{tag}"
                
                # 如果标签不在数据字典中，初始化为空列表
                if full_tag not in data:
                    data[full_tag] = []
                
                # 尝试转换为数值
                try:
                    if unit_ref == 'usdPerShare':
                        value = float(elem.text)
                    else:
                        value = int(elem.text)
                except ValueError:
                    value = elem.text
                
                # 添加数据点，包含上下文信息
                data_point = {
                    'value': value,
                    'context': context_ref,
                    'unit': unit_ref
                }
                
                # 如果有上下文信息，添加期间数据
                if context_ref in contexts:
                    data_point['period'] = contexts[context_ref]
                
                data[full_tag].append(data_point)
    
    # 创建一个简化的数据字典，只包含最新的财务数据
    simplified_data = {}
    for key, values in data.items():
        if values:  # 确保有数据
            # 对于每个标签，选择最新的数据点
            latest_value = values[0]['value']  # 默认使用第一个值
            
            # 如果有多个值，尝试找出最新的
            if len(values) > 1:
                # 由于日期排序可能复杂，我们简单地使用第一个值
                # 在实际应用中，可以实现更复杂的日期比较逻辑
                latest_value = values[0]['value']
            
            # 存储简化的数据
            simplified_data[key] = latest_value
    
    return simplified_data

def format_number(number, decimals=0):
    """格式化数字为易读的格式"""
    if isinstance(number, int):
        return f"{number:,}"
    elif isinstance(number, float):
        return f"{number:,.{decimals}f}"
    return str(number)

def update_html_template(template_file, data, output_file):
    """更新HTML模板中的占位符"""
    with open(template_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f, 'html.parser')
    
    # 特殊处理：添加固定资产净值
    if 'us-gaap:PropertyPlantAndEquipmentNet' in data:
        property_rows = soup.find_all('td', string='Property plant and equipment net')
        for row in property_rows:
            parent_row = row.parent
            # 检查是否已经有数据单元格
            if len(parent_row.find_all('td')) == 1:  # 只有标签单元格
                # 添加两个数据单元格
                value = format_number(data['us-gaap:PropertyPlantAndEquipmentNet'])
                value_cell1 = soup.new_tag('td')
                value_cell1.string = value
                value_cell2 = soup.new_tag('td')
                value_cell2.string = value
                parent_row.append(value_cell1)
                parent_row.append(value_cell2)
    
    # 查找所有包含[Amount]的表格单元格
    cells = soup.find_all('td')
    for cell in cells:
        if cell.string and '[Amount]' in cell.string:
            # 根据单元格内容确定要填充的数据
            parent_row = cell.parent
            first_cell = parent_row.find('td')
            if first_cell:
                label = first_cell.get_text().strip().lower()
                
                # 根据标签匹配数据
                value = None
                
                # 净收入
                if 'net income' in label and 'us-gaap:NetIncomeLoss' in data:
                    value = format_number(data['us-gaap:NetIncomeLoss'])
                
                # 每股收益
                elif 'earnings per share' in label and 'basic' in label and 'us-gaap:EarningsPerShareBasic' in data:
                    value = format_number(data['us-gaap:EarningsPerShareBasic'], 2)
                elif 'earnings per share' in label and 'diluted' in label and 'us-gaap:EarningsPerShareDiluted' in data:
                    value = format_number(data['us-gaap:EarningsPerShareDiluted'], 2)
                
                # 总资产
                elif label == 'total assets' and 'us-gaap:Assets' in data:
                    value = format_number(data['us-gaap:Assets'])
                
                # 流动资产
                elif label == 'total current assets' and 'us-gaap:AssetsCurrent' in data:
                    value = format_number(data['us-gaap:AssetsCurrent'])
                
                # 非流动资产
                elif label == 'total non-current assets' and 'us-gaap:AssetsNoncurrent' in data:
                    value = format_number(data['us-gaap:AssetsNoncurrent'])
                
                # 固定资产净值
                elif label == 'property plant and equipment net' and 'us-gaap:PropertyPlantAndEquipmentNet' in data:
                    value = format_number(data['us-gaap:PropertyPlantAndEquipmentNet'])
                
                # 非流动可交易证券
                elif 'marketable securities' in label and label.startswith('non-current') and 'us-gaap:MarketableSecuritiesNoncurrent' in data:
                    value = format_number(data['us-gaap:MarketableSecuritiesNoncurrent'])
                elif 'marketable securities' in label and not label.startswith('total') and not label.startswith('current') and 'us-gaap:MarketableSecuritiesNoncurrent' in data:
                    value = format_number(data['us-gaap:MarketableSecuritiesNoncurrent'])
                
                # 其他非流动资产
                elif 'other non-current assets' in label and 'us-gaap:OtherAssetsNoncurrent' in data:
                    value = format_number(data['us-gaap:OtherAssetsNoncurrent'])
                
                # 现金和现金等价物
                elif 'cash and cash equivalents' in label and 'us-gaap:CashAndCashEquivalentsAtCarryingValue' in data:
                    value = format_number(data['us-gaap:CashAndCashEquivalentsAtCarryingValue'])
                
                # 可交易证券（流动）
                elif 'marketable securities' in label and 'us-gaap:MarketableSecuritiesCurrent' in data:
                    value = format_number(data['us-gaap:MarketableSecuritiesCurrent'])
                
                # 应收账款净额
                elif 'accounts receivable' in label and 'us-gaap:AccountsReceivableNetCurrent' in data:
                    value = format_number(data['us-gaap:AccountsReceivableNetCurrent'])
                
                # 库存
                elif 'inventories' in label and 'us-gaap:InventoryNet' in data:
                    value = format_number(data['us-gaap:InventoryNet'])
                
                # 供应商非贸易应收款
                elif 'vendor non-trade receivables' in label and 'us-gaap:NontradeReceivablesCurrent' in data:
                    value = format_number(data['us-gaap:NontradeReceivablesCurrent'])
                
                # 其他流动资产
                elif 'other current assets' in label and 'us-gaap:OtherAssetsCurrent' in data:
                    value = format_number(data['us-gaap:OtherAssetsCurrent'])
                
                # 总负债
                elif label == 'total liabilities' and 'us-gaap:Liabilities' in data:
                    value = format_number(data['us-gaap:Liabilities'])
                
                # 股东权益
                elif label == 'total shareholders\' equity' and 'us-gaap:StockholdersEquity' in data:
                    value = format_number(data['us-gaap:StockholdersEquity'])
                
                # 收入
                elif label == 'net sales' and 'us-gaap:Revenue' in data:
                    value = format_number(data['us-gaap:Revenue'])
                elif label == 'net sales' and 'us-gaap:SalesRevenueNet' in data:
                    value = format_number(data['us-gaap:SalesRevenueNet'])
                elif label == 'net sales' and 'us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax' in data:
                    value = format_number(data['us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax'])
                
                # 销售成本
                elif label == 'cost of sales' and 'us-gaap:CostOfGoodsAndServicesSold' in data:
                    value = format_number(data['us-gaap:CostOfGoodsAndServicesSold'])
                
                # 毛利润
                elif label == 'gross margin' and 'us-gaap:GrossProfit' in data:
                    value = format_number(data['us-gaap:GrossProfit'])
                
                # 研发费用
                elif 'research and development' in label and 'us-gaap:ResearchAndDevelopmentExpense' in data:
                    value = format_number(data['us-gaap:ResearchAndDevelopmentExpense'])
                
                # 销售和管理费用
                elif ('selling' in label and 'general' in label and 'administrative' in label) and 'us-gaap:SellingGeneralAndAdministrativeExpense' in data:
                    value = format_number(data['us-gaap:SellingGeneralAndAdministrativeExpense'])
                
                # 运营费用
                elif 'total operating expenses' in label and 'us-gaap:OperatingExpenses' in data:
                    value = format_number(data['us-gaap:OperatingExpenses'])
                
                # 运营收入
                elif 'operating income' in label and 'us-gaap:OperatingIncomeLoss' in data:
                    value = format_number(data['us-gaap:OperatingIncomeLoss'])
                
                # 其他收入/支出
                elif 'other income' in label and 'us-gaap:OtherIncomeExpenseNet' in data:
                    value = format_number(data['us-gaap:OtherIncomeExpenseNet'])
                
                # 税前收入
                elif 'income before provision for income taxes' in label and 'us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest' in data:
                    value = format_number(data['us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest'])
                
                # 所得税
                elif 'provision for income taxes' in label and 'us-gaap:IncomeTaxExpenseBenefit' in data:
                    value = format_number(data['us-gaap:IncomeTaxExpenseBenefit'])
                
                # 如果找到匹配的数据，更新单元格内容
                if value:
                    cell.string = value
    
    # 保存更新后的HTML
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(str(soup))

def process_all_templates(template_parts, data, output_dir):
    """处理所有模板部分"""
    os.makedirs(output_dir, exist_ok=True)
    
    for i, template_file in enumerate(template_parts, 1):
        output_file = os.path.join(output_dir, f"filled_report_part{i}.html")
        update_html_template(template_file, data, output_file)
    
    # 创建索引文件
    create_index_file(output_dir, len(template_parts))

def create_index_file(output_dir, num_parts):
    """创建索引HTML文件"""
    index_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Apple Inc. - Annual Report 2024 (Filled)</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }
        h1 {
            text-align: center;
            margin-bottom: 30px;
        }
        ul {
            list-style-type: none;
            padding: 0;
        }
        li {
            margin-bottom: 10px;
        }
        a {
            color: #0066cc;
            text-decoration: none;
            padding: 5px 10px;
            border-radius: 5px;
            display: inline-block;
            transition: background-color 0.3s;
        }
        a:hover {
            background-color: #f5f5f5;
        }
    </style>
</head>
<body>
    <h1>Apple Inc. Annual Report 2024 (Filled)</h1>
    <p>这是根据XBRL数据填充的年报模板：</p>
    
    <ul>
"""
    
    for i in range(1, num_parts + 1):
        index_content += f'        <li><a href="filled_report_part{i}.html">第{i}部分</a></li>\n'
    
    index_content += """    </ul>
    
    <p>注意：此报告基于XBRL数据自动生成，可能需要进一步校对和完善。</p>
</body>
</html>"""
    
    with open(os.path.join(output_dir, "index.html"), 'w', encoding='utf-8') as f:
        f.write(index_content)

def main():
    # 定义文件路径
    xbrl_file = "aapl-20240928_htm.xml"
    template_parts = [
        "apple_annual_report_template_part1.html",
        "apple_annual_report_template_part2.html",
        "apple_annual_report_template_part3.html",
        "apple_annual_report_template_part4.html",
        "apple_annual_report_template_part5.html",
        "apple_annual_report_template_part6.html",
        "apple_annual_report_template_part7.html",
        "apple_annual_report_template_part8.html"
    ]
    output_dir = "filled_report"
    
    # 解析XBRL文件
    print(f"正在解析XBRL文件: {xbrl_file}")
    data = parse_xbrl_file(xbrl_file)
    
    # 打印提取的数据点数量
    print(f"成功提取 {len(data)} 种不同类型的数据点")
    
    # 处理所有模板
    print(f"正在更新HTML模板...")
    process_all_templates(template_parts, data, output_dir)
    
    print(f"处理完成! 结果保存在 {output_dir} 目录")
    print(f"请打开 {os.path.join(output_dir, 'index.html')} 查看填充后的年报")

if __name__ == "__main__":
    main()