# china-airline-retirement-analyzer
中国航司窄体机退役分析系统

## 项目简介
这是一个基于Streamlit的Web应用，用于分析中国航司窄体机未来退役趋势。
## 主要功能
- 上传主数据文件和详细数据文件
- 自定义退役标准参数
- 选择分析航司集团
- 生成详细的退役预测报告
- 可视化图表展示
- Excel结果导出

## 技术栈
- **前端**: Streamlit
- **数据处理**: Pandas, NumPy
- **可视化**: Plotly, Matplotlib, Seaborn
- **文件处理**: Openpyxl

## 部署链接
[在Streamlit Cloud上查看]

## 本地运行
```bash
# 1. 克隆仓库
git clone https://github.com/您的用户名/china-airline-retirement-analyzer.git

# 2. 进入目录
cd china-airline-retirement-analyzer

# 3. 安装依赖
pip install -r requirements.txt

# 4. 运行应用
streamlit run app.py