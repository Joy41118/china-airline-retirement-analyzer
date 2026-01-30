import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import warnings
import re
import traceback
from dateutil.relativedelta import relativedelta
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
from io import BytesIO
import tempfile
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import base64

# ====== 设置 ======
matplotlib.use('Agg')
warnings.filterwarnings('ignore')

# 设置图表样式
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['axes.labelsize'] = 14

# 设置页面配置
st.set_page_config(
    page_title="China Airline Narrow-body Retirement Analyzer",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 主色调 */
    :root {
        --primary-color: #1E88E5;
        --secondary-color: #43A047;
        --accent-color: #FF9800;
        --background-color: #F5F7FA;
        --card-color: #FFFFFF;
        --text-color: #333333;
        --border-color: #E0E0E0;
    }

    .stApp {
        background-color: var(--background-color);
    }

    /* 主标题 */
    .main-title {
        text-align: center;
        color: var(--primary-color);
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        background: linear-gradient(45deg, var(--primary-color), var(--secondary-color));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    /* 副标题 */
    .sub-title {
        text-align: center;
        color: var(--text-color);
        font-size: 1.1rem;
        margin-bottom: 2rem;
        opacity: 0.8;
    }

    /* 卡片样式 */
    .custom-card {
        background-color: var(--card-color);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid var(--primary-color);
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        transition: transform 0.3s, box-shadow 0.3s;
    }

    .custom-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 18px rgba(0,0,0,0.08);
    }

    /* 部分标题 */
    .section-header {
        color: var(--primary-color);
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid var(--primary-color);
    }

    /* 按钮样式 */
    .stButton > button {
        background: linear-gradient(45deg, var(--primary-color), #2196F3);
        color: white;
        font-weight: 600;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        transition: all 0.3s;
        box-shadow: 0 2px 8px rgba(30, 136, 229, 0.2);
    }

    .stButton > button:hover {
        background: linear-gradient(45deg, #1976D2, #2196F3);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(30, 136, 229, 0.3);
    }

    /* 成功按钮 */
    .success-button > button {
        background: linear-gradient(45deg, var(--secondary-color), #66BB6A);
        box-shadow: 0 2px 8px rgba(67, 160, 71, 0.2);
    }

    /* 警告按钮 */
    .warning-button > button {
        background: linear-gradient(45deg, var(--accent-color), #FFB74D);
        box-shadow: 0 2px 8px rgba(255, 152, 0, 0.2);
    }

    /* 进度条 */
    .stProgress > div > div > div > div {
        background: linear-gradient(45deg, var(--primary-color), var(--secondary-color));
    }

    /* 选项卡样式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #E3F2FD;
        border-radius: 8px 8px 0 0;
        padding: 1rem 1.5rem;
        font-weight: 600;
        color: var(--primary-color);
        transition: all 0.3s;
    }

    .stTabs [aria-selected="true"] {
        background-color: var(--primary-color);
        color: white;
    }

    /* 指标卡片 */
    .metric-card {
        background: linear-gradient(135deg, #FFFFFF, #F8F9FA);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        border: 1px solid var(--border-color);
        transition: all 0.3s;
    }

    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.1);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: var(--primary-color);
        margin: 0.5rem 0;
    }

    .metric-label {
        font-size: 0.9rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* 文件上传区域 */
    .upload-area {
        border: 2px dashed #BBDEFB;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
        background-color: #E3F2FD;
        transition: all 0.3s;
    }

    .upload-area:hover {
        border-color: var(--primary-color);
        background-color: #BBDEFB;
    }

    /* 工具提示 */
    .tooltip {
        position: relative;
        display: inline-block;
        border-bottom: 1px dotted #666;
        cursor: help;
    }

    .tooltip .tooltiptext {
        visibility: hidden;
        width: 200px;
        background-color: #333;
        color: #fff;
        text-align: center;
        border-radius: 6px;
        padding: 8px;
        position: absolute;
        z-index: 1;
        bottom: 125%;
        left: 50%;
        margin-left: -100px;
        opacity: 0;
        transition: opacity 0.3s;
        font-size: 0.9rem;
    }

    .tooltip:hover .tooltiptext {
        visibility: visible;
        opacity: 1;
    }
</style>
""", unsafe_allow_html=True)


# ====== 分析器类定义 ======
class ChinaAirlineRetirementAnalyzer:
    def __init__(self, base_date=None, analysis_years=None):
        # 基准日期（可从GUI设置）
        if base_date is None:
            self.base_date = datetime(2025, 12, 31)  # 默认基准日期
        else:
            if isinstance(base_date, str):
                self.base_date = datetime.strptime(base_date, '%Y-%m-%d')
            else:
                self.base_date = base_date

        # 当前年份（用于显示和部分计算）
        self.current_year = self.base_date.year

        # 分析年份范围（可从GUI设置）
        if analysis_years is None:
            self.analysis_years = list(range(2026, 2036))  # 默认2026-2035年
        else:
            self.analysis_years = analysis_years

        self.problem_data = []  # 存储有问题的数据

        # ==================== 中国航司集团分类 ====================
        self.airline_groups = {
            'Air China Group': [
                'Air China',
                'Air China Inner Mongolia',
                'Shandong Airlines',
                'Kunming Airlines',
                'Shenzhen Airlines',
                'Dalian Airlines',
                'Beijing Airlines',
                'Air Macau'
            ],
            'China Eastern Group': [
                'China Eastern Airlines',
                'China Eastern Airlines Yunnan',
                'China United Airlines',
                'China Eastern Airlines Wuhan',
                'China Eastern Airlines Jiangsu',
                'China Eastern Airlines Guangdong',
                'Shanghai Airlines',
                'Xiamen Aircraft Leasing'
            ],
            'China Southern Group': [
                'China Southern Airlines',
                'Xiamen Airlines',
                'Chongqing Airlines',
                'Hebei Airlines',
                'Jiangxi Air',
                'China Southern Airlines Guizhou',
                'China Southern Airlines Henan',
                'Zhuhai Airlines',
                'Shantou Airlines'
            ],
            'HNA Group': [
                'Tianjin Airlines',
                'Hainan Airlines',
                'Capital Airlines',
                'Lucky Air',
                'West Air',
                'Fuzhou Airlines',
                'Air Changan',
                'Urumqi Air',
                'Hong Kong Airlines',
                'Suparna Airlines',
                'GX Airlines'
            ],
            'Juneyao Group': [
                'Juneyao Air',
                '9 Air'
            ],
            'Local government': [
                'Sichuan Airlines',
                'Genghis Khan Airlines',
                'Tibet Airlines',
                'Chengdu Airlines',
                'Ruili Airlines',
                'Colorful Guizhou Airlines',
                'Air Travel',
                'Air Guilin',
                'Joy Air',
                'Qingdao Airlines',
                'Sichuan Aviation Industry Development Co'
            ],
            'Private': [
                'LongJiang Airlines',
                'China Express Airlines',
                'Greater Bay Airlines',
                'Okay Airways',
                'Donghai Airlines',
                'Cathay Pacific',
                'HK Express',
                'Spring Airlines',
                'Loong Air'
            ],
            'Other': []  # 其他未分类航司
        }

        # 建立所有航司的列表
        self.all_airlines = []
        for group_airlines in self.airline_groups.values():
            self.all_airlines.extend(group_airlines)

        # 窄体机型号列表 - 包含所有窄体机型号
        self.narrow_body_models = [
            '737 Max 8', '737-700', '737-800',
            'A319', 'A319neo', 'A320', 'A320neo', 'A321', 'A321neo',
            'C909', 'C919', 'C919ER',
            # 支线飞机
            'ARJ21', 'CRJ', 'E190', 'E195', 'MA60', 'MA600'
        ]

        # 详细文件中可能出现的型号变体映射到标准型号
        self.model_variant_mapping = {
            # 737系列
            '737 MAX 8': '737 Max 8',
            '737-800': '737-800',
            '737-700': '737-700',
            '737-800 BCF': '737-800',  # 货机改装
            '737-800 BDSF': '737-800',  # 货机改装

            # A319系列
            'A319-100': 'A319',
            'A319-100 ACJ': 'A319',
            'A319-100N': 'A319neo',
            'A319-100N NEO': 'A319neo',

            # A320系列
            'A320-200': 'A320',
            'A320-200N': 'A320neo',
            'A320-200N NEO': 'A320neo',

            # A321系列
            'A321-200': 'A321',
            'A321-200N': 'A321neo',
            'A321-200N NEO': 'A321neo',
            'A321-200NX': 'A321neo',
            'A321-200NX NEO': 'A321neo',

            # C系列
            'C909': 'C909',
            'C909Series': 'C909',
            'C919': 'C919',
            'C919ER': 'C919ER',
            'C919Series': 'C919',

            # 支线飞机
            'ARJ21-700': 'ARJ21',
            'ARJ21': 'ARJ21',
            'CRJ-900': 'CRJ',
            'CRJ900': 'CRJ',
            'CRJ-1000': 'CRJ',
            'E190': 'E190',
            'E190-E2': 'E190',
            'E195': 'E195',
            'E195-E2': 'E195',
            'MA60': 'MA60',
            'MA600': 'MA600',
            'MA60-600': 'MA600'
        }

        # 文件映射
        self.airline_file_mapping = {}

        # 中国省份列表（用于筛选）
        self.china_states = [
            'Beijing', 'Chongqing', 'Fujian', 'Guangdong', 'Guangxi', 'Guizhou',
            'Hainan', 'Hebei', 'Heilongjiang', 'Henan', 'Hubei', 'Hunan',
            'Inner Mongolia', 'Jiangsu', 'Jiangxi', 'Jilin', 'Liaoning',
            'Ningxia', 'Qinghai', 'Shaanxi', 'Shandong', 'Shanghai',
            'Sichuan', 'Tianjin', 'Tibet', 'Xinjiang', 'Yunnan', 'Zhejiang',
            'Unassigned (China)'
        ]

        # 结果存储结构
        self.results_structure = {
            'owned': {},  # 自购飞机
            'lease': {  # 租赁飞机
                'lease_end': {},  # 仅租赁到期
                'both': {}  # 双标准满足
            }
        }

        # 按状态存储的结果
        self.results_by_status = {
            'In Service': self.results_structure.copy(),
            'Storage': self.results_structure.copy()
        }

        # 按航司存储详细结果
        self.details_by_airline = {}

        # ==================== 退役标准参数 ====================
        self.retirement_standards = {
            'general_service_age': 18,  # a年: 一般飞机服役机龄标准
            'operating_age_threshold': 12,  # x年: Operating租赁机龄分界点
            'operating_lease_young': 12,  # y年: Operating租赁x年机龄以内的租期
            'operating_lease_old': 18,  # z年: Operating租赁x年机龄以上的租期
            'financial_lease_term': 18  # b年: Financial租赁的租期
        }

        # 初始化结果字典
        self._initialize_results()

        # 选择的航司集团
        self.selected_groups = list(self.airline_groups.keys())  # 默认全选

        # 新增：机型逐年退役统计
        self.model_year_stats = {}

        # 新增：分析统计
        self.analysis_stats = {}

    def set_selected_groups(self, groups):
        """设置要分析的航司集团"""
        self.selected_groups = groups

    def _initialize_results(self):
        """初始化所有结果字典"""
        # 初始化详情字典
        for airline in self.all_airlines:
            self.details_by_airline[airline] = {
                'owned': {'In Service': [], 'Storage': []},
                'lease_end': {'In Service': [], 'Storage': []},
                'both': {'In Service': [], 'Storage': []}
            }

            # 初始化结果字典
            for status in ['In Service', 'Storage']:
                self.results_by_status[status]['owned'][airline] = {year: 0 for year in self.analysis_years}
                self.results_by_status[status]['lease']['lease_end'][airline] = {year: 0 for year in
                                                                                 self.analysis_years}
                self.results_by_status[status]['lease']['both'][airline] = {year: 0 for year in self.analysis_years}

    def set_retirement_standards(self, standards_dict=None):
        """设置退役标准参数"""
        if standards_dict:
            for key, value in standards_dict.items():
                if key in self.retirement_standards:
                    self.retirement_standards[key] = value
        return self.retirement_standards

    def _create_airline_file_mapping(self, detail_dir='.'):
        """创建航司名称到文件名的映射（优先匹配主航司，而非子公司）"""
        file_mapping = {}

        if not os.path.exists(detail_dir):
            return file_mapping

        # 获取所有详细文件
        detail_files = [f for f in os.listdir(detail_dir) if f.endswith('.xlsx') and 'details' in f]

        if not detail_files:
            return file_mapping

        # ====== 第一步：首先处理所有文件，建立日期信息 ======
        file_info_list = []

        for file in detail_files:
            file_path = os.path.join(detail_dir, file)
            file_lower = file.lower()

            # 提取文件名中的日期部分
            date_match = re.search(r'(\d{1,2})[-_](\w{3})[-_](\d{4})', file, re.IGNORECASE)
            file_date = None

            if date_match:
                try:
                    day = int(date_match.group(1))
                    month_str = date_match.group(2).lower()
                    year = int(date_match.group(3))

                    month_map = {
                        'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
                        'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
                    }

                    if month_str in month_map:
                        month = month_map[month_str]
                        file_date = datetime(year, month, day)
                except:
                    pass

            file_info_list.append({
                'file_name': file,
                'file_path': file_path,
                'file_lower': file_lower,
                'file_date': file_date
            })

        # ====== 第二步：为每个航司寻找匹配的文件 ======
        airline_files = {}

        # 定义主航司的精确匹配模式（按优先级）
        main_airline_patterns = {
            'Air China': [
                'air_china_details_',
                'air_china_'
            ],
            'China Eastern Airlines': [
                'china_eastern airlines_details_',  # 完整名称
                'china_eastern_details_',  # 缩写
                'china_eastern_'  # 更通用的缩写
            ],
            'China Southern Airlines': [
                'china_southern airlines_details_',
                'china_southern_details_',
                'china_southern_'
            ],
            'Hainan Airlines': ['hainan_airlines_details_'],
            'Shandong Airlines': ['shandong_airlines_details_'],
            'Shenzhen Airlines': ['shenzhen_airlines_details_'],
            'Xiamen Airlines': ['xiamen_airlines_details_'],
            'Sichuan Airlines': ['sichuan_airlines_details_'],
        }

        # 定义子公司关键词（用于排除）
        subsidiary_keywords = {
            'China Eastern Airlines': ['yunnan', 'wuhan', 'jiangsu', 'guangdong', 'guangzhou', 'yun', 'wh', 'js', 'gd'],
            'China Southern Airlines': ['guizhou', 'henan', 'zhuhai', 'shantou', 'gz', 'hn', 'zh', 'st'],
            'Air China': ['inner mongolia', 'inner', 'mongolia', 'nm']
        }

        # 先处理主航司的精确匹配
        for airline, patterns in main_airline_patterns.items():
            matching_files = []

            for file_info in file_info_list:
                file_lower = file_info['file_lower']
                file_path = file_info['file_path']
                file_date = file_info['file_date']

                # 检查是否是子公司文件
                is_subsidiary = False
                if airline in subsidiary_keywords:
                    for keyword in subsidiary_keywords[airline]:
                        if keyword in file_lower:
                            is_subsidiary = True
                            break

                # 如果是子公司文件，跳过
                if is_subsidiary:
                    continue

                # 检查是否匹配主航司模式
                matched = False
                for pattern in patterns:
                    pattern_lower = pattern.lower()
                    if pattern_lower in file_lower:
                        matched = True
                        break

                if matched:
                    matching_files.append((file_date, file_path, file_info['file_name']))

            # 如果有匹配的文件，选择最新的
            if matching_files:
                matching_files.sort(key=lambda x: x[0] if x[0] else datetime.min, reverse=True)
                latest_file = matching_files[0]
                file_mapping[airline] = latest_file[1]

        # ====== 第三步：处理子公司和其他航司 ======
        for airline in self.all_airlines:
            # 如果已经匹配过了，跳过
            if airline in file_mapping:
                continue

            matching_files = []

            for file_info in file_info_list:
                file_lower = file_info['file_lower']
                file_path = file_info['file_path']
                file_date = file_info['file_date']

                # 检查是否是子公司文件
                is_subsidiary = False
                if airline in ['China Eastern Airlines Yunnan', 'China Eastern Airlines Wuhan',
                               'China Eastern Airlines Jiangsu', 'China Eastern Airlines Guangdong']:
                    # 对于中国东方航空的子公司，需要检查是否匹配
                    if airline == 'China Eastern Airlines Yunnan' and 'yunnan' in file_lower:
                        is_subsidiary = True
                    elif airline == 'China Eastern Airlines Wuhan' and 'wuhan' in file_lower:
                        is_subsidiary = True
                    elif airline == 'China Eastern Airlines Jiangsu' and 'jiangsu' in file_lower:
                        is_subsidiary = True
                    elif airline == 'China Eastern Airlines Guangdong' and 'guangdong' in file_lower:
                        is_subsidiary = True
                    else:
                        # 不是这个子公司的文件
                        continue

                # 构建匹配模式
                patterns = [
                    airline.lower().replace(' ', '_'),
                    airline.lower().replace(' ', ' '),
                    airline.lower().replace(' ', ''),
                    airline.lower().replace('airlines', 'air'),
                    airline.lower().replace('airline', 'air'),
                ]

                # 检查是否匹配
                matched = False
                for pattern in patterns:
                    if pattern and pattern in file_lower:
                        # 对于子公司，确保精确匹配
                        if is_subsidiary:
                            # 如果是子公司，需要包含子公司关键词
                            if 'yunnan' in airline.lower() and 'yunnan' in file_lower:
                                matched = True
                                break
                            elif 'wuhan' in airline.lower() and 'wuhan' in file_lower:
                                matched = True
                                break
                            elif 'jiangsu' in airline.lower() and 'jiangsu' in file_lower:
                                matched = True
                                break
                            elif 'guangdong' in airline.lower() and 'guangdong' in file_lower:
                                matched = True
                                break
                        else:
                            # 对于非子公司，直接匹配
                            matched = True
                            break

                if matched:
                    matching_files.append((file_date, file_path, file_info['file_name']))

            # 如果有匹配的文件，选择最新的
            if matching_files:
                matching_files.sort(key=lambda x: x[0] if x[0] else datetime.min, reverse=True)
                latest_file = matching_files[0]
                file_mapping[airline] = latest_file[1]

        # ====== 第四步：应用特殊映射（针对名称匹配不上的情况） ======
        special_mappings = {
            'Air China': 'Air_China',
            'Air China Inner Mongolia': 'Air_China Inner Mongolia',
            'Shandong Airlines': 'Shandong_Airlines',
            'Kunming Airlines': 'Kunming_Airlines',
            'Shenzhen Airlines': 'Shenzhen_Airlines',
            'Dalian Airlines': 'Dalian_Airlines',
            'Beijing Airlines': 'Beijing_Airlines',
            'Air Macau': 'Air_Macau',
            'China Eastern Airlines': 'China_Eastern Airlines',
            'China Eastern Airlines Yunnan': 'China_Eastern Airlines Yunnan',
            'China United Airlines': 'China_United Airlines',
            'China Eastern Airlines Wuhan': 'China_Eastern Airlines Wuhan',
            'China Eastern Airlines Jiangsu': 'China_Eastern Airlines Jiangsu',
            'China Eastern Airlines Guangdong': 'China_Eastern Airlines Guangdong',
            'Shanghai Airlines': 'Shanghai_Airlines',
            'Xiamen Aircraft Leasing': 'Xiamen_Aircraft Leasing',
            'China Southern Airlines': 'China_Southern Airlines',
            'Xiamen Airlines': 'Xiamen_Airlines',
            'Chongqing Airlines': 'Chongqing_Airlines',
            'Hebei Airlines': 'Hebei_Airlines',
            'Jiangxi Air': 'Jiangxi_Air',
            'China Southern Airlines Guizhou': 'China_Southern Airlines Guizhou',
            'China Southern Airlines Henan': 'China_Southern Airlines Henan',
            'Zhuhai Airlines': 'Zhuhai_Airlines',
            'Shantou Airlines': 'Shantou_Airlines',
            'Tianjin Airlines': 'Tianjin_Airlines',
            'Hainan Airlines': 'Hainan_Airlines',
            'Capital Airlines': 'Capital_Airlines',
            'Lucky Air': 'Lucky_Air',
            'West Air': 'West_Air',
            'Fuzhou Airlines': 'Fuzhou_Airlines',
            'Air Changan': 'Air_Changan',
            'Urumqi Air': 'Urumqi_Air',
            'Hong Kong Airlines': 'Hong_Kong_Airlines',
            'Suparna Airlines': 'Suparna_Airlines',
            'GX Airlines': 'GX_Airlines',
            'Juneyao Air': 'Juneyao_Air',
            '9 Air': '9_Air',
            'Sichuan Airlines': 'Sichuan_Airlines',
            'Genghis Khan Airlines': 'Genghis_Khan Airlines',
            'Tibet Airlines': 'Tibet_Airlines',
            'Chengdu Airlines': 'Chengdu_Airlines',
            'Ruili Airlines': 'Ruili_Airlines',
            'Colorful Guizhou Airlines': 'Colorful_Guizhou Airlines',
            'Air Travel': 'Air_Travel',
            'Air Guilin': 'Air_Guilin',
            'Joy Air': 'Joy_Air',
            'Qingdao Airlines': 'Qingdao_Airlines',
            'Sichuan Aviation Industry Development Co': 'Sichuan_Aviation Industry Development Co',
            'LongJiang Airlines': 'LongJiang_Airlines',
            'China Express Airlines': 'China_Express Airlines',
            'Greater Bay Airlines': 'Greater_Bay_Airlines',
            'Okay Airways': 'Okay_Airways',
            'Donghai Airlines': 'Donghai_Airlines',
            'Cathay Pacific': 'Cathay_Pacific',
            'HK Express': 'HK_Express',
            'Spring Airlines': 'Spring_Airlines',
            'Loong Air': 'Loong_Air',
        }

        # 应用特殊映射
        for airline, pattern in special_mappings.items():
            if airline in file_mapping:
                continue  # 如果已经有映射，跳过

            # 查找匹配的文件
            matching_files = []
            for file_info in file_info_list:
                file_lower = file_info['file_lower']
                pattern_lower = pattern.lower()

                # 检查模式是否在文件名中
                if pattern_lower in file_lower:
                    # 对于中国东方航空，需要特别处理
                    if airline == 'China Eastern Airlines':
                        # 检查是否可能匹配到子公司
                        subsidiary_match = False
                        for keyword in ['yunnan', 'wuhan', 'jiangsu', 'guangdong']:
                            if keyword in file_lower:
                                subsidiary_match = True
                                break

                        if subsidiary_match:
                            # 跳过子公司文件
                            continue

                    matching_files.append((file_info['file_date'], file_info['file_path'], file_info['file_name']))

            if matching_files:
                # 选择最新的文件
                matching_files.sort(key=lambda x: x[0] if x[0] else datetime.min, reverse=True)
                latest_file = matching_files[0]
                file_mapping[airline] = latest_file[1]

        # ====== 第五步：如果仍然有航司没有找到文件，尝试在同一个集团的其他航司文件中查找 ======
        missing_airlines = [airline for airline in self.all_airlines if airline not in file_mapping]

        if missing_airlines:
            # 对于每个缺失的航司，尝试在同一个集团的其他航司文件中查找
            for airline in missing_airlines:
                # 找到航司所属集团
                group_name = self._get_group_for_airline(airline)
                if group_name and group_name in self.airline_groups:
                    # 获取同一集团的其他航司
                    group_airlines = self.airline_groups[group_name]

                    # 查找同一集团中已有文件的航司
                    available_airlines = [a for a in group_airlines if a in file_mapping]

                    if available_airlines:
                        # 使用第一个可用航司的文件
                        first_available = available_airlines[0]
                        file_mapping[airline] = file_mapping[first_available]

        return file_mapping

    def _normalize_airline_name(self, airline_name):
        """标准化航司名称"""
        if pd.isna(airline_name) or airline_name is None:
            return None

        airline_str = str(airline_name).strip()

        # 移除括号内的内容（百分比等）
        airline_str = re.sub(r'\s*\([^)]*\)', '', airline_str).strip()

        # 特殊处理 - 子航司优先匹配
        special_cases = {
            'China Eastern Airlines Yunnan': ['China Eastern Airlines Yunnan', 'China Eastern Yunnan',
                                              'China Eastern Airlines (Yunnan)'],
            'China Eastern Airlines Wuhan': ['China Eastern Airlines Wuhan', 'China Eastern Wuhan',
                                             'China Eastern Airlines (Wuhan)'],
            'China Eastern Airlines Guangdong': ['China Eastern Airlines Guangdong', 'China Eastern Guangdong'],
            'China Eastern Airlines Jiangsu': ['China Eastern Airlines Jiangsu', 'China Eastern Jiangsu'],
            'China Southern Airlines Guizhou': ['China Southern Airlines Guizhou', 'China Southern Guizhou'],
            'China Southern Airlines Henan': ['China Southern Airlines Henan', 'China Southern Henan'],
            'Air China Inner Mongolia': ['Air China Inner Mongolia'],
            'HK Express': ['HK Express', 'Hong Kong Express'],
            '9 Air': ['9 Air', '9Air'],
            'Juneyao Air': ['Juneyao Air', 'Juneyao Airlines'],
            'Loong Air': ['Loong Air', 'Long Air'],  # 注意拼写
            'Spring Airlines': ['Spring Airlines', 'Spring'],
            'Cathay Pacific': ['Cathay Pacific', 'Cathay'],
            'Okay Airways': ['Okay Airways', 'Okay Air'],
            'China Express Airlines': ['China Express Airlines', 'China Express'],
            'Greater Bay Airlines': ['Greater Bay Airlines', 'Greater Bay'],
            'Colorful Guizhou Airlines': ['Colorful Guizhou Airlines', 'Colorful Guizhou'],
            'Sichuan Airlines': ['Sichuan Airlines', 'Sichuan'],
            'Ruili Airlines': ['Ruili Airlines', 'Ruili'],
            'Chengdu Airlines': ['Chengdu Airlines', 'Chengdu'],
            'Genghis Khan Airlines': ['Genghis Khan Airlines', 'Genghis Khan'],
            'GX Airlines': ['GX Airlines', 'GX'],
            'Suparna Airlines': ['Suparna Airlines', 'Suparna'],
            'Hong Kong Airlines': ['Hong Kong Airlines', 'Hong Kong'],
            'Urumqi Air': ['Urumqi Air', 'Urumqi'],
            'Air Travel': ['Air Travel'],
            'Air Guilin': ['Air Guilin'],
            'Joy Air': ['Joy Air'],
            'Qingdao Airlines': ['Qingdao Airlines', 'Qingdao'],
            'LongJiang Airlines': ['LongJiang Airlines', 'LongJiang'],
            'Donghai Airlines': ['Donghai Airlines', 'Donghai'],
            'Fuzhou Airlines': ['Fuzhou Airlines', 'Fuzhou'],
            'Air Changan': ['Air Changan', 'Changan Air'],
            'Zhuhai Airlines': ['Zhuhai Airlines', 'Zhuhai'],
            'Shantou Airlines': ['Shantou Airlines', 'Shantou'],
            'Sichuan Aviation Industry Development Co': ['Sichuan Aviation Industry Development Co'],
            'Xiamen Aircraft Leasing': ['Xiamen Aircraft Leasing']
        }

        for normalized_name, patterns in special_cases.items():
            for pattern in patterns:
                if pattern in airline_str:
                    return normalized_name

        # 主航司匹配
        main_airlines = {
            'Air China': ['China National Aviation Company', 'Air China', 'AirChina'],
            'China Eastern Airlines': ['China Eastern Airlines', 'China Eastern', 'Eastern'],
            'China Southern Airlines': ['China Southern Airlines', 'China Southern'],
            'Hainan Airlines': ['Hainan Airlines', 'Hainan'],
            'Shandong Airlines': ['Shandong Airlines', 'Shandong'],
            'Shenzhen Airlines': ['Shenzhen Airlines', 'Shenzhen'],
            'Xiamen Airlines': ['Xiamen Airlines', 'Xiamen'],
            'Shanghai Airlines': ['Shanghai Airlines', 'Shanghai Air'],
            'Sichuan Airlines': ['Sichuan Airlines', 'Sichuan'],
            'Tianjin Airlines': ['Tianjin Airlines', 'Tianjin'],
            'Capital Airlines': ['Capital Airlines', 'Capital'],
            'Lucky Air': ['Lucky Air', 'Lucky'],
            'West Air': ['West Air', 'West'],
            'Tibet Airlines': ['Tibet Airlines', 'Tibet'],
            'Okay Airways': ['Okay Airways', 'Okay'],
            'Spring Airlines': ['Spring Airlines', 'Spring'],
            'Juneyao Air': ['Juneyao Air', 'Juneyao'],
            'Loong Air': ['Loong Air', 'Loong'],
            '9 Air': ['9 Air', '9Air'],
            'China United Airlines': ['China United Airlines', 'China United']
        }

        for normalized_name, patterns in main_airlines.items():
            for pattern in patterns:
                if pattern in airline_str:
                    return normalized_name

        # 查找匹配的航司
        for airline in self.all_airlines:
            if airline in airline_str:
                return airline

        # 如果没有匹配到已知航司，归为Other
        return 'Other'

    def _get_group_for_airline(self, airline):
        """根据航司名称获取所属集团"""
        for group_name, airlines in self.airline_groups.items():
            if airline in airlines:
                return group_name

        # 如果航司不在任何集团中，检查是否是Other
        if airline == 'Other':
            return 'Other'

        # 如果航司在all_airlines中但不在分组中，尝试查找
        for group_name, airlines in self.airline_groups.items():
            for a in airlines:
                if airline in a or a in airline:
                    return group_name

        return 'Other'

    def _normalize_model(self, model):
        """标准化机型名称"""
        if pd.isna(model) or model is None:
            return None

        model_str = str(model).strip().upper()

        # 首先检查是否是窄体机
        for standard_model in self.narrow_body_models:
            standard_model_upper = standard_model.upper()
            # 检查标准型号是否在型号字符串中
            if standard_model_upper in model_str:
                # 特殊处理neo系列
                if standard_model == 'A319neo':
                    if 'NEO' in model_str:
                        return 'A319neo'
                    else:
                        if 'A319' in model_str and 'NEO' not in model_str:
                            return 'A319'
                elif standard_model == 'A320neo':
                    if 'NEO' in model_str or '-200N' in model_str:
                        return 'A320neo'
                    else:
                        if 'A320' in model_str and 'NEO' not in model_str and '-200N' not in model_str:
                            return 'A320'
                elif standard_model == 'A321neo':
                    if 'NEO' in model_str or '-200N' in model_str or '-200NX' in model_str:
                        return 'A321neo'
                    else:
                        if 'A321' in model_str and 'NEO' not in model_str and '-200N' not in model_str and '-200NX' not in model_str:
                            return 'A321'
                else:
                    return standard_model

        # 检查型号变体映射
        for variant, standard in self.model_variant_mapping.items():
            if variant.upper() in model_str:
                return standard

        # 检查宽体机（用于排除）
        wide_body_keywords = ['747', '777', '787', 'A330', 'A350', 'A380', 'A340', '767']
        for keyword in wide_body_keywords:
            if keyword in model_str:
                return None

        # 检查货机（可能需要排除，除非也要分析）
        freighter_keywords = ['F', 'BCF', 'BDSF', 'SF', 'FREIGHTER']
        for keyword in freighter_keywords:
            if keyword in model_str:
                # 如果是客改货，仍然分析
                if '737-800' in model_str or 'A321' in model_str:
                    return self._normalize_model(model_str.replace(keyword, '').strip())
                else:
                    return None

        return None

    def _get_airline_file(self, airline_name):
        """根据航司名称获取对应的Excel文件"""
        return self.airline_file_mapping.get(airline_name)

    def _read_airline_detail_file(self, file_path):
        """读取航司详细文件"""
        try:
            if not os.path.exists(file_path):
                return None

            # 尝试读取Excel文件
            df = pd.read_excel(file_path)

            # 尝试读取不同的sheet
            if len(df) == 0 and len(pd.ExcelFile(file_path).sheet_names) > 1:
                for sheet_name in pd.ExcelFile(file_path).sheet_names:
                    if 'data' in sheet_name.lower() or 'sheet' in sheet_name.lower():
                        df = pd.read_excel(file_path, sheet_name=sheet_name)
                        if len(df) > 0:
                            break

            # 重命名列以匹配要求
            column_mapping = {}
            for col in df.columns:
                col_lower = str(col).lower()
                if 'registration' in col_lower:
                    column_mapping[col] = 'Registration'
                elif 'serial' in col_lower:
                    column_mapping[col] = 'Serial'
                elif 'series' in col_lower:
                    column_mapping[col] = 'Series'
                elif 'ownership' in col_lower:
                    column_mapping[col] = 'Ownership Type'
                elif 'age' in col_lower:
                    column_mapping[col] = 'Age'
                elif 'in service' in col_lower:
                    column_mapping[col] = 'In Service Date'
                elif 'status' in col_lower:
                    column_mapping[col] = 'Status'
                elif 'lease type' in col_lower:
                    column_mapping[col] = 'Lease Type'
                elif 'lease end' in col_lower:
                    column_mapping[col] = 'Lease End'
                elif 'lease start' in col_lower:
                    column_mapping[col] = 'Lease Start'

            if column_mapping:
                df = df.rename(columns=column_mapping)

            return df
        except Exception as e:
            return None

    def _find_aircraft_in_detail_file(self, detail_df, registration, serial_number):
        """在详细文件中查找飞机"""
        if detail_df is None:
            return None

        # 转换为字符串，处理空值
        reg_str = str(registration) if registration and not pd.isna(registration) else ""
        serial_str = str(serial_number) if serial_number and not pd.isna(serial_number) else ""

        # 首先尝试通过Registration匹配
        if reg_str and 'Registration' in detail_df.columns:
            # 查找匹配的Registration
            matches = detail_df[detail_df['Registration'].astype(str).str.strip() == reg_str.strip()]
            if not matches.empty:
                return matches.iloc[0].to_dict()  # 转换为字典

        # 然后尝试通过Serial匹配
        if serial_str and 'Serial' in detail_df.columns:
            # 查找匹配的Serial
            for idx, row in detail_df.iterrows():
                detail_serial = str(row.get('Serial', ''))
                if serial_str.strip() == detail_serial.strip():
                    return row.to_dict()
                elif serial_str.strip() in detail_serial.strip() or detail_serial.strip() in serial_str.strip():
                    return row.to_dict()

        return None

    def _calculate_exact_age(self, in_service_date_str, default_age=None):
        """根据入役日期计算精确机龄（到基准日期）"""
        try:
            # 如果有入役日期，精确计算
            if in_service_date_str and str(in_service_date_str).strip() != '' and not pd.isna(in_service_date_str):
                # 尝试解析日期
                try:
                    if isinstance(in_service_date_str, str):
                        # 处理可能的格式问题
                        in_service_date_str = in_service_date_str.split()[0]  # 只取日期部分
                        in_service_date = datetime.strptime(in_service_date_str, '%Y-%m-%d')
                    else:
                        # 如果已经是datetime类型
                        in_service_date = pd.to_datetime(in_service_date_str)

                    # 计算精确机龄（年，带小数）
                    delta = self.base_date - in_service_date
                    exact_age = delta.days / 365.25
                    return max(0, exact_age)  # 确保非负
                except Exception as e:
                    # 如果解析失败，使用默认机龄
                    if default_age is not None:
                        return max(0, float(default_age))
                    else:
                        return None
            else:
                # 没有入役日期，使用默认机龄
                if default_age is not None:
                    return max(0, float(default_age))
                else:
                    return None
        except Exception as e:
            if default_age is not None:
                return max(0, float(default_age))
            return None

    def _calculate_owned_retirement_year(self, exact_age, in_service_date=None):
        """计算自购飞机的退役年份（精确日期计算）"""
        try:
            if exact_age is None or pd.isna(exact_age):
                return None

            # 使用自定义的一般飞机服役机龄标准
            general_service_age = self.retirement_standards['general_service_age']

            # 计算退役日期
            retirement_date = None

            # 如果有入役日期，精确计算退役日期
            if in_service_date:
                try:
                    if isinstance(in_service_date, str):
                        in_service_date = datetime.strptime(in_service_date.split()[0], '%Y-%m-%d')
                    else:
                        in_service_date = pd.to_datetime(in_service_date)

                    # 计算退役日期：入役日期 + 服役机龄标准
                    retirement_date = in_service_date + relativedelta(years=int(general_service_age))
                except:
                    # 如果计算失败，使用简单计算
                    retirement_date = self.base_date + relativedelta(years=int(general_service_age - exact_age))
            else:
                # 没有入役日期，使用简单计算
                retirement_date = self.base_date + relativedelta(years=int(general_service_age - exact_age))

            # 获取退役年份
            retirement_year = retirement_date.year

            # 逻辑调整：
            # 1. 如果退役日期在基准日期之前（已超龄）：在分析开始年份退役
            # 2. 如果退役日期在基准日期当年（当年超龄）：在退役日期当年退役
            # 3. 如果退役日期在基准日期之后（后超龄）：在退役日期当年退役

            if retirement_date <= self.base_date:
                # 已超龄：基准日期前已超龄 → 分析开始年份退役
                retirement_year = self.analysis_years[0]
                return retirement_year
            elif retirement_date.year == self.base_date.year:
                # 当年超龄：基准日期当年将超龄 → 超龄当年退役
                return retirement_year
            else:
                # 后超龄：基准日期后超龄 → 正常计算退役年份
                return retirement_year

        except Exception as e:
            return None

    def _calculate_leased_retirement_years(self, exact_age, ownership_type, lease_start, lease_end):
        """计算租赁飞机的退役年份（精确日期计算）"""
        try:
            # 初始化结果
            results = {
                'lease_end_year': None,
                'lease_end_date': None,
                'both_meet': False,  # 是否同时满足租期到期和机龄超服役机龄标准
                'lease_end_reason': "",
                'prediction_type': ""  # 新增：预测类型
            }

            # 计算租期到期日期
            lease_end_date = None
            lease_start_date = None

            # 解析租赁开始日期
            if lease_start is not None and str(lease_start).strip() != '' and not pd.isna(lease_start):
                try:
                    if isinstance(lease_start, str):
                        lease_start_date = pd.to_datetime(lease_start.split()[0])
                    else:
                        lease_start_date = pd.to_datetime(lease_start)
                except:
                    lease_start_date = None

            # 解析租赁结束日期
            if lease_end is not None and str(lease_end).strip() != '' and not pd.isna(lease_end):
                try:
                    if isinstance(lease_end, str):
                        lease_end_date = pd.to_datetime(lease_end.split()[0])
                    else:
                        lease_end_date = pd.to_datetime(lease_end)
                    results['lease_end_date'] = lease_end_date
                    results['prediction_type'] = "Exact Lease End Date"
                except Exception as e:
                    lease_end_date = None

            # 如果没有Lease End但有Lease Start，根据Ownership Type计算租期
            if lease_end_date is None and lease_start_date is not None:
                try:
                    # 获取自定义参数
                    financial_lease_term = self.retirement_standards['financial_lease_term']
                    operating_age_threshold = self.retirement_standards['operating_age_threshold']
                    operating_lease_young = self.retirement_standards['operating_lease_young']
                    operating_lease_old = self.retirement_standards['operating_lease_old']

                    ownership_type_str = str(ownership_type).lower() if ownership_type else ""

                    # 根据Ownership Type确定租期
                    if 'unknown' in ownership_type_str or 'dry lease' in ownership_type_str or 'wet lease' in ownership_type_str:
                        # Unknown类型使用默认租期
                        lease_term = 18  # 默认18年
                        lease_type_str = "Unknown Lease Type"
                        results['prediction_type'] = "Unknown Lease Type Prediction"
                    elif 'finance' in ownership_type_str or '融资' in ownership_type_str:
                        # Financial租赁使用自定义租期
                        lease_term = financial_lease_term
                        lease_type_str = "Financial Lease"
                        results['prediction_type'] = "Financial Lease Prediction"
                    elif 'operating' in ownership_type_str or '经营' in ownership_type_str:
                        # Operating租赁根据机龄确定租期
                        current_age = exact_age if exact_age else 0
                        if current_age <= operating_age_threshold:
                            lease_term = operating_lease_young
                        else:
                            lease_term = operating_lease_old
                        lease_type_str = "Operating Lease"
                        results['prediction_type'] = "Operating Lease Prediction"
                    else:
                        # 其他类型使用默认租期
                        lease_term = 18  # 默认18年
                        lease_type_str = "Default Lease"
                        results['prediction_type'] = "Default Lease Prediction"

                    lease_end_date = lease_start_date + relativedelta(years=lease_term)
                    results['lease_end_date'] = lease_end_date
                    results[
                        'lease_end_reason'] = f"{lease_type_str}, {lease_term} years lease term (from {lease_start_date.year})"
                except Exception as e:
                    lease_end_date = None

            # 如果还是没有租期结束日期，使用默认租期
            if lease_end_date is None:
                try:
                    lease_term = 18  # 默认18年
                    # 如果有入役日期，从入役日期开始计算
                    if exact_age and exact_age > 0:
                        # 从基准日期倒退计算入役日期
                        in_service_date = self.base_date - relativedelta(days=int(exact_age * 365.25))
                        lease_end_date = in_service_date + relativedelta(years=lease_term)
                        results[
                            'lease_end_reason'] = f"Default {lease_term} years lease term (from in-service date {in_service_date.year})"
                    else:
                        lease_end_date = self.base_date + relativedelta(years=lease_term)
                        results[
                            'lease_end_reason'] = f"Default {lease_term} years lease term (from base date {self.base_date.year})"
                    results['lease_end_date'] = lease_end_date
                    results['prediction_type'] = "Default Lease Prediction"
                except Exception as e:
                    return {
                        'lease_end_year': None,
                        'lease_end_date': None,
                        'both_meet': False,
                        'lease_end_reason': "Cannot determine lease end date",
                        'prediction_type': "Cannot Predict"
                    }

            # 逻辑调整：
            # 1. 租赁已结束：基准日期前租赁已结束 → 分析开始年份退役
            # 2. 租赁未结束：正常计算租赁结束年份

            if lease_end_date <= self.base_date:
                # 租赁已结束：基准日期前租赁已结束 → 分析开始年份退役
                results['lease_end_year'] = self.analysis_years[0]
                results[
                    'lease_end_reason'] = f"Lease already ended ({lease_end_date.strftime('%Y-%m-%d')}), retire in {self.analysis_years[0]}"
            else:
                # 租赁未结束：正常计算租赁结束年份
                results['lease_end_year'] = lease_end_date.year
                results['lease_end_reason'] = f"Lease ends ({lease_end_date.strftime('%Y-%m-%d')})"

            # 检查是否同时满足租期到期和机龄超服役机龄标准
            if exact_age is not None:
                # 计算在租期到期日期的机龄
                if exact_age > 0 and lease_start_date is not None:
                    try:
                        # 计算从入役到租期结束的机龄
                        years_to_lease_end = (lease_end_date.year - self.base_date.year) + \
                                             (lease_end_date.month - self.base_date.month) / 12.0
                        age_at_lease_end = exact_age + years_to_lease_end
                    except:
                        # 如果计算失败，使用简单加法
                        age_at_lease_end = exact_age + (lease_end_date.year - self.base_date.year)
                else:
                    # 没有精确计算条件，使用简单加法
                    age_at_lease_end = exact_age + (lease_end_date.year - self.base_date.year)

                general_service_age = self.retirement_standards['general_service_age']

                if age_at_lease_end >= general_service_age:
                    results['both_meet'] = True
                    results[
                        'lease_end_reason'] += f", age {age_at_lease_end:.1f} years exceeds {general_service_age} years standard (both standards met)"
                else:
                    results['both_meet'] = False

            # 调整年份到分析范围内
            if results['lease_end_year'] is not None:
                # 如果退役年份小于分析开始年份，调整为分析开始年份
                if results['lease_end_year'] < self.analysis_years[0]:
                    results['lease_end_year'] = self.analysis_years[0]
                # 如果退役年份大于分析结束年份，则不计入分析范围
                elif results['lease_end_year'] > self.analysis_years[-1]:
                    results['lease_end_year'] = None

            return results

        except Exception as e:
            return {
                'lease_end_year': None,
                'lease_end_date': None,
                'both_meet': False,
                'lease_end_reason': "Calculation error",
                'prediction_type': "Calculation error"
            }

    def analyze_main_data(self, main_file_path):
        """分析主数据文件"""
        try:
            # 读取主数据
            main_df = pd.read_excel(main_file_path)

            # 筛选状态
            if 'Status' in main_df.columns:
                main_df = main_df[main_df['Status'].isin(['In Service', 'Storage'])]

            # 筛选Primary Usage为Passenger（如果存在该列）
            if 'Primary Usage' in main_df.columns:
                main_df = main_df[main_df['Primary Usage'] == 'Passenger']
            # 如果没有Primary Usage列，则默认全部为乘客飞机

            # 筛选Operator State为中国内地和Unassigned (China)
            if 'Operator State' in main_df.columns:
                main_df = main_df[main_df['Operator State'].isin(self.china_states)]

            # 筛选选择的航司集团
            selected_airlines = []
            for group in self.selected_groups:
                selected_airlines.extend(self.airline_groups.get(group, []))

            # 筛选窄体机
            model_filtered = main_df[main_df['Master Series'].apply(
                lambda x: self._normalize_model(x) in self.narrow_body_models if pd.notna(x) else False)]

            # 分析每架飞机
            total_aircraft = len(model_filtered)
            processed_count = 0

            for idx, row in model_filtered.iterrows():
                # 检查航司是否在选择的范围内
                operator = row['Operator'] if 'Operator' in row else None
                normalized_operator = self._normalize_airline_name(operator)

                if normalized_operator and normalized_operator in selected_airlines:
                    self._analyze_aircraft(row)

                processed_count += 1

            # 计算分析统计
            self._calculate_analysis_stats()

            return True

        except Exception as e:
            traceback.print_exc()
            return False

    def _calculate_analysis_stats(self):
        """计算分析统计"""
        totals = self._calculate_totals()
        total_analyzed = self._get_total_analyzed_aircraft()

        self.analysis_stats = {
            'total_analyzed': total_analyzed,
            'total_owned': totals['total_owned'],
            'total_lease': totals['total_lease'],
            'total_lease_both': totals['total_lease_both'],
            'total_lease_end_only': totals['total_lease_end_only'],
            'problem_data': len(self.problem_data),
            'airline_groups_selected': len(self.selected_groups),
            'analysis_years': len(self.analysis_years),
            'analysis_start_year': self.analysis_years[0],
            'analysis_end_year': self.analysis_years[-1],
            'base_date': self.base_date,
            'retirement_standards': self.retirement_standards.copy()
        }

    def _get_lease_type_from_detail(self, ownership_type):
        """从详细数据中的Ownership Type判断租赁类型"""
        if pd.isna(ownership_type) or str(ownership_type).strip() == '':
            return "Unknown Type"

        ownership_str = str(ownership_type).strip().lower()

        # 处理自购情况
        if 'encumbered owner operator' in ownership_str:
            return "Owned - With Mortgage/Guarantee"
        elif 'unencumbered owner operator' in ownership_str:
            return "Owned - Without Mortgage/Guarantee"
        elif 'owner operator' in ownership_str and 'encumbered' not in ownership_str and 'unencumbered' not in ownership_str:
            # 只有owner operator，默认为无抵押/担保
            return "Owned - Without Mortgage/Guarantee"
        # 处理租赁情况
        elif 'finance' in ownership_str or '融资' in ownership_str:
            return "Financial Lease"
        elif 'operating' in ownership_str or '经营' in ownership_str:
            return "Operating Lease"
        elif 'encumbered' in ownership_str:
            return "Guaranteed Lease"
        elif 'unencumbered' in ownership_str:
            return "Non-guaranteed Lease"
        elif 'owner' in ownership_str:
            # 如果只有owner，默认为自购
            return "Owned - Without Mortgage/Guarantee"
        elif 'sale' in ownership_str or 'leaseback' in ownership_str or '售后' in ownership_str:
            return "Sale and Leaseback"
        elif 'unknown' in ownership_str or 'dry lease' in ownership_str or 'wet lease' in ownership_str:
            return "Lease - Unknown Type"
        else:
            return "Unknown Type"

    def _analyze_aircraft(self, aircraft_row):
        """分析单架飞机"""
        try:
            # 获取基本信息
            registration = aircraft_row['Registration'] if 'Registration' in aircraft_row else None
            serial_number = aircraft_row['Serial Number'] if 'Serial Number' in aircraft_row else None
            master_series = aircraft_row['Master Series'] if 'Master Series' in aircraft_row else None
            status = aircraft_row['Status'] if 'Status' in aircraft_row else None
            age = aircraft_row['Age'] if 'Age' in aircraft_row else None
            operator = aircraft_row['Operator'] if 'Operator' in aircraft_row else None
            lease_type = aircraft_row['Lease Type'] if 'Lease Type' in aircraft_row else None
            lease_end = aircraft_row['Lease End'] if 'Lease End' in aircraft_row else None
            lease_start = aircraft_row['Lease Start'] if 'Lease Start' in aircraft_row else None

            # 标准化航司名称
            normalized_operator = self._normalize_airline_name(operator)
            if not normalized_operator:
                self._add_problem_data(aircraft_row, "Cannot identify airline")
                return

            # 标准化机型
            normalized_model = self._normalize_model(master_series)
            if not normalized_model:
                # 检查是否是宽体机，如果是则不处理
                wide_body_keywords = ['747', '777', '787', 'A330', 'A350', 'A380', 'A340', '767']
                if any(keyword in str(master_series).upper() for keyword in wide_body_keywords):
                    return  # 宽体机，跳过
                else:
                    self._add_problem_data(aircraft_row, f"Cannot identify model: {master_series}")
                    return

            # 标准化状态
            if status == 'In Service':
                normalized_status = 'In Service'
            else:
                normalized_status = 'Storage'

            # 首先检查主数据的Lease Type，如果明确是自购，则按自购处理，不查看详细数据
            # 如果主数据Lease Type为空或不是租赁，也按自购处理
            is_leased_from_main = False
            if lease_type and str(lease_type).strip() != '' and not pd.isna(lease_type):
                lease_type_str = str(lease_type).lower()
                # 如果主数据明确标记为租赁类型，则按租赁处理
                if any(keyword in lease_type_str for keyword in ['lease', 'rent', '租赁', '租']):
                    is_leased_from_main = True

            # 如果主数据没有标记为租赁，按自购处理（参考三大航逻辑）
            if not is_leased_from_main:
                # 自购飞机，按机龄计算
                detail_file = self._get_airline_file(normalized_operator)

                # 获取入役日期和机龄
                in_service_date = None
                exact_age = None
                ownership_type_from_detail = None

                if detail_file:
                    # 读取详细文件
                    detail_df = self._read_airline_detail_file(detail_file)
                    if detail_df is not None:
                        # 在详细文件中查找飞机
                        aircraft_detail = self._find_aircraft_in_detail_file(detail_df, registration, serial_number)
                        if aircraft_detail is not None:
                            in_service_date = aircraft_detail.get('In Service Date')
                            detail_age = aircraft_detail.get('Age')
                            ownership_type_from_detail = aircraft_detail.get('Ownership Type')
                            # 精确计算机龄
                            exact_age = self._calculate_exact_age(in_service_date, detail_age)

                # 如果没有从详细文件获取到，使用主数据的年龄
                if exact_age is None:
                    exact_age = self._calculate_exact_age(None, age)

                retirement_year = self._calculate_owned_retirement_year(exact_age, in_service_date)
                general_service_age = self.retirement_standards['general_service_age']

                # 格式化机龄为一位小数
                formatted_age = f"{exact_age:.1f}" if exact_age is not None else ""

                # 从详细数据获取租赁类型（如果有）
                lease_type_from_detail = self._get_lease_type_from_detail(ownership_type_from_detail)

                # 优化自购租赁类型显示
                if "Owned" in lease_type_from_detail:
                    display_lease_type = "Owned"
                elif lease_type_from_detail == "Unknown Type" and lease_type:
                    display_lease_type = "Owned"
                elif lease_type_from_detail == "Unknown Type":
                    display_lease_type = "Owned"
                else:
                    display_lease_type = lease_type_from_detail

                # 构建退役原因
                if retirement_year:
                    if retirement_year == self.analysis_years[0]:
                        if exact_age is not None and exact_age >= general_service_age:
                            retirement_reason = f"Owned aircraft, age {formatted_age} years exceeds {general_service_age} years standard, retire in {retirement_year}"
                        else:
                            retirement_reason = f"Owned aircraft, age {formatted_age} years, retire in {retirement_year}"
                    else:
                        retirement_reason = f"Owned aircraft, age {formatted_age} years, reach {general_service_age} years standard in {retirement_year}"
                else:
                    retirement_reason = f"Owned aircraft, age {formatted_age} years, retirement beyond analysis range"

                # 判断预测类型
                if exact_age is not None:
                    if exact_age >= general_service_age:
                        prediction_type = "Already Exceeded Age Standard"
                    elif retirement_year == self.base_date.year:
                        prediction_type = "Exceeding Age Standard This Year"
                    else:
                        prediction_type = "Normal Retirement Prediction"
                else:
                    prediction_type = "Age-based Prediction"

                # 记录结果
                if retirement_year and retirement_year in self.analysis_years:
                    self.results_by_status[normalized_status]['owned'][normalized_operator][retirement_year] += 1

                    aircraft_info = {
                        'Registration': registration,
                        'Serial Number': serial_number,
                        'Master Series': normalized_model,
                        'Age': exact_age,  # 原始数值
                        'FormattedAge': formatted_age,  # 格式化后的机龄
                        'In Service Date': in_service_date,
                        'Retirement Reason': retirement_reason,
                        'Type': 'Owned',
                        'LeaseType': display_lease_type,  # 优化后的显示类型
                        'PredictionType': prediction_type,  # 预测类型
                        'RetirementYear': retirement_year  # 直接存储退役年份
                    }
                    self.details_by_airline[normalized_operator]['owned'][normalized_status].append(aircraft_info)

                    # 更新机型逐年统计
                    self._update_model_year_stats(normalized_model, retirement_year, 'Owned')

            else:
                # 租赁飞机，需要查看详细数据
                detail_file = self._get_airline_file(normalized_operator)
                if not detail_file:
                    self._add_problem_data(aircraft_row, f"Cannot find detail file: {normalized_operator}")
                    return

                # 读取详细文件
                detail_df = self._read_airline_detail_file(detail_file)
                if detail_df is None:
                    self._add_problem_data(aircraft_row, f"Cannot read detail file: {detail_file}")
                    return

                # 在详细文件中查找飞机
                aircraft_detail = self._find_aircraft_in_detail_file(detail_df, registration, serial_number)
                if aircraft_detail is None:
                    # 如果找不到，尝试在同一个集团的其他航司文件中查找
                    group_name = self._get_group_for_airline(normalized_operator)
                    if group_name and group_name in self.airline_groups:
                        group_airlines = self.airline_groups[group_name]
                        for airline in group_airlines:
                            if airline != normalized_operator:
                                fallback_file = self._get_airline_file(airline)
                                if fallback_file:
                                    fallback_df = self._read_airline_detail_file(fallback_file)
                                    if fallback_df is not None:
                                        aircraft_detail = self._find_aircraft_in_detail_file(fallback_df, registration,
                                                                                             serial_number)
                                        if aircraft_detail is not None:
                                            break

                    if aircraft_detail is None:
                        self._add_problem_data(aircraft_row,
                                               f"Cannot find aircraft in detail files: {registration}/{serial_number}")
                        return

                # 获取详细文件中的Ownership Type
                ownership_type = aircraft_detail.get('Ownership Type')
                in_service_date = aircraft_detail.get('In Service Date')
                detail_age = aircraft_detail.get('Age')

                # 检查详细数据中的Ownership Type，如果是自购，按自购处理
                lease_type_from_detail = self._get_lease_type_from_detail(ownership_type)

                if "Owned" in lease_type_from_detail:
                    # 详细数据明确是自购，按自购处理
                    exact_age = self._calculate_exact_age(in_service_date, detail_age)
                    formatted_age = f"{exact_age:.1f}" if exact_age is not None else ""

                    retirement_year = self._calculate_owned_retirement_year(exact_age, in_service_date)
                    general_service_age = self.retirement_standards['general_service_age']

                    # 构建退役原因
                    if retirement_year:
                        if retirement_year == self.analysis_years[0]:
                            if exact_age is not None and exact_age >= general_service_age:
                                retirement_reason = f"Owned aircraft (detail data), age {formatted_age} years exceeds {general_service_age} years standard, retire in {retirement_year}"
                            else:
                                retirement_reason = f"Owned aircraft (detail data), age {formatted_age} years, retire in {retirement_year}"
                        else:
                            retirement_reason = f"Owned aircraft (detail data), age {formatted_age} years, reach {general_service_age} years standard in {retirement_year}"
                    else:
                        retirement_reason = f"Owned aircraft (detail data), age {formatted_age} years, retirement beyond analysis range"

                    # 判断预测类型
                    if exact_age is not None:
                        if exact_age >= general_service_age:
                            prediction_type = "Already Exceeded Age Standard"
                        elif retirement_year == self.base_date.year:
                            prediction_type = "Exceeding Age Standard This Year"
                        else:
                            prediction_type = "Normal Retirement Prediction"
                    else:
                        prediction_type = "Age-based Prediction"

                    # 记录结果
                    if retirement_year and retirement_year in self.analysis_years:
                        self.results_by_status[normalized_status]['owned'][normalized_operator][retirement_year] += 1

                        aircraft_info = {
                            'Registration': registration,
                            'Serial Number': serial_number,
                            'Master Series': normalized_model,
                            'Age': exact_age,
                            'FormattedAge': formatted_age,
                            'In Service Date': in_service_date,
                            'Retirement Reason': retirement_reason,
                            'Type': 'Owned',
                            'LeaseType': "Owned",  # 统一显示为自购
                            'PredictionType': prediction_type,
                            'RetirementYear': retirement_year  # 直接存储退役年份
                        }
                        self.details_by_airline[normalized_operator]['owned'][normalized_status].append(aircraft_info)

                        # 更新机型逐年统计
                        self._update_model_year_stats(normalized_model, retirement_year, 'Owned')

                    return  # 处理完成，返回

                # 租赁飞机，按租赁处理
                # 精确计算机龄
                exact_age = self._calculate_exact_age(in_service_date, detail_age)

                # 格式化机龄为一位小数
                formatted_age = f"{exact_age:.1f}" if exact_age is not None else ""

                # 计算租赁飞机的退役年份
                lease_results = self._calculate_leased_retirement_years(
                    exact_age, ownership_type, lease_start, lease_end)

                lease_end_year = lease_results['lease_end_year']
                both_meet = lease_results['both_meet']

                # 获取租赁类型（从详细数据）
                lease_type_name = lease_type_from_detail

                # 记录结果
                if lease_end_year and lease_end_year in self.analysis_years:
                    # 所有租赁到期的飞机都计入"租赁到期"
                    self.results_by_status[normalized_status]['lease']['lease_end'][normalized_operator][
                        lease_end_year] += 1

                    # 构建预测类型
                    prediction_type = lease_results['prediction_type']
                    if both_meet:
                        prediction_type += " + Age Prediction"

                    aircraft_info = {
                        'Registration': registration,
                        'Serial Number': serial_number,
                        'Master Series': normalized_model,
                        'Age': exact_age,  # 原始数值
                        'FormattedAge': formatted_age,  # 格式化后的机龄
                        'In Service Date': in_service_date,
                        'Retirement Reason': lease_results['lease_end_reason'],
                        'Type': 'Leased',
                        'LeaseType': lease_type_name,  # 租赁类型
                        'PredictionType': prediction_type,  # 预测类型
                        'BothMeet': both_meet,  # 标记是否同时满足双标准
                        'RetirementYear': lease_end_year  # 直接存储退役年份
                    }
                    self.details_by_airline[normalized_operator]['lease_end'][normalized_status].append(aircraft_info)

                    # 更新机型逐年统计
                    self._update_model_year_stats(normalized_model, lease_end_year, 'Leased')

                    # 如果同时满足双标准，则额外计入"双标准满足"
                    if both_meet:
                        self.results_by_status[normalized_status]['lease']['both'][normalized_operator][
                            lease_end_year] += 1

                        both_aircraft_info = aircraft_info.copy()
                        both_aircraft_info['Retirement Reason'] += " (Both Standards Met)"
                        self.details_by_airline[normalized_operator]['both'][normalized_status].append(
                            both_aircraft_info)

        except Exception as e:
            traceback.print_exc()
            self._add_problem_data(aircraft_row, f"Analysis error: {str(e)}")

    def _update_model_year_stats(self, model, year, aircraft_type):
        """更新机型逐年退役统计"""
        if model not in self.model_year_stats:
            self.model_year_stats[model] = {}

        if year not in self.model_year_stats[model]:
            self.model_year_stats[model][year] = {'Owned': 0, 'Leased': 0, 'Total': 0}

        # 根据飞机类型更新统计
        if aircraft_type == 'Owned':
            self.model_year_stats[model][year]['Owned'] += 1
        elif aircraft_type == 'Leased':
            self.model_year_stats[model][year]['Leased'] += 1

        # 更新总计
        self.model_year_stats[model][year]['Total'] = (
                self.model_year_stats[model][year]['Owned'] +
                self.model_year_stats[model][year]['Leased']
        )

    def _add_problem_data(self, aircraft_row, reason):
        """添加有问题的数据"""
        problem_record = {
            'Registration': aircraft_row.get('Registration'),
            'Serial Number': aircraft_row.get('Serial Number'),
            'Operator': aircraft_row.get('Operator'),
            'Master Series': aircraft_row.get('Master Series'),
            'Status': aircraft_row.get('Status'),
            'Age': aircraft_row.get('Age'),
            'Lease Type': aircraft_row.get('Lease Type'),
            'Lease End': aircraft_row.get('Lease End'),
            'Problem Reason': reason
        }
        self.problem_data.append(problem_record)

    def _calculate_totals(self):
        """计算统计数据 - 修复重复计算问题"""
        total_owned = 0
        total_lease_end = 0
        total_lease_both = 0

        # 使用集合来避免重复计算同一架飞机
        owned_aircraft_set = set()  # 存储自购飞机唯一标识
        lease_end_aircraft_set = set()  # 存储租赁飞机唯一标识
        both_aircraft_set = set()  # 存储双标准飞机唯一标识

        # 统计自购飞机（非重复）
        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    if aircraft_id not in owned_aircraft_set:
                        owned_aircraft_set.add(aircraft_id)
                        total_owned += 1

        # 统计租赁飞机（非重复）
        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                # 统计租赁到期飞机
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    if aircraft_id not in lease_end_aircraft_set:
                        lease_end_aircraft_set.add(aircraft_id)
                        total_lease_end += 1

                # 统计双标准满足飞机
                for aircraft in self.details_by_airline[airline]['both'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    if aircraft_id not in both_aircraft_set:
                        both_aircraft_set.add(aircraft_id)
                        total_lease_both += 1

        # 计算租赁飞机总数（租赁到期飞机数）
        total_lease = total_lease_end

        # 计算仅租赁到期（不包括双标准）
        total_lease_end_only = total_lease_end - total_lease_both

        # 总分析飞机数（非重复）
        total_all = total_owned + total_lease

        return {
            'total_owned': total_owned,
            'total_lease': total_lease,
            'total_lease_end_only': total_lease_end_only,
            'total_lease_both': total_lease_both,
            'total_all': total_all,
            'owned_aircraft_count': len(owned_aircraft_set),
            'lease_aircraft_count': len(lease_end_aircraft_set),
            'both_aircraft_count': len(both_aircraft_set)
        }

    def _get_total_analyzed_aircraft(self):
        """获取分析飞机总数（非重复）"""
        aircraft_set = set()

        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                # 自购飞机
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    aircraft_set.add(aircraft_id)

                # 租赁飞机
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    aircraft_set.add(aircraft_id)

        return len(aircraft_set)

    def generate_results_excel(self, output_file):
        """生成结果Excel文件"""
        try:
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                # 1. 数据说明 - 优化版本
                totals = self._calculate_totals()

                # 计算更多统计信息
                total_analyzed_aircraft = self._get_total_analyzed_aircraft()
                analysis_period_years = len(self.analysis_years)

                # 计算每年平均退役数量
                yearly_totals = self._get_yearly_total_counts()
                average_per_year = sum(
                    yearly_totals.values()) / analysis_period_years if analysis_period_years > 0 else 0

                info_data = {
                    'Item': [
                        'Analysis Date',
                        'Base Date',
                        'Analysis Start Year',
                        'Analysis End Year',
                        'Analysis Period (Years)',
                        'Number of Models Analyzed',
                        'Data Source',
                        'Owned Aircraft (Unique)',
                        'Leased Aircraft (Unique)',
                        'Lease End Only Aircraft',
                        'Both Standards Met Aircraft',
                        'Total Retiring Aircraft (Unique)',
                        'Average Per Year',
                        'Problem Data Count'
                    ],
                    'Value': [
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        self.base_date.strftime('%Y-%m-%d'),
                        str(self.analysis_years[0]),
                        str(self.analysis_years[-1]),
                        str(analysis_period_years),
                        str(len(self.narrow_body_models)),
                        'Main Data + Airline Detail Files',
                        str(totals['total_owned']),
                        str(totals['total_lease']),
                        str(totals['total_lease_end_only']),
                        str(totals['total_lease_both']),
                        str(totals['total_all']),
                        f"{average_per_year:.1f}",
                        str(len(self.problem_data))
                    ]
                }

                # 添加更多说明
                info_data['Item'].extend([
                    'Analysis Scope',
                    'Analysis Status',
                    'Aircraft Category',
                    'Geographical Scope',
                    'Airline Groups Count',
                    'Owned Aircraft Retirement Standard',
                    'Operating Lease Age Threshold',
                    'Financial Lease Term'
                ])

                info_data['Value'].extend([
                    'All Chinese Airlines Narrow-body',
                    'In Service + Storage',
                    'Narrow-body (including regional)',
                    'China Mainland + Unassigned (China)',
                    str(len(self.selected_groups)),
                    f"{self.retirement_standards['general_service_age']} years",
                    f"{self.retirement_standards['operating_age_threshold']} years",
                    f"{self.retirement_standards['financial_lease_term']} years"
                ])

                info_df = pd.DataFrame(info_data)
                info_df.to_excel(writer, sheet_name='Data Description', index=False)

                # 2. 总览报告
                overview_data = self._generate_overview_data()
                df_overview = pd.DataFrame(overview_data)
                df_overview.to_excel(writer, sheet_name='Overview Report', index=False)

                # 3. 按年份汇总表
                year_summary_data = self._generate_year_summary_data()
                df_year_summary = pd.DataFrame(year_summary_data)
                df_year_summary.to_excel(writer, sheet_name='Yearly Summary', index=False)

                # 4. 航司每年退役数量表
                airline_year_data = self._generate_airline_year_data()
                if airline_year_data:
                    df_airline_year = pd.DataFrame(airline_year_data)
                    df_airline_year.to_excel(writer, sheet_name='Airline Yearly Summary', index=False)

                # 5. 机型逐年退役预测表
                model_year_data = self._generate_model_year_data()
                if model_year_data:
                    df_model_year = pd.DataFrame(model_year_data)
                    df_model_year.to_excel(writer, sheet_name='Model Yearly Retirement', index=False)

                # 6. 综合查询表
                all_aircraft_data = self._generate_all_aircraft_data()
                if all_aircraft_data:
                    df_all_aircraft = pd.DataFrame(all_aircraft_data)

                    # 修复：确保列名正确，然后排序
                    if all(col in df_all_aircraft.columns for col in ['Group', 'Airline', 'Retirement Year', 'Type']):
                        df_all_aircraft = df_all_aircraft.sort_values(['Group', 'Airline', 'Retirement Year', 'Type'])
                    else:
                        # 如果缺少某些列，只按存在的列排序
                        available_columns = [col for col in ['Group', 'Airline', 'Retirement Year', 'Type']
                                             if col in df_all_aircraft.columns]
                        if available_columns:
                            df_all_aircraft = df_all_aircraft.sort_values(available_columns)

                    df_all_aircraft.to_excel(writer, sheet_name='Detailed Query', index=False)

                # 7. 按航司汇总表
                airline_summary_data = self._generate_airline_summary_data()
                if airline_summary_data:
                    df_airline_summary = pd.DataFrame(airline_summary_data)
                    df_airline_summary.to_excel(writer, sheet_name='Airline Summary', index=False)

                # 8. 按机型汇总表
                model_summary_data = self._generate_model_summary_data()
                if model_summary_data:
                    df_model_summary = pd.DataFrame(model_summary_data)
                    df_model_summary.to_excel(writer, sheet_name='Model Summary', index=False)

                # 9. 问题数据
                if self.problem_data:
                    problem_df = pd.DataFrame(self.problem_data)
                    problem_df.to_excel(writer, sheet_name='Problem Data', index=False)

                # 10. 退役标准参数表
                standards_data = self._generate_standards_data()
                df_standards = pd.DataFrame(standards_data)
                df_standards.to_excel(writer, sheet_name='Retirement Standards', index=False)

                # 11. 航司机型汇总表
                airline_model_data = self._generate_airline_model_data()
                if airline_model_data:
                    df_airline_model = pd.DataFrame(airline_model_data)
                    df_airline_model.to_excel(writer, sheet_name='Airline Model Summary', index=False)

                # 12. 机型退役详细统计
                model_detailed_data = self._generate_model_detailed_data()
                if model_detailed_data:
                    df_model_detailed = pd.DataFrame(model_detailed_data)
                    df_model_detailed.to_excel(writer, sheet_name='Model Detailed Stats', index=False)

            return True
        except Exception as e:
            traceback.print_exc()
            return False

    def _get_yearly_total_counts(self):
        """获取每年的退役总数"""
        yearly_totals = {}

        for year in self.analysis_years:
            yearly_totals[year] = 0

            for status in ['In Service', 'Storage']:
                for airline in self.all_airlines:
                    yearly_totals[year] += self.results_by_status[status]['owned'][airline].get(year, 0)
                    yearly_totals[year] += self.results_by_status[status]['lease']['lease_end'][airline].get(year, 0)

        return yearly_totals

    def _generate_overview_data(self):
        """生成总览报告数据 - 修复重复计算问题"""
        overview_data = []

        # 使用集合避免重复计算
        group_stats = {}

        for group_name in self.airline_groups.keys():
            owned_set = set()
            lease_end_set = set()
            both_set = set()

            for airline in self.airline_groups[group_name]:
                for status in ['In Service', 'Storage']:
                    # 自购飞机
                    for aircraft in self.details_by_airline[airline]['owned'][status]:
                        aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                        owned_set.add(aircraft_id)

                    # 租赁飞机
                    for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                        aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                        lease_end_set.add(aircraft_id)

                    # 双标准飞机
                    for aircraft in self.details_by_airline[airline]['both'][status]:
                        aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                        both_set.add(aircraft_id)

            group_owned = len(owned_set)
            group_lease_end = len(lease_end_set)
            group_lease_both = len(both_set)

            # 计算仅租赁到期（不包括双标准）
            group_lease_end_only = group_lease_end - group_lease_both

            if group_owned + group_lease_end > 0:
                overview_data.append({
                    'Group': group_name,
                    'Owned Aircraft': group_owned,
                    'Lease-End Only': group_lease_end_only,
                    'Both Standards Met': group_lease_both,
                    'Total Leased': group_lease_end,
                    'Total': group_owned + group_lease_end
                })

                group_stats[group_name] = {
                    'owned': group_owned,
                    'lease_end': group_lease_end,
                    'both': group_lease_both
                }

        # 添加总计行
        if overview_data:
            total_owned = sum(row['Owned Aircraft'] for row in overview_data)
            total_lease_end_only = sum(row['Lease-End Only'] for row in overview_data)
            total_lease_both = sum(row['Both Standards Met'] for row in overview_data)
            total_lease = sum(row['Total Leased'] for row in overview_data)
            total_all = sum(row['Total'] for row in overview_data)

            overview_data.append({
                'Group': 'Total',
                'Owned Aircraft': total_owned,
                'Lease-End Only': total_lease_end_only,
                'Both Standards Met': total_lease_both,
                'Total Leased': total_lease,
                'Total': total_all
            })

        return overview_data

    def _generate_year_summary_data(self):
        """生成按年份汇总数据 - 修复重复计算问题"""
        year_summary_data = []

        for year in self.analysis_years:
            year_owned = 0
            year_lease_end = 0
            year_both = 0

            # 使用集合避免重复计算
            owned_set = set()
            lease_end_set = set()
            both_set = set()

            for status in ['In Service', 'Storage']:
                for airline in self.all_airlines:
                    # 统计自购飞机
                    for aircraft in self.details_by_airline[airline]['owned'][status]:
                        # 使用直接存储的退役年份
                        retirement_year = aircraft.get('RetirementYear')
                        if retirement_year == year:
                            aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                            if aircraft_id not in owned_set:
                                owned_set.add(aircraft_id)
                                year_owned += 1

                    # 统计租赁飞机
                    for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                        # 使用直接存储的退役年份
                        retirement_year = aircraft.get('RetirementYear')
                        if retirement_year == year:
                            aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                            if aircraft_id not in lease_end_set:
                                lease_end_set.add(aircraft_id)
                                year_lease_end += 1

                    # 统计双标准飞机
                    for aircraft in self.details_by_airline[airline]['both'][status]:
                        # 使用直接存储的退役年份
                        retirement_year = aircraft.get('RetirementYear')
                        if retirement_year == year:
                            aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                            if aircraft_id not in both_set:
                                both_set.add(aircraft_id)
                                year_both += 1

            # 计算仅租赁到期（不包括双标准）
            year_lease_end_only = year_lease_end - year_both
            year_lease_total = year_lease_end  # 租赁飞机总数
            year_total = year_owned + year_lease_total

            year_summary_data.append({
                'Year': year,
                'Owned Aircraft': year_owned,
                'Lease-End Only': year_lease_end_only,
                'Both Standards Met': year_both,
                'Total Leased': year_lease_total,
                'Total': year_total
            })

        return year_summary_data

    def _generate_airline_year_data(self):
        """生成航司每年退役数量数据 - 修复重复计算问题"""
        airline_year_data = []

        # 首先收集所有有数据的航司
        airlines_with_data = []
        for airline in self.all_airlines:
            has_data = False
            for status in ['In Service', 'Storage']:
                if (len(self.details_by_airline[airline]['owned'][status]) > 0 or
                        len(self.details_by_airline[airline]['lease_end'][status]) > 0):
                    has_data = True
                    break
            if has_data:
                airlines_with_data.append(airline)

        for airline in airlines_with_data:
            row = {'Airline': airline, 'Group': self._get_group_for_airline(airline)}
            total = 0

            # 为每个年份创建集合避免重复
            yearly_counts = {year: set() for year in self.analysis_years}

            for status in ['In Service', 'Storage']:
                # 自购飞机
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    retirement_year = aircraft.get('RetirementYear')
                    if retirement_year and retirement_year in self.analysis_years:
                        aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                        if aircraft_id not in yearly_counts[retirement_year]:
                            yearly_counts[retirement_year].add(aircraft_id)

                # 租赁飞机
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    retirement_year = aircraft.get('RetirementYear')
                    if retirement_year and retirement_year in self.analysis_years:
                        aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                        if aircraft_id not in yearly_counts[retirement_year]:
                            yearly_counts[retirement_year].add(aircraft_id)

            # 填充行数据
            for year in self.analysis_years:
                count = len(yearly_counts[year])
                row[f'{year}'] = count
                total += count

            row['Total'] = total
            airline_year_data.append(row)

        # 添加总计行
        if airline_year_data:
            total_row = {'Airline': 'Total', 'Group': ''}
            for year in self.analysis_years:
                year_total = sum(row.get(f'{year}', 0) for row in airline_year_data)
                total_row[f'{year}'] = year_total
            total_row['Total'] = sum(row.get('Total', 0) for row in airline_year_data)
            airline_year_data.append(total_row)

        return airline_year_data

    def _generate_model_year_data(self):
        """生成机型逐年退役数量数据"""
        model_year_data = []

        # 收集所有机型
        all_models = set()
        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    model = aircraft.get('Master Series')
                    if model:
                        all_models.add(model)
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    model = aircraft.get('Master Series')
                    if model:
                        all_models.add(model)

        all_models = sorted(all_models)

        for model in all_models:
            row = {'Model': model}

            # 为每个年份创建集合避免重复
            yearly_stats = {year: {'owned_set': set(), 'lease_set': set()} for year in self.analysis_years}

            for airline in self.all_airlines:
                for status in ['In Service', 'Storage']:
                    # 自购飞机
                    for aircraft in self.details_by_airline[airline]['owned'][status]:
                        if aircraft.get('Master Series') == model:
                            retirement_year = aircraft.get('RetirementYear')
                            if retirement_year and retirement_year in self.analysis_years:
                                aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                                if aircraft_id not in yearly_stats[retirement_year]['owned_set']:
                                    yearly_stats[retirement_year]['owned_set'].add(aircraft_id)

                    # 租赁飞机
                    for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                        if aircraft.get('Master Series') == model:
                            retirement_year = aircraft.get('RetirementYear')
                            if retirement_year and retirement_year in self.analysis_years:
                                aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                                if aircraft_id not in yearly_stats[retirement_year]['lease_set']:
                                    yearly_stats[retirement_year]['lease_set'].add(aircraft_id)

            # 填充行数据
            total_owned = 0
            total_lease = 0
            total_all = 0

            for year in self.analysis_years:
                owned_count = len(yearly_stats[year]['owned_set'])
                lease_count = len(yearly_stats[year]['lease_set'])
                year_total = owned_count + lease_count

                row[f'{year}-Owned'] = owned_count
                row[f'{year}-Leased'] = lease_count
                row[f'{year}-Total'] = year_total

                total_owned += owned_count
                total_lease += lease_count
                total_all += year_total

            row['Total-Owned'] = total_owned
            row['Total-Leased'] = total_lease
            row['Total'] = total_all

            model_year_data.append(row)

        # 添加总计行
        if model_year_data:
            total_row = {'Model': 'Total'}

            for year in self.analysis_years:
                total_owned = sum(row.get(f'{year}-Owned', 0) for row in model_year_data)
                total_lease = sum(row.get(f'{year}-Leased', 0) for row in model_year_data)
                total_all = sum(row.get(f'{year}-Total', 0) for row in model_year_data)

                total_row[f'{year}-Owned'] = total_owned
                total_row[f'{year}-Leased'] = total_lease
                total_row[f'{year}-Total'] = total_all

            # 计算整体总计
            total_owned_all = sum(row.get('Total-Owned', 0) for row in model_year_data)
            total_lease_all = sum(row.get('Total-Leased', 0) for row in model_year_data)
            total_all_all = sum(row.get('Total', 0) for row in model_year_data)

            total_row['Total-Owned'] = total_owned_all
            total_row['Total-Leased'] = total_lease_all
            total_row['Total'] = total_all_all

            model_year_data.append(total_row)

        return model_year_data

    def _generate_all_aircraft_data(self):
        """生成综合查询表数据"""
        all_aircraft_data = []

        # 添加自购飞机
        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    # 使用直接存储的退役年份
                    retirement_year = aircraft.get('RetirementYear')
                    if retirement_year:
                        # 简化自购飞机租赁类型显示
                        lease_type = aircraft.get('LeaseType', 'Owned')
                        if "Owned" in lease_type:
                            lease_type_display = "Owned"
                        else:
                            lease_type_display = lease_type

                        all_aircraft_data.append({
                            'Group': self._get_group_for_airline(airline),
                            'Airline': airline,
                            'Status': status,
                            'Type': 'Owned',
                            'Lease Type': lease_type_display,
                            'Standard': '',
                            'Prediction Type': aircraft.get('PredictionType', 'Age-based Prediction'),
                            'Retirement Year': retirement_year,
                            'Registration': aircraft.get('Registration'),
                            'Serial Number': aircraft.get('Serial Number'),
                            'Model': aircraft.get('Master Series'),
                            'Age': aircraft.get('FormattedAge', ''),
                            'In Service Date': self._format_date(aircraft.get('In Service Date')),
                            'Retirement Reason': aircraft.get('Retirement Reason')
                        })

        # 添加租赁飞机
        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                # 仅租赁到期
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    retirement_year = aircraft.get('RetirementYear')
                    if retirement_year:
                        both_meet = aircraft.get('BothMeet', False)
                        standard_type = 'Both Standards Met' if both_meet else 'Lease End Only'

                        # 获取租赁类型
                        lease_type = aircraft.get('LeaseType', 'Lease - Unknown Type')
                        # 简化租赁类型显示
                        if 'Owned' in lease_type:
                            lease_type_display = 'Owned'
                        elif 'Financial' in lease_type:
                            lease_type_display = 'Financial Lease'
                        elif 'Operating' in lease_type:
                            lease_type_display = 'Operating Lease'
                        elif 'Guaranteed' in lease_type:
                            lease_type_display = 'Guaranteed Lease'
                        elif 'Non-guaranteed' in lease_type:
                            lease_type_display = 'Non-guaranteed Lease'
                        elif 'Sale' in lease_type:
                            lease_type_display = 'Sale and Leaseback'
                        elif 'Unknown' in lease_type:
                            lease_type_display = 'Lease - Unknown Type'
                        else:
                            lease_type_display = lease_type

                        all_aircraft_data.append({
                            'Group': self._get_group_for_airline(airline),
                            'Airline': airline,
                            'Status': status,
                            'Type': 'Leased',
                            'Lease Type': lease_type_display,
                            'Standard': standard_type,
                            'Prediction Type': aircraft.get('PredictionType', ''),
                            'Retirement Year': retirement_year,
                            'Registration': aircraft.get('Registration'),
                            'Serial Number': aircraft.get('Serial Number'),
                            'Model': aircraft.get('Master Series'),
                            'Age': aircraft.get('FormattedAge', ''),
                            'In Service Date': self._format_date(aircraft.get('In Service Date')),
                            'Retirement Reason': aircraft.get('Retirement Reason')
                        })

        return all_aircraft_data

    def _get_retirement_year_from_aircraft(self, aircraft):
        """从飞机信息中提取退役年份"""
        # 优先使用直接存储的退役年份
        if 'RetirementYear' in aircraft:
            return aircraft['RetirementYear']

        # 如果没有，则从退役原因中提取年份
        reason = aircraft.get('Retirement Reason', '')
        # 查找4位数字的年份
        year_match = re.search(r'(\d{4})', reason)
        if year_match:
            return int(year_match.group(1))

        # 如果没有找到，返回分析开始年份
        return self.analysis_years[0] if self.analysis_years else None

    def _format_date(self, date_value):
        """格式化日期，只保留年月日"""
        if pd.isna(date_value) or date_value is None or str(date_value).strip() == '':
            return ""

        try:
            if isinstance(date_value, str):
                # 尝试解析日期字符串
                date_str = date_value.split()[0]  # 只取日期部分
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                return date_obj.strftime('%Y-%m-%d')
            elif hasattr(date_value, 'strftime'):
                # 如果是datetime对象
                return date_value.strftime('%Y-%m-%d')
            else:
                # 其他情况，尝试转换
                return str(date_value)
        except Exception as e:
            return str(date_value)

    def _generate_airline_summary_data(self):
        """生成按航司汇总数据 - 修复重复计算问题"""
        airline_summary_data = []

        for airline in self.all_airlines:
            # 使用集合避免重复
            owned_set = set()
            lease_end_set = set()
            both_set = set()

            for status in ['In Service', 'Storage']:
                # 自购飞机
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    owned_set.add(aircraft_id)

                # 租赁飞机
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    lease_end_set.add(aircraft_id)

                # 双标准飞机
                for aircraft in self.details_by_airline[airline]['both'][status]:
                    aircraft_id = f"{aircraft.get('Registration')}_{aircraft.get('Serial Number')}"
                    both_set.add(aircraft_id)

            total_owned = len(owned_set)
            total_lease_end = len(lease_end_set)
            total_both = len(both_set)

            # 计算仅租赁到期（不包括双标准）
            total_lease_end_only = total_lease_end - total_both
            total_lease_total = total_lease_end  # 租赁飞机总数

            if total_owned + total_lease_total > 0:
                airline_summary_data.append({
                    'Airline': airline,
                    'Group': self._get_group_for_airline(airline),
                    'Owned Aircraft': total_owned,
                    'Lease-End Only': total_lease_end_only,
                    'Both Standards Met': total_both,
                    'Total Leased': total_lease_total,
                    'Total': total_owned + total_lease_total
                })

        # 添加总计行
        if airline_summary_data:
            total_row = {
                'Airline': 'Total',
                'Group': '',
                'Owned Aircraft': sum(row['Owned Aircraft'] for row in airline_summary_data),
                'Lease-End Only': sum(row['Lease-End Only'] for row in airline_summary_data),
                'Both Standards Met': sum(row['Both Standards Met'] for row in airline_summary_data),
                'Total Leased': sum(row['Total Leased'] for row in airline_summary_data),
                'Total': sum(row['Total'] for row in airline_summary_data)
            }
            airline_summary_data.append(total_row)

        return airline_summary_data

    def _generate_model_summary_data(self):
        """生成按机型汇总数据"""
        model_summary_data = []

        # 收集所有机型及其统计
        model_stats = {}

        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                # 自购飞机
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    model = aircraft.get('Master Series')
                    if model:
                        if model not in model_stats:
                            model_stats[model] = {'Owned': 0, 'Leased': 0, 'Total': 0}
                        model_stats[model]['Owned'] += 1
                        model_stats[model]['Total'] += 1

                # 租赁飞机
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    model = aircraft.get('Master Series')
                    if model:
                        if model not in model_stats:
                            model_stats[model] = {'Owned': 0, 'Leased': 0, 'Total': 0}
                        model_stats[model]['Leased'] += 1
                        model_stats[model]['Total'] += 1

        # 转换为列表格式
        for model, stats in sorted(model_stats.items()):
            model_summary_data.append({
                'Model': model,
                'Owned Count': stats['Owned'],
                'Leased Count': stats['Leased'],
                'Total': stats['Total']
            })

        # 添加总计行
        if model_summary_data:
            total_row = {
                'Model': 'Total',
                'Owned Count': sum(row['Owned Count'] for row in model_summary_data),
                'Leased Count': sum(row['Leased Count'] for row in model_summary_data),
                'Total': sum(row['Total'] for row in model_summary_data)
            }
            model_summary_data.append(total_row)

        return model_summary_data

    def _generate_standards_data(self):
        """生成退役标准参数数据"""
        standards_data = {
            'Parameter Name': ['General Aircraft Service Age Standard (a years)',
                               'Operating Lease Age Threshold (x years)',
                               f"Operating Lease Under {self.retirement_standards['operating_age_threshold']} Years Lease Term (y years)",
                               f"Operating Lease Over {self.retirement_standards['operating_age_threshold']} Years Lease Term (z years)",
                               'Financial Lease Term (b years)'],
            'Parameter Value': [self.retirement_standards['general_service_age'],
                                self.retirement_standards['operating_age_threshold'],
                                self.retirement_standards['operating_lease_young'],
                                self.retirement_standards['operating_lease_old'],
                                self.retirement_standards['financial_lease_term']],
            'Description': ['Owned aircraft retirement age standard',
                            'Operating lease age threshold for determining lease term',
                            'Operating lease term for aircraft under this age threshold',
                            'Operating lease term for aircraft over this age threshold',
                            'Financial lease fixed term']
        }

        return standards_data

    def _generate_airline_model_data(self):
        """生成航司机型汇总表"""
        airline_model_data = []

        # 收集数据
        data_dict = {}

        for airline in self.all_airlines:
            airline_data = {}

            for status in ['In Service', 'Storage']:
                # 自购飞机
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    model = aircraft.get('Master Series')
                    if model:
                        if model not in airline_data:
                            airline_data[model] = {'Owned': 0, 'Leased': 0, 'Total': 0}
                        airline_data[model]['Owned'] += 1
                        airline_data[model]['Total'] += 1

                # 租赁飞机
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    model = aircraft.get('Master Series')
                    if model:
                        if model not in airline_data:
                            airline_data[model] = {'Owned': 0, 'Leased': 0, 'Total': 0}
                        airline_data[model]['Leased'] += 1
                        airline_data[model]['Total'] += 1

            # 添加到结果
            for model, counts in airline_data.items():
                airline_model_data.append({
                    'Airline': airline,
                    'Group': self._get_group_for_airline(airline),
                    'Model': model,
                    'Owned Count': counts['Owned'],
                    'Leased Count': counts['Leased'],
                    'Total': counts['Total']
                })

        return airline_model_data

    def _generate_model_detailed_data(self):
        """生成机型退役详细统计数据"""
        model_detailed_data = []

        # 收集所有机型
        all_models = set()
        for airline in self.all_airlines:
            for status in ['In Service', 'Storage']:
                for aircraft in self.details_by_airline[airline]['owned'][status]:
                    all_models.add(aircraft.get('Master Series'))
                for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                    all_models.add(aircraft.get('Master Series'))

        # 转换为排序列表
        all_models = sorted([m for m in all_models if m])

        for model in all_models:
            # 统计各年份退役数量
            year_stats = {}
            for year in self.analysis_years:
                year_stats[year] = 0

            # 统计各航司退役数量
            airline_stats = {}

            for airline in self.all_airlines:
                airline_count = 0

                for status in ['In Service', 'Storage']:
                    # 自购飞机
                    for aircraft in self.details_by_airline[airline]['owned'][status]:
                        if aircraft.get('Master Series') == model:
                            retirement_year = aircraft.get('RetirementYear')
                            if retirement_year and retirement_year in year_stats:
                                year_stats[retirement_year] += 1
                                airline_count += 1

                    # 租赁飞机
                    for aircraft in self.details_by_airline[airline]['lease_end'][status]:
                        if aircraft.get('Master Series') == model:
                            retirement_year = aircraft.get('RetirementYear')
                            if retirement_year and retirement_year in year_stats:
                                year_stats[retirement_year] += 1
                                airline_count += 1

                if airline_count > 0:
                    airline_stats[airline] = airline_count

            # 计算总计
            total_by_year = sum(year_stats.values())

            # 创建数据行
            row = {'Model': model}

            # 添加年份数据
            for year in self.analysis_years:
                row[f'{year}'] = year_stats[year]

            # 添加总计
            row['Total Retiring'] = total_by_year

            # 添加拥有该机型的航司数量
            row['Airlines Count'] = len(airline_stats)

            # 添加主要使用航司（最多5个）
            top_airlines = sorted(airline_stats.items(), key=lambda x: x[1], reverse=True)[:5]
            row['Main Airlines'] = ', '.join([f"{airline}({count})" for airline, count in top_airlines])

            model_detailed_data.append(row)

        return model_detailed_data

    def generate_visualizations(self):
        """生成可视化图表"""
        charts = {}

        # 1. 按年份汇总图表
        year_summary_data = self._generate_year_summary_data()
        if year_summary_data:
            df_year = pd.DataFrame(year_summary_data)

            # 使用plotly创建交互式图表
            fig1 = go.Figure()

            # 添加堆叠柱状图
            fig1.add_trace(go.Bar(
                x=df_year['Year'],
                y=df_year['Owned Aircraft'],
                name='Owned Aircraft',
                marker_color='#1E88E5'
            ))

            fig1.add_trace(go.Bar(
                x=df_year['Year'],
                y=df_year['Lease-End Only'],
                name='Lease-End Only',
                marker_color='#43A047'
            ))

            fig1.add_trace(go.Bar(
                x=df_year['Year'],
                y=df_year['Both Standards Met'],
                name='Both Standards Met',
                marker_color='#FF9800'
            ))

            fig1.update_layout(
                title='Yearly Retirement Distribution',
                xaxis_title='Year',
                yaxis_title='Number of Aircraft',
                barmode='stack',
                template='plotly_white',
                height=500,
                hovermode='x unified'
            )

            charts['year_summary'] = fig1

        # 2. 机型退役统计图表
        model_summary_data = self._generate_model_summary_data()
        if model_summary_data and len(model_summary_data) > 1:  # 排除总计行
            df_model = pd.DataFrame(model_summary_data[:-1])  # 排除总计行
            df_model = df_model.sort_values('Total', ascending=False).head(15)  # 取前15个机型

            fig2 = go.Figure()

            fig2.add_trace(go.Bar(
                x=df_model['Model'],
                y=df_model['Owned Count'],
                name='Owned',
                marker_color='#1E88E5'
            ))

            fig2.add_trace(go.Bar(
                x=df_model['Model'],
                y=df_model['Leased Count'],
                name='Leased',
                marker_color='#43A047'
            ))

            fig2.update_layout(
                title='Top 15 Models Retirement Distribution',
                xaxis_title='Model',
                yaxis_title='Count',
                barmode='group',
                template='plotly_white',
                height=500,
                hovermode='x unified',
                xaxis_tickangle=-45
            )

            charts['model_summary'] = fig2

        # 3. 集团分布图表
        overview_data = self._generate_overview_data()
        if overview_data and len(overview_data) > 1:  # 排除总计行
            df_group = pd.DataFrame(overview_data[:-1])  # 排除总计行

            fig3 = go.Figure()

            fig3.add_trace(go.Bar(
                x=df_group['Group'],
                y=df_group['Total'],
                text=df_group['Total'],
                textposition='auto',
                marker_color=['#1E88E5', '#43A047', '#FF9800', '#9C27B0',
                              '#00BCD4', '#FF5722', '#795548', '#607D8B'][:len(df_group)]
            ))

            fig3.update_layout(
                title='Airline Group Retirement Distribution',
                xaxis_title='Airline Group',
                yaxis_title='Total Retiring Aircraft',
                template='plotly_white',
                height=500,
                hovermode='x unified'
            )

            charts['group_distribution'] = fig3

        # 4. 所有权类型分布饼图
        totals = self._calculate_totals()
        if totals['total_all'] > 0:
            fig4 = go.Figure(data=[go.Pie(
                labels=['Owned', 'Leased'],
                values=[totals['total_owned'], totals['total_lease']],
                hole=0.3,
                marker_colors=['#1E88E5', '#43A047']
            )])

            fig4.update_layout(
                title='Ownership Type Distribution',
                template='plotly_white',
                height=400
            )

            charts['ownership_distribution'] = fig4

        # 5. 租赁类型细分图表
        if totals['total_lease'] > 0:
            fig5 = go.Figure(data=[go.Pie(
                labels=['Lease-End Only', 'Both Standards Met'],
                values=[totals['total_lease_end_only'], totals['total_lease_both']],
                hole=0.3,
                marker_colors=['#FF9800', '#9C27B0']
            )])

            fig5.update_layout(
                title='Lease Type Breakdown',
                template='plotly_white',
                height=400
            )

            charts['lease_breakdown'] = fig5

        # 6. 年度趋势线图
        if year_summary_data:
            df_year = pd.DataFrame(year_summary_data)

            fig6 = go.Figure()

            fig6.add_trace(go.Scatter(
                x=df_year['Year'],
                y=df_year['Total'],
                mode='lines+markers',
                name='Total Retiring',
                line=dict(color='#1E88E5', width=3),
                marker=dict(size=8)
            ))

            fig6.add_trace(go.Scatter(
                x=df_year['Year'],
                y=df_year['Owned Aircraft'],
                mode='lines+markers',
                name='Owned Aircraft',
                line=dict(color='#43A047', width=2),
                marker=dict(size=6)
            ))

            fig6.add_trace(go.Scatter(
                x=df_year['Year'],
                y=df_year['Total Leased'],
                mode='lines+markers',
                name='Total Leased',
                line=dict(color='#FF9800', width=2),
                marker=dict(size=6)
            ))

            fig6.update_layout(
                title='Retirement Trend Over Years',
                xaxis_title='Year',
                yaxis_title='Number of Aircraft',
                template='plotly_white',
                height=500,
                hovermode='x unified'
            )

            charts['trend_chart'] = fig6

        return charts


# ====== 辅助函数 ======
def reset_analysis_state():
    """重置分析状态"""
    st.session_state.analyzer = None
    st.session_state.analysis_complete = False
    st.session_state.excel_data = None
    st.session_state.selected_groups = []
    st.session_state.file_mapping_created = False


def get_airline_groups():
    """获取航司集团列表"""
    return [
        'Air China Group',
        'China Eastern Group',
        'China Southern Group',
        'HNA Group',
        'Juneyao Group',
        'Local government',
        'Private',
        'Other'
    ]


# ====== Streamlit 应用主函数 ======
def main():
    # 初始化session state
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = None
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'excel_data' not in st.session_state:
        st.session_state.excel_data = None
    if 'selected_groups' not in st.session_state:
        st.session_state.selected_groups = get_airline_groups()  # 默认全选
    if 'file_mapping_created' not in st.session_state:
        st.session_state.file_mapping_created = False

    # 主标题
    st.markdown("<h1 class='main-title'>✈️ China Airline Narrow-body Retirement Analyzer v4.0</h1>",
                unsafe_allow_html=True)
    st.markdown(
        "<p class='sub-title'>Comprehensive analysis of future retirement trends for narrow-body aircraft in Chinese airlines</p>",
        unsafe_allow_html=True)

    # 创建标签页
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📁 Data Setup", "⚙️ Analysis Configuration", "📊 Results & Visualizations", "📈 Advanced Analysis"])

    with tab1:
        st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-header'>📁 Data Files Configuration</h3>", unsafe_allow_html=True)

        # 文件上传区域
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("<div class='upload-area'>", unsafe_allow_html=True)
            st.subheader("Main Data File")
            main_file = st.file_uploader("Upload main data file (Excel)", type=['xlsx', 'xls'], key="main_file",
                                         help="Upload the main Excel file containing aircraft data")

            if main_file:
                st.success(f"✓ File uploaded: {main_file.name}")
                st.info(f"File size: {main_file.size / 1024 / 1024:.2f} MB")
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.subheader("Detail Files Directory")
            st.markdown("""
            <div style="background-color: #E3F2FD; padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                <p style="margin: 0; color: #1565C0;">
                    <strong>Instructions:</strong> Enter the full path to the directory containing airline detail files.
                    Files should be named with pattern: <code>airline_details_*.xlsx</code>
                </p>
            </div>
            """, unsafe_allow_html=True)

            detail_dir = st.text_input("Directory path:", value="", key="detail_dir",
                                       help="Full path to directory containing airline detail files")

            if detail_dir:
                if os.path.exists(detail_dir):
                    # 检查目录下是否有详细文件
                    detail_files = [f for f in os.listdir(detail_dir) if f.endswith('.xlsx') and 'details' in f.lower()]
                    if detail_files:
                        st.success(f"✓ Found {len(detail_files)} detail files")

                        # 显示前5个文件
                        with st.expander("View detail files"):
                            for i, file in enumerate(detail_files[:5]):
                                st.write(f"• {file}")
                            if len(detail_files) > 5:
                                st.write(f"... and {len(detail_files) - 5} more files")
                    else:
                        st.warning("No detail files found in directory")
                else:
                    st.error("Directory does not exist")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-header'>⚙️ Analysis Parameters Configuration</h3>", unsafe_allow_html=True)

        # 日期设置
        col_date1, col_date2, col_date3 = st.columns(3)

        with col_date1:
            st.subheader("📅 Base Date")
            base_date = st.date_input("Select base date", value=datetime(2025, 12, 31),
                                      help="Reference date for age calculations")

        with col_date2:
            st.subheader("📅 Analysis Start Year")
            start_year = st.number_input("Start year", min_value=2000, max_value=2100, value=2026, step=1,
                                         help="First year of analysis period")

        with col_date3:
            st.subheader("📅 Analysis End Year")
            end_year = st.number_input("End year", min_value=2000, max_value=2100, value=2035, step=1,
                                       help="Last year of analysis period")

        if end_year <= start_year:
            st.error("End year must be greater than start year")

        st.markdown("---")

        # 退役标准参数设置
        st.subheader("⚙️ Retirement Standards Parameters")

        col_param1, col_param2, col_param3, col_param4, col_param5 = st.columns(5)

        with col_param1:
            general_service_age = st.number_input("a years (Owned aircraft)", min_value=1, max_value=50, value=18,
                                                  step=1,
                                                  help="General aircraft service age standard")

        with col_param2:
            operating_age_threshold = st.number_input("x years (Operating lease)", min_value=1, max_value=50, value=12,
                                                      step=1,
                                                      help="Operating lease age threshold")

        with col_param3:
            operating_lease_young = st.number_input("y years (Young aircraft)", min_value=1, max_value=50, value=12,
                                                    step=1,
                                                    help="Operating lease term for aircraft under x years")

        with col_param4:
            operating_lease_old = st.number_input("z years (Old aircraft)", min_value=1, max_value=50, value=18, step=1,
                                                  help="Operating lease term for aircraft over x years")

        with col_param5:
            financial_lease_term = st.number_input("b years (Financial lease)", min_value=1, max_value=50, value=18,
                                                   step=1,
                                                   help="Financial lease fixed term")

        st.markdown("---")

        # 航司集团选择 - 使用session_state管理
        st.subheader("✈️ Select Airline Groups")

        # 航司集团列表
        airline_groups = get_airline_groups()

        # 快速选择按钮
        col_btns1, col_btns2, col_btns3, col_btns4 = st.columns(4)

        with col_btns1:
            if st.button("Select All Groups", use_container_width=True, key="btn_select_all"):
                st.session_state.selected_groups = airline_groups.copy()
                st.rerun()

        with col_btns2:
            if st.button("Select Big Three", use_container_width=True, key="btn_select_three"):
                st.session_state.selected_groups = ['Air China Group', 'China Eastern Group', 'China Southern Group']
                st.rerun()

        with col_btns3:
            if st.button("Clear Selection", use_container_width=True, key="btn_clear"):
                st.session_state.selected_groups = []
                st.rerun()

        with col_btns4:
            if st.button("Reset to Default", use_container_width=True, key="btn_reset"):
                st.session_state.selected_groups = airline_groups.copy()
                st.rerun()

        # 多选框 - 使用session_state中的值
        selected_groups = st.multiselect(
            "Choose airline groups to analyze (multiple selection):",
            options=airline_groups,
            default=st.session_state.selected_groups,
            key="airline_groups_selector"
        )

        # 更新session_state
        st.session_state.selected_groups = selected_groups

        st.info(f"Selected {len(selected_groups)} airline groups")

        st.markdown("</div>", unsafe_allow_html=True)

        # 分析按钮
        st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-header'>🚀 Start Analysis</h3>", unsafe_allow_html=True)

        col_start, col_reset = st.columns(2)

        with col_start:
            analyze_button = st.button("Start Analysis", type="primary", use_container_width=True,
                                       disabled=not (main_file and detail_dir and selected_groups))

        with col_reset:
            if st.button("Reset Analysis", use_container_width=True, key="reset_analysis"):
                reset_analysis_state()
                st.rerun()

        if analyze_button:
            if not main_file:
                st.error("Please upload main data file")
            elif not detail_dir or not os.path.exists(detail_dir):
                st.error("Please enter a valid detail files directory path")
            elif not selected_groups:
                st.error("Please select at least one airline group")
            elif end_year <= start_year:
                st.error("End year must be greater than start year")
            else:
                # 显示进度和状态
                progress_bar = st.progress(0)
                status_container = st.empty()

                try:
                    # 保存主数据文件到临时位置
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
                        tmp_file.write(main_file.getbuffer())
                        main_file_path = tmp_file.name

                    # 更新状态
                    status_container.text("Initializing analyzer...")
                    progress_bar.progress(10)

                    # 创建分析器
                    analyzer = ChinaAirlineRetirementAnalyzer(
                        base_date=base_date.strftime('%Y-%m-%d'),
                        analysis_years=list(range(start_year, end_year + 1))
                    )

                    # 设置退役标准参数
                    standards_dict = {
                        'general_service_age': general_service_age,
                        'operating_age_threshold': operating_age_threshold,
                        'operating_lease_young': operating_lease_young,
                        'operating_lease_old': operating_lease_old,
                        'financial_lease_term': financial_lease_term
                    }
                    analyzer.set_retirement_standards(standards_dict)

                    # 设置选中的航司集团
                    analyzer.set_selected_groups(selected_groups)

                    # 更新状态
                    status_container.text("Creating airline file mapping...")
                    progress_bar.progress(30)

                    # 创建航司文件映射
                    analyzer.airline_file_mapping = analyzer._create_airline_file_mapping(detail_dir)

                    # 更新状态
                    status_container.text("Analyzing main data...")
                    progress_bar.progress(50)

                    # 分析主数据
                    success = analyzer.analyze_main_data(main_file_path)

                    if success:
                        # 更新状态
                        status_container.text("Generating results...")
                        progress_bar.progress(70)

                        # 生成Excel文件
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as output_file:
                            output_path = output_file.name
                            analyzer.generate_results_excel(output_path)

                            # 读取Excel文件到内存
                            with open(output_path, 'rb') as f:
                                excel_data = f.read()

                        # 更新状态
                        status_container.text("Finalizing analysis...")
                        progress_bar.progress(90)

                        # 保存到session state
                        st.session_state.analyzer = analyzer
                        st.session_state.analysis_complete = True
                        st.session_state.excel_data = excel_data
                        st.session_state.file_mapping_created = True

                        # 完成
                        progress_bar.progress(100)
                        status_container.text("Analysis complete!")

                        st.success("✅ Analysis complete! Switch to 'Results & Visualizations' tab to view results.")

                        # 清理临时文件
                        os.unlink(main_file_path)
                        os.unlink(output_path)
                    else:
                        st.error("Analysis failed. Please check your data files.")

                except Exception as e:
                    st.error(f"Analysis error: {str(e)}")
                    traceback.print_exc()

        st.markdown("</div>", unsafe_allow_html=True)

    with tab3:
        if st.session_state.analysis_complete and st.session_state.analyzer:
            analyzer = st.session_state.analyzer

            # 显示分析统计
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='section-header'>📊 Analysis Summary</h3>", unsafe_allow_html=True)

            # 关键指标
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.markdown("""
                <div class='metric-card'>
                    <div class='metric-label'>Total Retiring Aircraft</div>
                    <div class='metric-value'>{:,}</div>
                </div>
                """.format(analyzer.analysis_stats['total_analyzed']), unsafe_allow_html=True)

            with col2:
                st.markdown("""
                <div class='metric-card'>
                    <div class='metric-label'>Owned Aircraft</div>
                    <div class='metric-value'>{:,}</div>
                </div>
                """.format(analyzer.analysis_stats['total_owned']), unsafe_allow_html=True)

            with col3:
                st.markdown("""
                <div class='metric-card'>
                    <div class='metric-label'>Leased Aircraft</div>
                    <div class='metric-value'>{:,}</div>
                </div>
                """.format(analyzer.analysis_stats['total_lease']), unsafe_allow_html=True)

            with col4:
                st.markdown("""
                <div class='metric-card'>
                    <div class='metric-label'>Both Standards Met</div>
                    <div class='metric-value'>{:,}</div>
                </div>
                """.format(analyzer.analysis_stats['total_lease_both']), unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

            # 生成可视化图表
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='section-header'>📈 Visualization Charts</h3>", unsafe_allow_html=True)

            charts = analyzer.generate_visualizations()

            if charts:
                # 第一行：主要图表
                col_chart1, col_chart2 = st.columns(2)

                with col_chart1:
                    if 'year_summary' in charts:
                        st.plotly_chart(charts['year_summary'], use_container_width=True)

                with col_chart2:
                    if 'trend_chart' in charts:
                        st.plotly_chart(charts['trend_chart'], use_container_width=True)

                # 第二行：分布图表
                col_chart3, col_chart4 = st.columns(2)

                with col_chart3:
                    if 'model_summary' in charts:
                        st.plotly_chart(charts['model_summary'], use_container_width=True)

                with col_chart4:
                    if 'group_distribution' in charts:
                        st.plotly_chart(charts['group_distribution'], use_container_width=True)

                # 第三行：饼图
                col_chart5, col_chart6 = st.columns(2)

                with col_chart5:
                    if 'ownership_distribution' in charts:
                        st.plotly_chart(charts['ownership_distribution'], use_container_width=True)

                with col_chart6:
                    if 'lease_breakdown' in charts:
                        st.plotly_chart(charts['lease_breakdown'], use_container_width=True)

            st.markdown("</div>", unsafe_allow_html=True)

            # 数据预览
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='section-header'>📋 Data Preview</h3>", unsafe_allow_html=True)

            # 创建可折叠的预览区域
            tab_view1, tab_view2, tab_view3 = st.tabs(["Yearly Summary", "Airline Summary", "Model Summary"])

            with tab_view1:
                year_summary_data = analyzer._generate_year_summary_data()
                if year_summary_data:
                    df_year = pd.DataFrame(year_summary_data)
                    st.dataframe(df_year, use_container_width=True)

            with tab_view2:
                airline_summary_data = analyzer._generate_airline_summary_data()
                if airline_summary_data:
                    df_airline = pd.DataFrame(airline_summary_data)
                    st.dataframe(df_airline, use_container_width=True)

            with tab_view3:
                model_summary_data = analyzer._generate_model_summary_data()
                if model_summary_data:
                    df_model = pd.DataFrame(model_summary_data)
                    st.dataframe(df_model, use_container_width=True)

            st.markdown("</div>", unsafe_allow_html=True)

            # 下载按钮
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='section-header'>💾 Download Results</h3>", unsafe_allow_html=True)

            if st.session_state.excel_data:
                st.download_button(
                    label="📥 Download Complete Analysis (Excel)",
                    data=st.session_state.excel_data,
                    file_name=f"china_airline_retirement_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

                st.info("The Excel file contains 12 worksheets with complete analysis results.")
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("👈 Please complete the analysis in the 'Analysis Configuration' tab first.")

    with tab4:
        st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-header'>🔍 Advanced Analysis Features</h3>", unsafe_allow_html=True)

        if st.session_state.analysis_complete and st.session_state.analyzer:
            analyzer = st.session_state.analyzer

            # 新增分析功能
            col_adv1, col_adv2 = st.columns(2)

            with col_adv1:
                st.subheader("Airline-Specific Analysis")

                # 选择航司进行详细分析
                if 'Airline' in analyzer._generate_airline_summary_data()[0]:
                    airlines = [row['Airline'] for row in analyzer._generate_airline_summary_data() if
                                row['Airline'] != 'Total']

                    selected_airline = st.selectbox("Select airline for detailed analysis:", options=airlines)

                    if selected_airline:
                        # 获取航司数据
                        airline_data = []
                        for status in ['In Service', 'Storage']:
                            for aircraft in analyzer.details_by_airline[selected_airline]['owned'][status]:
                                airline_data.append(aircraft)
                            for aircraft in analyzer.details_by_airline[selected_airline]['lease_end'][status]:
                                airline_data.append(aircraft)

                        if airline_data:
                            df_airline = pd.DataFrame(airline_data)

                            # 显示航司统计
                            st.metric("Total Aircraft", len(airline_data))

                            # 机型分布
                            if 'Master Series' in df_airline.columns:
                                model_counts = df_airline['Master Series'].value_counts()
                                st.write("**Model Distribution:**")
                                st.dataframe(model_counts, use_container_width=True)

            with col_adv2:
                st.subheader("Model Performance Analysis")

                # 选择机型进行分析
                model_summary = analyzer._generate_model_summary_data()
                if model_summary and len(model_summary) > 1:
                    models = [row['Model'] for row in model_summary if row['Model'] != 'Total']

                    selected_model = st.selectbox("Select model for analysis:", options=models)

                    if selected_model:
                        # 获取机型数据
                        model_years = analyzer.model_year_stats.get(selected_model, {})

                        if model_years:
                            # 创建年度分布图表
                            years = list(model_years.keys())
                            owned_counts = [model_years[year]['Owned'] for year in years]
                            leased_counts = [model_years[year]['Leased'] for year in years]

                            fig = go.Figure()
                            fig.add_trace(go.Bar(x=years, y=owned_counts, name='Owned', marker_color='#1E88E5'))
                            fig.add_trace(go.Bar(x=years, y=leased_counts, name='Leased', marker_color='#43A047'))

                            fig.update_layout(
                                title=f'{selected_model} - Yearly Retirement Distribution',
                                xaxis_title='Year',
                                yaxis_title='Count',
                                barmode='group',
                                template='plotly_white',
                                height=400
                            )

                            st.plotly_chart(fig, use_container_width=True)

            st.markdown("---")

            # 比较分析
            st.subheader("Comparative Analysis")

            col_comp1, col_comp2 = st.columns(2)

            with col_comp1:
                st.write("**Airline Group Comparison**")
                overview_data = analyzer._generate_overview_data()
                if overview_data and len(overview_data) > 1:
                    df_overview = pd.DataFrame(overview_data[:-1])

                    # 创建对比图表
                    fig = go.Figure()
                    fig.add_trace(go.Bar(
                        x=df_overview['Group'],
                        y=df_overview['Owned Aircraft'],
                        name='Owned',
                        marker_color='#1E88E5'
                    ))
                    fig.add_trace(go.Bar(
                        x=df_overview['Group'],
                        y=df_overview['Total Leased'],
                        name='Leased',
                        marker_color='#43A047'
                    ))

                    fig.update_layout(
                        title='Airline Group Comparison',
                        xaxis_title='Airline Group',
                        yaxis_title='Number of Aircraft',
                        barmode='group',
                        template='plotly_white',
                        height=400,
                        xaxis_tickangle=-45
                    )

                    st.plotly_chart(fig, use_container_width=True)

            with col_comp2:
                st.write("**Ownership Type Comparison**")
                totals = analyzer._calculate_totals()

                # 创建所有权类型对比
                labels = ['Owned', 'Leased']
                values = [totals['total_owned'], totals['total_lease']]

                fig = go.Figure(data=[go.Pie(
                    labels=labels,
                    values=values,
                    hole=0.4,
                    marker_colors=['#1E88E5', '#43A047']
                )])

                fig.update_layout(
                    title='Ownership Type Comparison',
                    template='plotly_white',
                    height=400
                )

                st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("👈 Please complete the main analysis first to access advanced features.")

        st.markdown("</div>", unsafe_allow_html=True)

    # 页脚信息
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666; font-size: 0.9rem; padding: 20px;">
            <p><strong>China Airline Narrow-body Retirement Analyzer v4.0</strong> | Based on precise date calculations | © 2026</p>
            <p>Supports multiple airline groups, custom retirement standards, and yearly retirement predictions</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()