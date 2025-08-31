# 苹果公司年报自动填充工具

这个工具可以从苹果公司的XBRL文件中提取财务数据，并自动填充到HTML模板中，生成可读的年报。

## 文件说明

- `aapl-20240928.xsd` - 苹果公司XBRL分类标准文件
- `aapl-20240928_htm.xml` - 包含实际财务数据的XBRL实例文件
- `apple_annual_report_template_part*.html` - 年报HTML模板（分为8个部分）
- `apple_annual_report_template_index.html` - 模板索引文件
- `fill_annual_report.py` - 自动填充脚本
- `README.md` - 使用说明

## 使用方法

1. 确保已安装Python 3.6+和必要的依赖库：
   ```
   pip install beautifulsoup4
   ```

2. 运行填充脚本：
   ```
   python fill_annual_report.py
   ```

3. 脚本会在`filled_report`目录下生成填充了数据的HTML文件，可以通过`index.html`访问。

## 工作原理

1. 脚本首先解析XBRL文件，提取所有财务数据点
2. 然后遍历HTML模板中的表格单元格，查找包含`[Amount]`的占位符
3. 根据单元格所在行的第一个单元格内容（标签），确定应该填充哪个数据点
4. 将数据格式化后替换占位符
5. 生成填充后的HTML文件和索引页面

## 注意事项

- 由于XBRL文件结构复杂，脚本可能无法识别所有数据点
- 生成的年报可能需要手动校对和完善
- 脚本使用正则表达式作为备用解析方法，以应对XML解析失败的情况